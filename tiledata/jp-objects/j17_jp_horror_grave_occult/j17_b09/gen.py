#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J17 Japanese Horror, Grave & Occult — Batch j17_b09
(심야 괴담 소품·봉인문·제단·촛대 10종:
 쇠사슬·부적 봉인 지하 철문·저주 철제 사물함·김 서린 손자국 화장실 거울과 세면대·사찰 철제 3구 촛대·
 이끼 바위 위 푸른 도깨비불·금간 이끼 지장보살과 시든 국화·독촉장 넘치는 녹슨 우편함·
 심령 음성 릴테이프 녹음기 탁자·어두운 문간 찢어진 흰 커튼·깨진 거울 유리 조각 데칼)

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

    def poly_fill(self, pts: list[tuple[float, float]], c: RGBA) -> None:
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.floor(xs[i] + 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j17-sealed-iron-dr (3x3 = 48x48, Class A)
# Rusted heavy basement iron door crisscrossed with heavy steel chains,
# brass padlocks and fluttering yellow talismans.
# ---------------------------------------------------------------------------
def gen_sealed_iron_dr() -> None:
    c = PixelCanvas(48, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    kr = P["kuro"]
    ik = P["ink"]
    ch = P["cha"]
    br = P["brick"]
    sl = P["soil"]
    yl = P["yellow"]
    rd = P["red"]
    cr = P["cream"]
    ms = P["moss"]

    # Ground contact shadow (bottom-right offset from top-left light)
    c.rect(5, 44, 44, 46, kr[0])
    c.hline(7, 43, 46, ik[0])

    # --- CLASS A 6PX DEEP 3/4 CONCRETE BULKHEAD LINTEL TOP PLANE (x=4..43, y=2..7) ---
    c.rect(4, 2, 43, 7, cn[2])
    c.box(4, 2, 43, 7, pv[0])
    c.rect(5, 3, 42, 6, cn[3])
    c.hline(5, 42, 3, cn[4])
    # Concrete slab joints, damp moss & rust spots on flat 3/4 top plane
    c.vline(17, 3, 6, pv[1])
    c.vline(30, 3, 6, pv[1])
    for mx, my in ((7, 4), (8, 4), (38, 5), (39, 5), (40, 4)):
        c.px(mx, my, ms[1])
    for rx, ry in ((13, 5), (24, 4), (25, 5), (34, 6)):
        c.px(rx, ry, ch[2])
    # Crisp 1px front concrete lintel edge (y=7..8) + 1px overhang shadow (y=9)
    c.hline(5, 42, 7, cn[4])
    c.hline(8, 36, 7, cn[5])
    c.hline(4, 43, 8, pv[2])
    c.hline(4, 43, 9, kr[0])

    # --- HEAVY CONCRETE SIDE JAMBS (x=4..9 and x=38..43, y=9..43) ---
    for jx1, jx2, hi_col in ((4, 9, cn[3]), (38, 43, cn[2])):
        c.rect(jx1, 9, jx2, 42, pv[2])
        c.vline(jx1, 9, 43, pv[0])
        c.vline(jx2, 9, 43, pv[0])
        c.vline(jx1 + 1, 10, 41, hi_col)
        for by in (16, 24, 32, 39):
            c.hline(jx1 + 1, jx2 - 1, by, pv[0])
            c.hline(jx1 + 1, jx2 - 1, by + 1, cn[3])
    # Iron chain-anchor eye-bolts embedded in concrete jambs
    for ay in (15, 34):
        c.rect(7, ay, 9, ay + 2, st[1])
        c.px(8, ay, st[4])
        c.rect(38, ay, 40, ay + 2, st[1])
        c.px(39, ay, st[4])

    # --- 3/4 CONCRETE THRESHOLD STEP (x=4..43, y=42..44) ---
    c.hline(4, 43, 42, cn[4])
    c.hline(4, 43, 43, pv[2])
    c.hline(4, 43, 44, pv[0])
    # Rust stain bleeding onto threshold step
    c.hline(19, 25, 42, ch[3])
    c.hline(21, 24, 43, ch[2])

    # --- RECESSED HEAVY BASEMENT IRON DOOR (x=10..37, y=10..41) ---
    c.rect(10, 10, 37, 41, st[2])
    c.box(10, 10, 37, 41, kr[0])
    # Top overhang shadow inside doorway recess
    c.hline(11, 36, 11, kr[1])
    c.vline(11, 11, 40, st[3])
    c.vline(36, 11, 40, st[1])

    # Double iron door seam down center (x=23..24) + recessed panel ribs
    c.vline(23, 11, 40, kr[0])
    c.vline(24, 11, 40, st[3])
    # Upper and lower recessed heavy steel plates on left & right leaves
    for px1, px2 in ((13, 21), (26, 34)):
        for py1, py2 in ((14, 24), (28, 38)):
            c.box(px1, py1, px2, py2, st[1])
            c.hline(px1 + 1, px2 - 1, py1 + 1, kr[1])
            c.hline(px1 + 1, px2 - 1, py2, st[3])

    # Industrial rivet studs along perimeter & mid cross-brace
    for ry in range(12, 40, 5):
        c.px(12, ry, st[4])
        c.px(35, ry, st[3])
    c.hline(11, 36, 26, st[3])
    c.hline(11, 36, 27, st[1])

    # Heavy rusted patches & vertical corrosion streaks across iron plates
    rust_blobs = [
        (13, 12, 16, 15, ch[2]),
        (14, 13, 15, 17, br[3]),
        (29, 12, 34, 15, ch[2]),
        (31, 13, 33, 18, br[2]),
        (12, 33, 18, 39, ch[2]),
        (14, 35, 17, 40, br[2]),
        (27, 32, 35, 40, sl[2]),
        (29, 35, 34, 40, ch[2]),
        (21, 18, 22, 23, ch[3]),
        (25, 29, 27, 34, br[3]),
    ]
    for rx1, ry1, rx2, ry2, rcol in rust_blobs:
        c.rect(rx1, ry1, rx2, ry2, rcol)
    for rx, ry in ((15, 14), (32, 15), (15, 37), (31, 38), (22, 20)):
        c.px(rx, ry, ch[4])

    # Heavy iron hinges on outer door edges
    for hy in (15, 35):
        c.rect(10, hy, 12, hy + 2, kr[2])
        c.px(11, hy, st[4])
        c.rect(35, hy, 37, hy + 2, kr[2])
        c.px(36, hy, st[4])

    # --- CRISSCROSSING HEAVY STEEL CHAINS ---
    def draw_chain(x1: int, y1: int, x2: int, y2: int) -> None:
        steps = max(abs(x2 - x1), abs(y2 - y1))
        for i in range(steps + 1):
            t = i / max(1, steps)
            cx = int(round(x1 + (x2 - x1) * t))
            cy = int(round(y1 + (y2 - y1) * t))
            # Drop shadow beneath chain
            c.px(cx, cy + 2, kr[0])
            c.px(cx + 1, cy + 2, kr[0])
            # Alternating link edge highlights & dark inner link holes
            if i % 3 == 0:
                c.px(cx, cy - 1, st[5])
                c.px(cx, cy, kr[0])
                c.px(cx, cy + 1, st[3])
            elif i % 3 == 1:
                c.px(cx, cy - 1, st[4])
                c.px(cx, cy, st[5])
                c.px(cx, cy + 1, st[2])
            else:
                c.px(cx, cy, st[3])
                c.px(cx, cy + 1, st[1])

    # Diagonal X chains + heavy horizontal center binding chain
    draw_chain(9, 16, 38, 35)
    draw_chain(38, 15, 9, 34)
    draw_chain(14, 25, 33, 25)

    # Central iron chain knot & twin heavy brass padlocks
    c.rect(21, 23, 27, 27, st[2])
    c.box(21, 23, 27, 27, kr[0])
    c.px(22, 24, st[5])
    c.px(25, 24, st[5])

    # Main large brass padlock (x=21..25, y=26..32)
    c.vline(22, 25, 27, st[5])
    c.vline(24, 25, 27, st[4])
    c.hline(22, 24, 25, st[6])
    c.rect(21, 27, 25, 31, yl[3])
    c.hline(21, 24, 27, yl[5])
    c.vline(21, 27, 31, yl[4])
    c.vline(25, 28, 31, yl[1])
    c.hline(21, 25, 32, kr[0])
    c.px(23, 29, kr[0])  # keyhole
    c.px(23, 30, kr[0])

    # Second smaller tilted brass padlock on right (x=27..30, y=25..29)
    c.hline(28, 29, 24, st[5])
    c.rect(27, 25, 30, 28, yl[3])
    c.hline(27, 29, 25, yl[5])
    c.vline(30, 26, 28, yl[1])
    c.px(28, 27, kr[0])
    c.hline(27, 30, 29, kr[0])

    # --- FLUTTERING YELLOW EXORCISM OFUDA TALISMANS ---
    def draw_ofuda(ox: int, oy: int, h: int, curl: int = 0) -> None:
        # 3px wide yellow paper talisman with vermilion seal & brush strokes
        c.rect(ox, oy, ox + 2, oy + h - 1, yl[4])
        c.vline(ox, oy, oy + h - 2, yl[5])
        c.vline(ox + 3, oy + 1, oy + h - 1, kr[0])  # crisp drop shadow
        c.px(ox + 1, oy + 1, rd[4])  # vermilion crest
        for sy in range(oy + 3, oy + h - 1, 2):
            c.px(ox + 1, sy, rd[3] if (sy % 4 == 1) else kr[1])
        if curl != 0:
            # Fluttering curled bottom tip
            c.px(ox + 2, oy + h - 1, kr[0])
            c.rect(ox + curl, oy + h - 1, ox + curl + 1, oy + h, yl[5])
            c.px(ox + curl + 1, oy + h, cr[5])

    # 1. Upper center seal bridging the double-door seam
    c.rect(20, 13, 27, 15, yl[4])
    c.hline(20, 26, 13, yl[5])
    c.hline(21, 27, 16, kr[0])
    c.px(21, 14, rd[4])
    c.px(23, 14, kr[1])
    c.px(25, 14, rd[3])

    # 2. Fluttering vertical talismans across chains & door panels
    draw_ofuda(14, 17, 7, curl=-1)
    draw_ofuda(31, 18, 8, curl=1)
    draw_ofuda(17, 29, 7, curl=1)
    # Diagonal half-peeled talisman on right jamb/door edge
    c.line(34, 29, 39, 31, yl[4])
    c.line(34, 30, 39, 32, yl[5])
    c.px(36, 30, rd[4])
    c.px(38, 31, rd[3])

    c.save("jp-j17-sealed-iron-dr")


# ---------------------------------------------------------------------------
# 2. jp-j17-cursed-locker-r (3x3 = 48x48, Class A)
# Rusted dented grey steel locker door slightly ajar with yellowed talismans
# and dark shadow seeping from inside.
# ---------------------------------------------------------------------------
def gen_cursed_locker_r() -> None:
    c = PixelCanvas(48, 48)
    st = P["steel"]
    kw = P["kawara"]
    kr = P["kuro"]
    ik = P["ink"]
    ch = P["cha"]
    br = P["brick"]
    yl = P["yellow"]
    cr = P["cream"]
    rd = P["red"]
    cw = P["coolwhite"]

    # Ground contact shadow + seeping curse shadow puddle at right base!
    c.rect(6, 43, 43, 45, kr[0])
    c.ellipse_fill(34.5, 44.5, 7.5, 2.2, kr[0])
    c.ellipse_fill(35.0, 44.5, 5.2, 1.4, ik[0])
    c.px(31, 46, ik[1])
    c.px(38, 46, ik[1])

    # --- CLASS A 6PX DEEP 3/4 STEEL LOCKER ROOF PLANE (x=5..42, y=2..7) ---
    c.rect(5, 2, 42, 7, st[3])
    c.box(5, 2, 42, 7, st[0])
    c.rect(6, 3, 41, 6, st[4])
    c.hline(6, 41, 3, st[5])
    # Center unit seam & dusty rust patches on top roof
    c.vline(23, 3, 6, st[2])
    c.vline(24, 3, 6, st[5])
    for rx, ry in ((18, 5), (19, 5), (35, 4), (36, 5), (37, 5), (39, 6)):
        c.px(rx, ry, ch[3])
    # Forgotten yellowed cardboard charm box resting flat on top-left roof (x=8..14, y=3..6)
    c.rect(8, 3, 14, 5, cr[3])
    c.hline(8, 13, 3, cr[5])
    c.hline(9, 14, 6, st[2])
    c.px(11, 4, rd[3])

    # Crisp 1px front steel cornice lip (y=8) + 1px under-lip overhang shadow (y=9)
    c.hline(6, 41, 8, st[5])
    c.hline(5, 42, 9, st[0])

    # --- MAIN 2-BAY STEEL LOCKER CABINET BODY (x=5..42, y=10..43) ---
    c.rect(5, 10, 42, 43, st[2])
    c.vline(5, 10, 43, st[0])
    c.vline(42, 10, 43, st[0])
    c.vline(6, 10, 42, st[4])
    c.vline(23, 10, 42, st[1])  # center locker partition frame
    c.vline(24, 10, 42, st[3])
    c.vline(41, 10, 42, st[1])

    # Locker plinth & stubby steel legs (y=41..44)
    c.hline(6, 41, 41, st[1])
    c.hline(5, 42, 42, st[2])
    c.hline(5, 42, 43, st[0])
    for lx in (6, 22, 40):
        c.rect(lx, 43, lx + 1, 44, st[1])

    # --- LEFT BAY: CLOSED DENTED & RUSTED LOCKER DOOR (x=7..22, y=10..40) ---
    c.rect(7, 10, 22, 40, st[3])
    c.box(7, 10, 22, 40, st[1])
    c.vline(8, 11, 39, st[4])
    # Louvered vent slots top (y=12..16) and bottom (y=35..38)
    for vy in (12, 14, 16, 35, 37):
        c.hline(10, 19, vy, st[0])
        c.hline(10, 19, vy + 1, st[4])
    # Number tag holder & recessed steel latch handle
    c.rect(13, 19, 16, 20, cw[4])
    c.px(14, 19, st[1])
    c.rect(19, 24, 20, 28, st[1])
    c.vline(20, 24, 28, st[5])
    # Diagonal impact dent crease across mid-left door + rust streaks
    c.line(9, 23, 15, 27, st[1])
    c.line(9, 24, 15, 28, st[5])
    c.rect(8, 31, 11, 34, ch[2])
    c.px(9, 33, br[3])
    c.vline(21, 16, 22, ch[2])

    # --- RIGHT BAY: CURSED LOCKER DOOR SLIGHTLY AJAR WITH DARK SHADOW SEEPING OUT ---
    # Deep pitch-black locker interior cavity visible on the right open gap (x=36..40, y=10..40)
    c.rect(25, 10, 40, 40, kr[0])
    c.rect(36, 11, 40, 39, kr[0])
    c.vline(40, 11, 39, ik[0])

    # Swung-ajar right locker door (pivoted on left hinge x=25, front open edge at x=36,
    # projecting 1px lower at y=11..41 to show authentic 3/4 forward swing!)
    c.rect(25, 11, 36, 41, st[3])
    c.vline(25, 10, 40, st[1])
    c.hline(25, 36, 10, st[4])  # visible 1px top thickness of swung steel door!
    c.vline(36, 11, 41, st[5])  # bright edge catchlight on open steel door rim!
    c.vline(35, 11, 41, st[2])
    c.hline(26, 36, 41, st[1])

    # Louvered vents on ajar door (warped & rusted)
    for vy in (13, 15, 17, 36, 38):
        c.hline(27, 34, vy, kr[0])
        c.hline(27, 34, vy + 1, st[4])
    # Heavy rust corrosion & dent around latch on ajar door
    c.rect(26, 27, 31, 32, ch[2])
    c.rect(28, 29, 30, 31, br[2])
    c.px(27, 28, ch[4])
    c.rect(33, 24, 34, 28, st[1])

    # --- DARK CURSE SHADOW TENDRILS SEEPING FROM INSIDE THE AJAR GAP & VENTS ---
    # Miasma curling out of top/mid/bottom of the 4px open crack (x=36..43)
    shadow_wisps = [
        (37, 13, kr[0]), (38, 12, ik[0]), (41, 13, ik[1]), (42, 12, kw[1]),
        (37, 19, kr[0]), (38, 18, kr[0]), (41, 19, ik[0]), (43, 18, ik[1]),
        (37, 28, kr[0]), (39, 29, ik[0]), (41, 28, ik[1]), (43, 29, kw[1]),
        (37, 36, kr[0]), (38, 37, kr[0]), (39, 41, kr[0]), (37, 42, kr[0]),
        (29, 15, kr[0]), (30, 16, ik[0]),  # dark drip seeping from upper vent!
    ]
    for sx, sy, scol in shadow_wisps:
        c.px(sx, sy, scol)

    # --- YELLOWED TALISMANS (TORN SEAL ACROSS GAP + PEELING OFUDA) ---
    # 1. Severed yellow talisman torn open when the locker cracked ajar!
    # Left half on ajar door edge (x=33..36, y=20..22)
    c.rect(33, 20, 36, 22, cr[4])
    c.hline(33, 35, 20, yl[5])
    c.px(34, 21, rd[3])
    c.px(36, 21, rd[4])
    # Right severed stub still stuck to outer steel frame (x=40..42, y=19..21)
    c.rect(40, 19, 42, 21, cr[4])
    c.px(41, 20, rd[3])

    # 2. Yellowed talisman sticking halfway OUT from inside the dark locker crack! (x=36..39, y=24..27)
    c.rect(36, 24, 39, 26, yl[4])
    c.hline(36, 38, 24, yl[5])
    c.px(37, 25, rd[4])
    c.px(38, 25, kr[1])

    # 3. Crisscrossed yellowed talismans plastered across center seam & ajar door
    c.rect(21, 16, 27, 18, yl[4])
    c.hline(21, 26, 16, yl[5])
    c.hline(22, 27, 19, st[0])
    c.px(23, 17, rd[4])
    c.px(25, 17, kr[1])

    c.rect(28, 20, 30, 26, cr[5])
    c.vline(28, 20, 25, yl[5])
    c.px(29, 21, rd[4])
    c.px(29, 23, kr[1])
    c.px(29, 25, rd[3])

    c.save("jp-j17-cursed-locker-r")


# ---------------------------------------------------------------------------
# 3. jp-j17-blood-sink-mir (3x3 = 48x48, Class A)
# Cracked dimly-lit vintage porcelain restroom sink beneath a fogged mirror
# showing eerie dark handprint smudges.
# ---------------------------------------------------------------------------
def gen_blood_sink_mir() -> None:
    c = PixelCanvas(48, 48)
    tl_w = P["tile"]
    kw = P["kawara"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    sn = P["stone"]
    kr = P["kuro"]
    ik = P["ink"]
    mp = P["maple"]
    rd = P["red"]
    ak = P["aka"]
    ch = P["cha"]

    # Ground contact shadow beneath plumbing & tiled wall partition
    c.rect(6, 43, 43, 45, kr[0])
    c.ellipse_fill(24.0, 44.5, 9.5, 1.8, kr[0])

    # --- CLASS A 5PX DEEP 3/4 TILED RESTROOM WALL PARTITION TOP CAP (x=5..42, y=2..6) ---
    c.rect(5, 2, 42, 6, tl_w[2])
    c.box(5, 2, 42, 6, kw[0])
    c.rect(6, 3, 41, 5, tl_w[3])
    c.hline(6, 41, 3, tl_w[4])
    for gx in range(11, 40, 6):
        c.vline(gx, 3, 5, tl_w[2])
    # Crisp 1px glazed ceramic front edge (y=7) + 1px overhang shadow (y=8)
    c.hline(6, 41, 7, cw[3])
    c.hline(5, 42, 8, kw[0])

    # --- VINTAGE DIM BLUE-GREY TILED BACKING WALL (x=5..42, y=9..43) ---
    c.rect(5, 9, 42, 42, tl_w[1])
    c.vline(5, 9, 43, kw[0])
    c.vline(42, 9, 43, kw[0])
    # 6x5 vintage restroom ceramic tile grid with subtle grime
    for ty in range(9, 43):
        for tx in range(6, 42):
            if (ty - 9) % 5 == 0 or (tx - 6) % 6 == 0:
                c.px(tx, ty, kw[0])
            elif ((tx // 6 + ty // 5) % 3 == 0) and (ty - 9) % 5 == 1:
                c.px(tx, ty, tl_w[2])
    c.hline(5, 42, 43, kw[0])

    # Dim flickering fluorescent mirror lamp fixture at top of mirror (x=15..32, y=7..9)
    c.rect(15, 7, 32, 9, st[2])
    c.box(15, 7, 32, 9, kr[0])
    c.hline(17, 30, 8, cw[5])  # sickly cool-white tube glow
    c.px(21, 8, gl[4])         # flickering dim spot in tube
    c.px(22, 8, st[3])

    # --- FOGGED & CRACKED VINTAGE RESTROOM MIRROR (x=9..38, y=10..24) ---
    c.rect(9, 10, 38, 24, st[2])
    c.box(9, 10, 38, 24, kr[0])
    c.hline(10, 37, 10, st[4])
    # Rusted spots on steel mirror frame
    c.px(10, 23, ch[3])
    c.px(37, 15, ch[2])
    c.px(37, 23, ch[2])

    # Misty fogged glass surface inside frame (x=11..36, y=11..23)
    for my in range(11, 24):
        for mx in range(11, 37):
            d = abs(mx - 23.5) + abs(my - 17.0) * 1.3
            if d < 7.5:
                c.px(mx, my, gl[3])
            elif d < 12.5:
                c.px(mx, my, tl_w[3])
            else:
                c.px(mx, my, gl[1])
    # Pale condensation mist patches
    for fx, fy in ((13, 12), (14, 12), (21, 12), (22, 12), (33, 21), (34, 21), (13, 22)):
        c.px(fx, fy, cw[2])

    # --- TWO EERIE DARK HANDPRINT SMUDGES PRESSED INSIDE THE FOGGED MIRROR ---
    # Left dark handprint (x=14..18, y=13..20): palm + 4 splayed fingers + thumb!
    c.rect(15, 16, 17, 18, mp[1])     # dark palm core
    c.px(16, 17, ik[0])
    c.px(15, 19, mp[2])               # smeared heel drag downward
    c.px(16, 20, ak[1])
    # Splayed fingers above palm
    c.vline(14, 14, 15, mp[1])        # pinky
    c.vline(15, 13, 15, ik[0])        # ring finger
    c.vline(16, 13, 15, ik[0])        # middle finger
    c.vline(17, 14, 15, mp[1])        # index finger
    c.px(18, 17, mp[1])               # thumb

    # Right slightly dragged eerie handprint (x=25..29, y=14..22)
    c.rect(26, 17, 28, 19, ik[0])     # dark palm blotch
    c.px(27, 18, kr[0])
    c.vline(25, 18, 19, mp[1])        # thumb on left
    c.vline(26, 14, 16, mp[1])        # index
    c.vline(27, 14, 16, ik[0])        # middle
    c.vline(28, 14, 16, ik[0])        # ring
    c.vline(29, 15, 16, mp[1])        # pinky
    # Eerie downward finger-drag streaks on fogged glass
    c.vline(26, 20, 21, ak[2])
    c.vline(27, 20, 22, mp[2])
    c.px(28, 20, ak[2])

    # Spiderweb mirror crack radiating from (32, 14)
    c.line(32, 14, 28, 11, kr[0])
    c.line(32, 14, 36, 12, kr[0])
    c.line(32, 14, 35, 19, kr[0])
    c.line(32, 14, 24, 21, kr[0])
    c.px(33, 14, cw[5])
    c.px(30, 16, cw[5])
    c.px(34, 17, cw[4])

    # --- PROJECTING 3/4 VINTAGE PORCELAIN SINK BASIN (x=10..37, y=26..36) ---
    # Wall shadow behind & beneath projecting sink
    c.rect(11, 35, 38, 37, kr[0])

    # 7px deep 3/4 porcelain sink top deck (x=10..37, y=26..32)
    c.rect(10, 26, 37, 32, wh[4])
    c.box(10, 26, 37, 32, wh[0])
    c.hline(11, 36, 26, wh[5])        # porcelain backsplash rim
    c.hline(11, 36, 27, cw[4])
    # Recessed oval sink bowl in 3/4 perspective (x=13..34, y=28..31)
    c.rect(13, 28, 34, 31, cw[2])
    c.hline(13, 34, 28, wh[0])        # inner bowl rear wall shadow
    c.rect(15, 29, 32, 31, cw[3])
    c.px(23, 29, kr[0])               # dark drain hole
    c.px(24, 29, kr[1])

    # Twin vintage chrome cross-handle faucets (x=19, x=28)
    for fx in (19, 28):
        c.rect(fx - 1, 25, fx + 1, 26, st[4])
        c.px(fx, 24, st[6])
        c.px(fx, 27, st[2])

    # Ominous dark crimson rust/blood stain pooling in cracked right side of basin!
    c.rect(25, 29, 30, 30, mp[3])
    c.hline(24, 28, 30, rd[2])
    c.px(28, 28, rd[3])               # blood droplet under right faucet!
    c.px(26, 29, mp[1])
    # Hairline crack + dark crimson trickle down the front porcelain apron
    c.hline(11, 36, 32, wh[5])        # crisp 1px front porcelain rim highlight
    c.rect(11, 33, 36, 35, cw[2])     # front vertical apron of sink
    c.hline(11, 36, 35, wh[0])
    c.line(16, 31, 18, 35, wh[0])     # hairline porcelain crack on left
    c.vline(27, 32, 34, mp[2])        # dark red stain streak over rim

    # --- EXPOSED RUSTED S-TRAP DRAIN PIPE & WATER SUPPLY PIPES BELOW SINK (y=36..43) ---
    # Left & right vertical supply pipes
    for px_s in (16, 31):
        c.vline(px_s, 36, 43, st[2])
        c.vline(px_s + 1, 36, 43, st[0])
    # Central rusted chrome P/S-trap drain pipe
    c.rect(23, 36, 25, 40, st[2])
    c.vline(23, 36, 40, st[4])
    c.hline(23, 28, 40, st[2])
    c.hline(23, 28, 41, st[0])
    c.vline(27, 38, 40, ch[3])        # corroded rust joint on trap

    c.save("jp-j17-blood-sink-mir")


# ---------------------------------------------------------------------------
# 4. jp-j17-ritual-candles (2x3 = 32x48, Class A)
# Tall wrought-iron Japanese temple candlestick stand dripping ivory wax
# from three flickering warm flames.
# ---------------------------------------------------------------------------
def gen_ritual_candles() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    ik = P["ink"]
    st = P["steel"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    ch = P["cha"]

    # Ground contact shadow
    c.ellipse_fill(16.0, 44.0, 9.5, 2.5, kr[0])
    c.ellipse_fill(16.5, 44.5, 7.0, 1.6, ik[0])

    # --- CLASS A 3/4 STEPPED WROUGHT-IRON TRIPOD PEDESTAL BASE (y=36..44) ---
    # 5px deep 3/4 elliptical cast-iron base plate (x=8..23, y=37..42)
    c.ellipse_fill(15.5, 40.0, 7.5, 2.8, kr[1])
    c.ellipse_fill(15.5, 39.3, 6.8, 2.2, kr[3])
    c.ellipse_fill(15.2, 38.8, 5.2, 1.5, kr[4])
    # Three wrought-iron curved claw feet gripping the floor (front-left, front-right, back)
    c.line(9, 41, 6, 44, kr[2])
    c.px(6, 43, kr[4])
    c.line(22, 41, 25, 44, kr[1])
    c.px(25, 43, kr[3])
    c.vline(15, 41, 44, kr[2])
    c.vline(16, 41, 44, kr[0])

    # --- TURNED WROUGHT-IRON CENTRAL COLUMN & KNOPS (x=14..17, y=18..38) ---
    c.rect(14, 18, 17, 38, kr[2])
    c.vline(14, 18, 38, kr[4])        # warm top-left catchlight on iron shaft
    c.vline(17, 18, 38, kr[0])
    # Decorative wrought-iron ring knops along shaft
    for ky in (25, 32, 36):
        c.hline(13, 18, ky, kr[4])
        c.hline(13, 18, ky + 1, kr[1])
        c.px(14, ky, yl[3])           # warm amber flame reflection on iron ring!

    # --- SCROLLED WROUGHT-IRON 3-ARM CANDELABRA CROSSBAR (x=5..26, y=18..24) ---
    # Curved iron arms sweeping out to left (x=7) and right (x=24)
    c.line(7, 20, 14, 23, kr[3])
    c.line(7, 21, 14, 24, kr[1])
    c.line(24, 20, 17, 23, kr[2])
    c.line(24, 21, 17, 24, kr[0])
    # Iron scroll curls beneath left & right arms
    c.px(10, 24, kr[3])
    c.px(11, 25, kr[2])
    c.px(21, 24, kr[2])
    c.px(20, 25, kr[1])

    # --- THREE 3/4 ELLIPTICAL WROUGHT-IRON DRIP PANS (UKE-ZARA, 4px deep!) ---
    # Left pan (cx=7.5, y=18..21), Right pan (cx=23.5, y=18..21), Center elevated pan (cx=15.5, y=15..18)
    pans = [
        (7.5, 19.5),
        (23.5, 19.5),
        (15.5, 16.5),
    ]
    for pcx, pcy in pans:
        c.ellipse_fill(pcx, pcy + 0.5, 4.2, 1.8, kr[0])
        c.ellipse_fill(pcx, pcy, 4.0, 1.6, kr[3])
        c.ellipse_fill(pcx, pcy - 0.2, 3.0, 1.0, kr[1])  # dished pan hollow
        c.px(int(pcx - 3), int(pcy), yl[3])               # warm candlelight glint on rim

    # --- THREE JAPANESE WAROSOKU IVORY TEMPLE CANDLES + DRIPPING WAX ICICLES ---
    # Specs: (x_left, y_top, y_bot)
    candles = [
        (6, 11, 19),   # Left candle
        (14, 8, 16),   # Center taller candle
        (22, 11, 19),  # Right candle
    ]
    for cx1, cyt, cyb in candles:
        # 4px wide Japanese warosoku candle body (slightly flared top)
        c.rect(cx1, cyt + 1, cx1 + 3, cyb, cr[5])
        c.vline(cx1, cyt + 1, cyb, cr[6])          # bright lit ivory left side
        c.vline(cx1 + 2, cyt + 1, cyb, cr[4])
        c.vline(cx1 + 3, cyt + 1, cyb, kn[2])      # shaded right side
        # 2px 3/4 elliptical candle top cup glowing with melted wax
        c.hline(cx1, cx1 + 3, cyt, cr[6])
        c.hline(cx1, cx1 + 3, cyt + 1, yl[5])
        # Pooled ivory wax inside iron drip pan
        c.hline(cx1 - 1, cx1 + 4, cyb, cr[4])
        c.px(cx1, cyb, cr[6])

    # Long frozen streams of dripping ivory wax hanging over the iron drip pans!
    wax_drips = [
        (5, 20, 23, cr[5]), (7, 21, 25, cr[4]), (9, 20, 22, kn[3]),
        (13, 17, 21, cr[6]), (15, 18, 23, cr[5]), (17, 17, 20, cr[4]),
        (21, 20, 22, cr[5]), (23, 21, 25, cr[4]), (26, 20, 23, kn[3]),
    ]
    for wx, wy1, wy2, wcol in wax_drips:
        c.vline(wx, wy1, wy2, wcol)
        c.px(wx, wy2, cr[6])          # bulbous wax droplet tip

    # --- THREE FLICKERING WARM TEMPLE FLAMES (WIND-TILTED SLIGHTLY RIGHT) ---
    flames = [
        (7, 11),   # Left wick base (x, y)
        (15, 8),   # Center wick base
        (23, 11),  # Right wick base
    ]
    for fx, fy in flames:
        # Charred hollow paper wick (warosoku signature thick wick!)
        c.vline(fx + 1, fy - 1, fy, kr[1])
        # Warm outer orange-red flame aura
        c.rect(fx, fy - 4, fx + 2, fy - 1, og[4])
        c.px(fx - 1, fy - 3, og[3])
        c.px(fx + 3, fy - 3, og[3])
        c.px(fx + 1, fy - 5, og[4])
        c.px(fx + 2, fy - 6, rd[4])   # flickering wind-blown flame tip!
        c.px(fx + 2, fy - 5, og[5])
        # Luminous golden-yellow & white-hot inner flame core
        c.rect(fx + 1, fy - 4, fx + 1, fy - 2, yl[5])
        c.px(fx, fy - 2, yl[5])
        c.px(fx + 1, fy - 2, cr[6])

    # Tiny floating warm ember sparks above center & left flames
    c.px(18, 1, og[4])
    c.px(9, 3, rd[4])

    c.save("jp-j17-ritual-candles")


# ---------------------------------------------------------------------------
# 5. jp-j17-ghost-lantern-r (3x2 = 48x32, Class B)
# Eerie cluster of three luminous cyan-blue hitodama spirit flames hovering
# silently above dark mossy stones.
# ---------------------------------------------------------------------------
def gen_ghost_lantern_r() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    ik = P["ink"]
    sn = P["stone"]
    pv = P["pavement"]
    kw = P["kawara"]
    ms = P["moss"]
    fl = P["foliage"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]

    # Ground contact shadow beneath the dark mossy boulder cluster
    c.ellipse_fill(24.0, 27.5, 19.0, 3.0, kr[0])
    c.ellipse_fill(25.0, 28.0, 15.0, 2.0, ik[0])

    # --- DARK MOSSY CEMETERY BOULDERS & TOPPLED STONE LANTERN BASE (y=17..28) ---
    # Left mossy rock (x=6..18, y=20..27) with 5px 3/4 top face
    c.ellipse_fill(12.0, 24.5, 6.2, 3.2, pv[0])
    c.ellipse_fill(12.0, 23.5, 5.8, 2.8, pv[1])
    c.ellipse_fill(11.8, 22.3, 4.8, 2.1, kw[2])   # 3/4 top face catching cool cyan light
    # Moss clusters (2-4px clumps) on left rock
    c.rect(9, 21, 12, 22, ms[2])
    c.rect(10, 22, 13, 23, ms[1])
    c.px(10, 21, tl[2])                           # cyan spirit light on moss!

    # Right mossy stone slab (x=30..42, y=21..28) with 5px 3/4 top face
    c.ellipse_fill(36.0, 25.0, 6.2, 3.0, pv[0])
    c.ellipse_fill(36.0, 24.0, 5.6, 2.6, pv[1])
    c.ellipse_fill(35.5, 22.8, 4.6, 1.9, kw[2])
    c.rect(34, 22, 38, 23, ms[1])
    c.rect(35, 21, 37, 22, ms[2])
    c.px(36, 21, tl[3])

    # Center larger weathered stone lantern base / boulder (x=15..32, y=17..28)
    c.ellipse_fill(23.5, 24.5, 8.5, 3.8, kr[0])
    c.ellipse_fill(23.5, 23.2, 8.0, 3.5, pv[1])
    # 6px deep 3/4 carved hexagonal stone pedestal top plane (y=18..23)
    c.ellipse_fill(23.5, 20.8, 6.8, 2.8, kw[2])
    c.ellipse_fill(23.5, 20.2, 5.2, 2.0, kw[3])
    # Carved circular lantern socket hollow in center of stone top + cyan bounce glow!
    c.ellipse_fill(23.5, 20.2, 2.8, 1.1, pv[0])
    c.hline(22, 25, 19, gl[3])
    c.hline(21, 26, 21, gl[4])
    # Rich organic moss patches draping over the central stone edges
    for mx1, my1, mx2, my2, mcol in (
        (17, 20, 20, 22, ms[2]),
        (18, 22, 21, 24, ms[1]),
        (26, 21, 29, 23, ms[2]),
        (27, 23, 30, 24, fl[1]),
    ):
        c.rect(mx1, my1, mx2, my2, mcol)
    c.px(19, 20, tl[3])
    c.px(27, 21, tl[2])

    # --- CLUSTER OF THREE LUMINOUS CYAN-BLUE HITODAMA SPIRIT FLAMES ---
    def draw_hitodama(cx: int, cy: int, size: str, tail_dir: int) -> None:
        """
        Draw an iconic Japanese hitodama (spirit fireball) with binary alpha:
        deep blue-teal outer aura -> bright cyan-teal flame body -> white-cyan glowing core
        + sinuous curling ghostly tail.
        """
        if size == "large":
            # Outer eerie blue-cyan aura
            c.ellipse_fill(cx, cy, 4.4, 4.6, gl[1])
            c.ellipse_fill(cx, cy - 0.5, 3.8, 4.0, gl[2])
            # Mid glowing cyan-teal flame body
            c.ellipse_fill(cx, cy + 0.3, 3.1, 3.2, gl[4])
            c.ellipse_fill(cx, cy + 0.5, 2.5, 2.5, tl[4])
            # Hot luminous spirit core
            c.ellipse_fill(cx, cy + 0.8, 1.8, 1.8, gl[6])
            c.rect(cx - 1, cy, cx + 1, cy + 1, wh[6])
            # Sinuous curling spirit tail rising above fireball
            t_pts = [
                (cx, cy - 4, gl[4], 2),
                (cx + tail_dir, cy - 5, gl[4], 2),
                (cx + tail_dir * 2, cy - 6, tl[4], 1),
                (cx + tail_dir, cy - 7, gl[3], 1),
                (cx, cy - 8, gl[2], 0),
                (cx - tail_dir, cy - 9, bl[2], 0),
            ]
            for tx, ty, tcol, tw in t_pts:
                c.hline(tx - tw // 2, tx + (tw + 1) // 2, ty, tcol)
                if tw >= 2:
                    c.px(tx, ty, gl[6])
        else:
            # Medium hitodama wisp
            c.ellipse_fill(cx, cy, 3.4, 3.6, gl[1])
            c.ellipse_fill(cx, cy - 0.3, 2.8, 3.0, gl[3])
            c.ellipse_fill(cx, cy + 0.3, 2.1, 2.2, tl[4])
            c.rect(cx - 1, cy, cx + 1, cy + 1, gl[6])
            c.px(cx, cy + 1, cw[5])
            t_pts = [
                (cx, cy - 3, gl[4], 1),
                (cx + tail_dir, cy - 4, tl[4], 1),
                (cx + tail_dir * 2, cy - 5, gl[3], 0),
                (cx + tail_dir, cy - 6, gl[2], 0),
                (cx, cy - 7, bl[2], 0),
            ]
            for tx, ty, tcol, tw in t_pts:
                c.hline(tx - tw, tx + tw, ty, tcol)
                if tw >= 1:
                    c.px(tx, ty, gl[5])

    # 1. Left hovering hitodama (above left mossy stone)
    draw_hitodama(12, 13, "med", tail_dir=-1)
    # 2. Center large sovereign hitodama hovering high above lantern socket
    draw_hitodama(24, 10, "large", tail_dir=1)
    # 3. Right lower hitodama drifting over right mossy slab
    draw_hitodama(36, 15, "med", tail_dir=1)

    # Detached floating cyan spirit motes around the three hitodama
    for ex, ey, ecol in (
        (7, 9, gl[4]),
        (17, 5, tl[4]),
        (19, 15, gl[5]),
        (30, 6, gl[5]),
        (31, 13, tl[4]),
        (42, 11, gl[3]),
    ):
        c.px(ex, ey, ecol)

    c.save("jp-j17-ghost-lantern-r")


# ---------------------------------------------------------------------------
# 6. jp-j17-broken-jizo-hd (2x2 = 32x32, Class B)
# Weathered mossy stone Jizo statue with cracked shoulder, faded crimson bib
# and wilted white chrysanthemum.
# ---------------------------------------------------------------------------
def gen_broken_jizo_hd() -> None:
    c = PixelCanvas(32, 32)
    kr = P["kuro"]
    ik = P["ink"]
    sn = P["stone"]
    fg = P["flagstone"]
    pv = P["pavement"]
    ms = P["moss"]
    fl = P["foliage"]
    mp = P["maple"]
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]

    # Ground contact shadow
    c.ellipse_fill(16.0, 28.0, 11.5, 2.5, kr[0])
    c.ellipse_fill(17.0, 28.5, 8.5, 1.6, ik[0])

    # --- CARVED LOTUS STONE PEDESTAL WITH 5PX 3/4 TOP PLATFORM (x=5..26, y=20..28) ---
    c.ellipse_fill(15.5, 25.8, 10.2, 2.8, sn[0])
    c.ellipse_fill(15.5, 24.8, 9.8, 2.6, sn[2])
    # Carved lotus-petal vertical grooves along front rim of stone pedestal
    for lx in (8, 11, 14, 17, 20, 23):
        c.vline(lx, 25, 27, sn[1])
        c.px(lx + 1, 25, sn[3])
    # 5px deep 3/4 top platform of stone lotus base (y=20..24)
    c.ellipse_fill(15.5, 22.2, 8.8, 2.5, sn[3])
    c.ellipse_fill(15.2, 21.8, 7.2, 1.9, sn[4])
    # Moss patches creeping over pedestal left & right rims
    c.rect(6, 23, 9, 25, ms[2])
    c.px(7, 22, ms[3])
    c.rect(21, 24, 24, 26, ms[1])

    # Fallen broken stone right-shoulder fragment resting on right side of pedestal! (x=22..26, y=22..25)
    c.rect(22, 22, 25, 24, sn[3])
    c.hline(22, 24, 22, sn[4])
    c.px(25, 24, sn[0])
    c.px(23, 23, ms[2])

    # --- WEATHERED STONE JIZO STATUE BODY (x=9..21, y=11..22) ---
    # Tapered stone monk robes sitting on lotus base
    c.poly_fill([(11, 11), (19, 11), (21, 22), (9, 22)], sn[2])
    # Left lit robe fold & outline
    c.line(11, 11, 9, 22, sn[0])
    c.line(11, 12, 10, 21, sn[4])
    c.line(12, 13, 11, 21, sn[3])
    # Bottom robe hem sitting in 3/4 curve on pedestal
    c.hline(10, 20, 22, sn[1])
    c.hline(11, 19, 21, sn[2])

    # --- CRACKED & CHIPPED RIGHT SHOULDER (x=18..21, y=11..16) ---
    # Chipped missing chunk on right shoulder (carve back to transparent / raw fracture!)
    for cy_cut, cx_start in ((11, 18), (12, 19), (13, 19), (14, 20)):
        for cx_cut in range(cx_start, 23):
            c.px(cx_cut, cy_cut, TRANSPARENT)
    # Jagged raw dark fracture plane on right shoulder + deep crack fissure across robe
    c.line(17, 11, 20, 15, sn[0])
    c.line(17, 12, 19, 15, fg[2])
    c.line(20, 15, 21, 21, sn[0])
    c.line(18, 15, 16, 19, sn[0])     # diagonal crack running down stone torso!
    c.px(17, 18, sn[4])               # catchlight below crack edge

    # Clasped stone prayer hands peeking beneath bib (x=14..16, y=16..18)
    c.rect(14, 16, 16, 18, sn[4])
    c.px(15, 17, sn[1])

    # --- FADED CRIMSON CLOTH BIB (YODAREKAKE, x=11..18, y=11..16) ---
    c.rect(11, 11, 18, 15, mp[3])
    c.hline(12, 17, 16, mp[3])
    c.vline(11, 11, 14, rd[4])        # faded vermilion highlight on left
    c.hline(12, 16, 12, rd[3])
    c.vline(18, 12, 14, mp[1])        # shaded right edge near broken shoulder
    c.px(13, 16, mp[1])               # frayed worn notch in bottom hem of bib
    c.px(16, 15, mp[2])
    # Red tie string wrapping behind neck
    c.px(10, 11, mp[2])

    # --- WEATHERED MOSSY ROUNDED MONK HEAD (x=10..19, y=3..11) ---
    c.ellipse_fill(14.8, 7.2, 4.6, 4.4, sn[0])
    c.ellipse_fill(14.8, 7.2, 3.9, 3.7, sn[3])
    c.ellipse_fill(14.0, 6.2, 2.8, 2.6, sn[4])
    c.px(13, 5, sn[5])                # smooth wet granite highlight on brow
    # Moss cap creeping over top-left of Jizo's head & left robe
    c.rect(11, 3, 14, 4, ms[2])
    c.px(12, 3, ms[3])
    c.px(10, 5, ms[1])
    c.px(11, 4, ms[2])
    c.rect(10, 18, 12, 20, ms[2])
    # Gentle closed curved monk eyes & serene slight smile
    c.hline(12, 13, 8, sn[1])
    c.hline(16, 17, 8, sn[1])
    c.px(15, 7, sn[2])                # subtle hairline crack on forehead
    c.px(16, 6, sn[1])
    c.px(14, 10, sn[1])
    c.px(15, 10, sn[1])
    # Elongated bodhisattva ears
    c.vline(10, 7, 9, sn[2])
    c.vline(19, 7, 9, sn[1])

    # --- WILTED WHITE CHRYSANTHEMUM OFFERING ON FRONT-LEFT OF PEDESTAL (x=6..15, y=21..26) ---
    # Drooping dark green stem lying across stone base
    c.line(11, 23, 15, 24, fl[2])
    c.px(13, 23, ms[2])
    # Wilted drooping white chrysanthemum blossom head on left (x=7..11, y=21..24)
    c.rect(8, 21, 10, 23, wh[4])
    c.px(8, 21, wh[5])
    c.px(9, 22, cr[4])                # yellowed wilted center
    c.px(7, 22, wh[3])                # drooping outer petals
    c.px(7, 23, wh[2])
    c.px(9, 24, wh[3])
    c.px(10, 24, cr[3])
    # Two scattered fallen white petals on stone step
    c.px(14, 25, wh[4])
    c.px(17, 24, wh[3])

    c.save("jp-j17-broken-jizo-hd")


# ---------------------------------------------------------------------------
# 7. jp-j17-cursed-mailbox (2x3 = 32x48, Class A)
# Overflowing rusted Japanese residential mailbox stuffed tightly with
# crimson warning notices and yellowed unopened letters.
# ---------------------------------------------------------------------------
def gen_cursed_mailbox() -> None:
    c = PixelCanvas(32, 48)
    kr = P["kuro"]
    ik = P["ink"]
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    rd = P["red"]
    mp = P["maple"]
    cr = P["cream"]
    yl = P["yellow"]
    ms = P["moss"]

    # Ground contact shadow
    c.ellipse_fill(16.5, 44.0, 9.5, 2.3, kr[0])
    c.hline(9, 24, 45, ik[0])

    # --- WEATHERED 3/4 CONCRETE ANCHOR BLOCK & RUSTED POST (y=25..44) ---
    # Concrete anchor block (x=9..22, y=38..43) with 3px 3/4 top face
    c.rect(9, 38, 22, 43, pv[2])
    c.box(9, 38, 22, 43, pv[0])
    c.rect(10, 39, 21, 40, cn[3])
    c.hline(10, 21, 39, cn[4])
    c.hline(10, 21, 41, pv[1])
    c.rect(10, 41, 12, 42, ms[1])     # damp moss on base block
    c.px(20, 42, ms[2])

    # Rusted tubular steel stand post (x=14..17, y=25..39)
    c.rect(14, 25, 17, 39, st[2])
    c.vline(14, 25, 39, st[0])
    c.vline(15, 25, 39, st[4])
    c.vline(16, 25, 39, ch[2])        # vertical rust streak down pipe
    c.vline(17, 25, 39, st[0])
    c.hline(14, 17, 26, kr[0])        # under-box shadow collar

    # Fallen damp unopened envelopes & crimson final-notice slip at base!
    # Left fallen yellowed letter (x=6..11, y=41..43)
    c.rect(6, 41, 11, 43, cr[4])
    c.hline(6, 10, 41, cr[5])
    c.px(10, 42, rd[3])
    c.hline(6, 11, 44, kr[0])
    # Right fallen crimson warning notice (x=19..25, y=42..44)
    c.rect(19, 42, 24, 43, rd[3])
    c.hline(19, 23, 42, rd[4])
    c.px(21, 43, kr[1])

    # --- CLASS A BOX-SHAPED JAPANESE RESIDENTIAL METAL MAILBOX (x=5..26, y=4..25) ---
    # 6px deep 3/4 rusted sheet-metal top roof plane (x=5..26, y=4..9)
    c.rect(5, 4, 26, 9, st[3])
    c.box(5, 4, 26, 9, st[0])
    c.rect(6, 5, 25, 8, st[4])
    c.hline(6, 25, 5, st[5])
    # Heavy flaking rust & faded red paint patches across the 3/4 roof plane
    c.rect(7, 6, 11, 8, ch[3])
    c.px(8, 7, br[3])
    c.rect(18, 5, 23, 7, br[3])
    c.rect(20, 6, 24, 8, ch[2])
    # Crisp 1px front eaves lip (y=10) + 1px overhang shadow (y=11)
    c.hline(6, 25, 10, st[5])
    c.hline(18, 23, 10, ch[4])
    c.hline(5, 26, 11, kr[0])

    # Main rusted metal mailbox body (x=6..25, y=12..25)
    c.rect(6, 12, 25, 25, st[2])
    c.box(6, 12, 25, 25, st[0])
    c.vline(7, 12, 24, st[3])
    c.vline(24, 12, 24, st[1])
    # Heavy rust corrosion patches on steel housing
    c.rect(7, 17, 10, 23, ch[2])
    c.px(8, 20, br[2])
    c.rect(21, 18, 24, 24, ch[2])
    c.px(22, 22, br[2])

    # Peeling Japanese postal mark "〒" on front center panel (x=14..16, y=18..20)
    c.hline(14, 16, 18, rd[3])
    c.hline(14, 16, 19, rd[2])
    c.px(15, 20, rd[3])

    # --- OVERFLOWING STUFFED MAIL SLOT (y=12..17) & BROKEN LOWER DOOR (y=21..26) ---
    # Dark jammed mail slot cavity (x=8..23, y=12..15)
    c.rect(8, 12, 23, 15, kr[0])
    # Jammed upper mail-slot rain hood pushed upward by stuffed letters!
    c.hline(8, 23, 12, ch[3])

    # Tightly crammed stack of crimson warning notices & yellowed letters bursting out of top slot!
    # 1. Left protruding crimson final-demand notice ("督促" red envelope, x=8..13, y=13..18)
    c.rect(8, 13, 12, 17, rd[3])
    c.hline(8, 11, 13, rd[4])
    c.vline(8, 13, 17, rd[4])
    c.px(10, 15, kr[1])
    c.px(11, 16, yl[5])
    c.hline(9, 12, 18, kr[0])         # cast shadow on mailbox front

    # 2. Center fanned yellowed unopened letters & cream postcards (x=12..19, y=13..17)
    c.rect(12, 13, 16, 16, cr[5])
    c.hline(12, 15, 13, cr[6])
    c.px(14, 14, rd[4])               # red hanko / urgent stamp!
    c.px(13, 15, kr[2])
    c.rect(16, 14, 19, 17, yl[4])
    c.hline(16, 18, 14, yl[5])
    c.px(17, 15, rd[3])

    # 3. Right drooping crimson warning notice hanging diagonally down side (x=19..24, y=13..19)
    c.rect(19, 13, 23, 18, mp[4])
    c.vline(19, 13, 17, rd[4])
    c.px(21, 14, cr[5])               # white address window on crimson warning envelope!
    c.px(22, 14, cr[5])
    c.px(21, 16, kr[1])
    c.px(23, 18, mp[2])
    c.hline(20, 23, 19, kr[0])

    # Lower retrieval door popped open & jammed with more overflowing letters! (x=9..22, y=21..26)
    c.rect(9, 21, 22, 24, kr[0])
    c.rect(10, 22, 15, 25, cr[4])     # yellowed bundle wedged in bottom door
    c.hline(10, 14, 22, cr[5])
    c.px(12, 23, rd[3])
    c.rect(15, 22, 21, 26, rd[3])     # bright crimson notice hanging out bottom!
    c.hline(16, 20, 22, rd[4])
    c.px(18, 24, cr[5])
    c.px(19, 24, cr[5])

    c.save("jp-j17-cursed-mailbox")


# ---------------------------------------------------------------------------
# 8. jp-j17-tape-recorder-t (3x2 = 48x32, Class B)
# Eerie metal side table holding a spinning vintage reel-to-reel EVP
# ghost-voice tape recorder and coiled black headphones.
# ---------------------------------------------------------------------------
def gen_tape_recorder_t() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    ik = P["ink"]
    st = P["steel"]
    kw = P["kawara"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    gl = P["glass"]
    ch = P["cha"]

    # Ground contact shadow beneath 4 legs
    c.rect(6, 28, 42, 29, kr[0])
    c.hline(8, 41, 30, ik[0])

    # --- INSTITUTIONAL METAL SIDE TABLE WITH 8PX DEEP 3/4 TABLETOP (x=5..42, y=10..29) ---
    # Rear tubular steel legs (higher & darker for 3/4 depth: x=9..10 and x=37..38, y=19..26)
    for rlx in (9, 37):
        c.rect(rlx, 19, rlx + 1, 26, st[1])
        c.vline(rlx, 19, 26, st[0])

    # Lower metal stretcher shelf between legs (x=9..38, y=23..25) holding spare tape boxes!
    c.rect(9, 23, 38, 25, st[2])
    c.hline(9, 38, 23, st[3])
    c.hline(9, 38, 25, st[0])
    # Two stacked cardboard magnetic-tape reel archive boxes on lower shelf (x=12..21, y=21..24)
    c.rect(12, 22, 20, 24, cr[3])
    c.hline(12, 19, 22, cr[5])
    c.px(14, 23, rd[3])               # red "EVP #4" tape spine label
    c.rect(23, 22, 30, 24, dw[4])
    c.hline(23, 29, 22, wd[4])

    # Front tubular steel legs (lower & brighter: x=6..7 and x=40..41, y=19..29)
    for flx in (6, 40):
        c.rect(flx, 19, flx + 1, 29, st[3])
        c.vline(flx, 19, 28, st[4])
        c.vline(flx + 1, 19, 28, st[1])
        c.hline(flx, flx + 1, 29, kr[1])  # rubber foot cap

    # 8px deep 3/4 brushed-steel tabletop plane (x=5..42, y=10..17), strictly vertical side edges!
    c.rect(5, 10, 42, 17, st[3])
    c.box(5, 10, 42, 17, st[0])
    c.rect(6, 11, 41, 16, kw[4])
    c.hline(6, 41, 11, st[5])
    # Subtle rust & stain spots on steel tabletop
    c.px(30, 12, ch[2])
    c.px(39, 15, kw[3])
    # Crisp 1px front steel tabletop lip (y=17) + 2px steel apron (y=18..19)
    c.hline(6, 41, 17, st[5])
    c.hline(5, 42, 18, st[2])
    c.hline(5, 42, 19, st[0])

    # --- VINTAGE REEL-TO-REEL EVP GHOST-VOICE TAPE RECORDER (x=7..28, y=2..16) ---
    # Drop shadow on tabletop
    c.hline(8, 29, 16, st[1])
    # 3px 3/4 top hood of dark metal/wood-cheeked recorder chassis (x=7..28, y=2..4)
    c.rect(7, 2, 28, 4, dw[3])
    c.hline(7, 28, 2, dw[0])
    c.hline(8, 27, 3, wd[3])
    # Recorder main vertical body (x=7..28, y=4..15): walnut side cheeks + brushed charcoal faceplate
    c.rect(7, 4, 28, 15, kr[2])
    c.box(7, 4, 28, 15, kr[0])
    c.vline(8, 4, 14, wd[3])          # vintage wooden left cheek
    c.vline(27, 4, 14, dw[2])         # vintage wooden right cheek
    # Upper slate-grey reel deck plate (x=9..26, y=5..11) + lower dark control panel (y=12..14)
    c.rect(9, 5, 26, 11, kr[3])
    c.rect(9, 12, 26, 14, kr[1])

    # Twin 5-inch spinning magnetic tape reels! (Left reel cx=12.5, cy=8.0; Right reel cx=22.5, cy=8.0)
    for rcx, tape_r in ((12.5, 2.5), (22.5, 1.9)):
        # Dark brown oxide magnetic tape wound inside reel
        c.ellipse_fill(rcx, 8.0, 3.3, 3.3, kr[0])
        c.ellipse_fill(rcx, 8.0, tape_r, tape_r, wd[2])
        # Silver aluminum 3-spoke reel flange overlay
        icx = int(rcx)
        c.hline(icx - 2, icx + 2, 5, st[5])
        c.hline(icx - 2, icx + 2, 11, st[4])
        c.vline(icx - 3, 6, 10, st[5])
        c.vline(icx + 3, 6, 10, st[4])
        # Spinning aluminum spokes + bright center spindle cap
        c.px(icx - 1, 6, st[5])
        c.px(icx + 2, 7, st[5])
        c.px(icx - 1, 10, st[4])
        c.px(icx, 8, st[6])
        c.px(icx + 1, 8, kr[1])

    # Magnetic tape ribbon threading down from left reel across central EVP head block to right reel!
    c.line(11, 11, 16, 12, wd[3])
    c.line(19, 12, 24, 11, wd[3])
    c.rect(16, 10, 19, 12, st[4])     # central chrome magnetic play/record head cover
    c.px(17, 10, st[6])

    # Lower control panel: glowing green/amber EVP VU meters + red REC lamp + toggle switches
    c.rect(10, 13, 12, 14, gr[4])     # Left glowing green VU meter
    c.px(11, 13, yl[5])               # peaking VU needle!
    c.rect(13, 13, 15, 14, gr[3])     # Right VU meter
    c.px(14, 13, gr[5])
    c.px(17, 13, rd[4])               # Glowing red RECORD indicator lamp!
    c.px(17, 14, rd[2])
    for kx in (20, 22, 24):
        c.px(kx, 13, st[5])           # chrome rotary knobs & transport switches
        c.px(kx, 14, kr[0])

    # --- COILED BLACK VINTAGE STUDIO HEADPHONES & SNAKING CORD ON RIGHT (x=28..40, y=10..20) ---
    # Curved steel/leather headband lying flat in 3/4 on right side of tabletop
    c.hline(33, 38, 11, kr[1])
    c.hline(34, 37, 10, st[4])
    c.vline(39, 11, 14, kr[1])
    c.px(39, 12, st[4])
    # Two thick padded black earcups resting on tabletop (top-left cup x=31..34, y=11..13; front cup x=33..37, y=13..15)
    c.rect(31, 11, 34, 13, kr[2])
    c.hline(31, 33, 11, kr[3])
    c.px(32, 12, kr[0])
    c.rect(34, 13, 37, 15, kr[2])
    c.hline(34, 36, 13, kr[4])
    c.px(35, 14, kr[0])
    c.hline(34, 37, 16, st[1])        # shadow on table

    # Coiled black headphone cable snaking from recorder jack (x=26, y=14) & drooping over front edge!
    cable_pts = [
        (26, 14), (27, 15), (28, 16), (29, 17), (29, 18),
        (30, 19), (31, 19), (32, 18), (32, 17), (33, 15),
    ]
    for cx_c, cy_c in cable_pts:
        c.px(cx_c, cy_c, kr[0])
    c.px(30, 18, kr[2])               # sheen on coiled cord loop

    c.save("jp-j17-tape-recorder-t")


# ---------------------------------------------------------------------------
# 9. jp-j17-shadow-curtain (3x3 = 48x48, Class A)
# Torn faded white hospital or shrine doorway curtain billowing softly
# across a pitch-dark threshold.
# ---------------------------------------------------------------------------
def gen_shadow_curtain() -> None:
    c = PixelCanvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    kn = P["kinari"]
    cr = P["cream"]
    sn = P["stone"]

    # Ground contact shadow
    c.rect(5, 44, 44, 46, kr[0])
    c.hline(7, 43, 46, ik[0])

    # --- CLASS A 6PX DEEP 3/4 WEATHERED TIMBER DOORWAY LINTEL HEADER (x=4..43, y=2..7) ---
    c.rect(4, 2, 43, 7, dw[3])
    c.box(4, 2, 43, 7, dw[0])
    c.rect(5, 3, 42, 6, dw[4])
    c.hline(5, 42, 3, wd[3])
    # Aged timber grain & dusty cobweb flecks on 3/4 top beam
    for gx, gy in ((10, 4), (11, 4), (24, 5), (25, 5), (36, 4), (37, 4)):
        c.px(gx, gy, wd[4])
    for dx, dy in ((16, 6), (31, 5)):
        c.px(dx, dy, sn[2])
    # Crisp 1px front lintel bevel highlight (y=7..8) + 1px overhang shadow (y=9)
    c.hline(5, 42, 7, wd[4])
    c.hline(9, 35, 7, cd[4])
    c.hline(4, 43, 8, dw[2])
    c.hline(4, 43, 9, dw[0])

    # --- WEATHERED DARK TIMBER SIDE POSTS & 3/4 THRESHOLD SILL (y=9..44) ---
    for px1, px2, hi in ((5, 9, wd[3]), (38, 42, dw[3])):
        c.rect(px1, 9, px2, 42, dw[2])
        c.vline(px1, 9, 43, dw[0])
        c.vline(px2, 9, 43, dw[0])
        c.vline(px1 + 1, 10, 41, hi)
        c.vline(px1 + 2, 12, 39, dw[3])

    # 3/4 worn wooden threshold sill at bottom (x=5..42, y=42..44)
    c.hline(5, 42, 42, wd[3])
    c.hline(12, 34, 42, cd[3])        # worn scuffed center of threshold step
    c.hline(5, 42, 43, dw[2])
    c.hline(5, 42, 44, dw[0])

    # --- PITCH-DARK BOTTOMLESS THRESHOLD VOID (x=10..37, y=10..41 — ZERO PEOPLE!) ---
    c.rect(10, 10, 37, 41, kr[0])
    # Subtle deep vignette transition inside frame corners
    c.vline(10, 10, 41, ik[0])
    c.hline(10, 37, 41, ik[0])

    # Rusted iron curtain rod & rings spanning top of threshold (x=10..37, y=10..11)
    c.hline(10, 37, 10, st[3])
    c.hline(10, 37, 11, kr[1])
    for rx in range(11, 37, 3):
        c.px(rx, 10, st[5])

    # --- TORN FADED WHITE HOSPITAL/SHRINE CURTAIN BILLOWING SOFTLY IN COLD DRAFT ---
    # Left curtain panel (x=10..21, y=11..38): hangs straight at top, billows softly rightwards below,
    # with deep vertical drapery folds & torn ragged lower strips!
    for y in range(11, 39):
        # Gentle rightward billow curve reaching +2px around y=29..35
        shift = int(round(1.8 * math.sin(max(0.0, (y - 11) / 26.0) * math.pi)))
        x_left = 10 + (1 if y > 26 else 0)
        x_right = 21 + shift
        for x in range(x_left, x_right + 1):
            rel = x - x_left
            # Vertical pleat fold shading: lit crest -> soft mid -> cool shadow valley
            fold = rel % 4
            if fold == 0:
                col = wh[4] if y < 32 else cw[3]
            elif fold == 1:
                col = wh[5] if y < 28 else wh[4]
            elif fold == 2:
                col = cw[3]
            else:
                col = cw[1]
            # Age/dampness yellowing near top header & lower torn hem
            if y <= 12:
                col = kn[3] if fold in (2, 3) else kn[4]
            elif (x * 5 + y * 3) % 19 == 0 and y > 22:
                col = kn[2]
            c.px(x, y, col)

    # Carve jagged tears, tattered splits & uneven frayed hem into Left Curtain Panel!
    # Diagonal tear gap cutting up into left panel (x=15..17, y=29..38)
    for ty in range(29, 39):
        tx = 15 + (ty - 29) // 3
        c.px(tx, ty, kr[0])
        if ty > 33:
            c.px(tx + 1, ty, kr[0])
    # Uneven tattered bottom hem of left panel
    for hx in range(10, 24):
        cut_top = 38 - ((hx * 7) % 5)
        for hy in range(cut_top, 40):
            if 10 <= hx <= 37 and hy <= 41:
                c.px(hx, hy, kr[0])
    # Loose frayed thread wisps hanging from left torn hem
    c.vline(13, 36, 38, cw[3])
    c.vline(19, 35, 38, wh[4])
    c.px(20, 39, cw[2])

    # Pitch-dark central parting gap between the two billowing curtain panels (x=22..25, y=12..41)
    # (kept pure kr[0] so the dark void looms unmistakably behind the parted cloth!)

    # Right curtain panel (x=25..40, y=11..39): billows outward & rightwards PAST the right doorframe jamb
    # (reaching x=39..40 at y=25..36!) as if pushed by an eerie draft from inside the dark room!
    for y in range(11, 39):
        billow = int(round(3.2 * math.sin(max(0.0, (y - 10) / 28.0) * math.pi)))
        x_left = 25 + (billow // 2)
        x_right = min(40, 37 + billow)
        for x in range(x_left, x_right + 1):
            rel = x - x_left
            fold = rel % 4
            if fold == 0:
                col = cw[2]
            elif fold == 1:
                col = wh[5]
            elif fold == 2:
                col = wh[4]
            else:
                col = cw[1]
            if y <= 12:
                col = kn[3] if fold == 3 else kn[4]
            elif (x * 7 + y * 5) % 23 == 0 and y > 20:
                col = kn[2]
            c.px(x, y, col)
        # Cast shadow of billowing right curtain onto the right wooden jamb!
        if x_right >= 38 and y < 38:
            c.px(min(41, x_right + 1), y + 1, dw[0])

    # Jagged horizontal/diagonal rip mid-way up the right curtain (x=27..33, y=23..26) revealing pitch darkness!
    c.line(26, 24, 32, 23, kr[0])
    c.line(26, 25, 31, 24, kr[0])
    c.px(32, 24, cw[1])
    # Tattered uneven bottom hem & billowing loose ribbon strip on Right Curtain Panel
    for hx in range(25, 41):
        cut_top = 38 - ((hx * 5 + 2) % 6)
        for hy in range(cut_top, 40):
            if hx <= 37:
                c.px(hx, hy, kr[0])
            elif 38 <= hx <= 40:
                c.px(hx, hy, dw[2])
    # Billowing torn cloth tail fluttering out to the lower-right (x=36..40, y=33..38)
    c.line(36, 33, 39, 37, wh[4])
    c.line(37, 33, 40, 36, wh[5])
    c.px(40, 37, cw[3])

    # Subtle crisp non-black cloth contour shading along inner parted edges
    for y in range(13, 34):
        for x in range(20, 29):
            if c.get(x, y) == kr[0] and c.get(x - 1, y) in (wh[4], wh[5], cw[3]):
                c.px(x - 1, y, cw[1])

    c.save("jp-j17-shadow-curtain")


# ---------------------------------------------------------------------------
# 10. jp-j17-broken-glass-dc (3x2 = 48x32, Class C)
# Walkable ground decal of glittering shattered mirror and window glass
# shards scattered across dark tile.
# ---------------------------------------------------------------------------
def gen_broken_glass_dc() -> None:
    c = PixelCanvas(48, 32)
    tm = P["tarmac"]
    as_p = P["asphalt"]
    kw = P["kawara"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]

    # --- LOW-CONTRAST DARK TILE FLOOR PATCH WITH ORGANIC TAPERED PERIMETER (Class C Decal) ---
    tile_rows = [
        (4, 7, 9, 39),
        (8, 11, 5, 42),
        (12, 15, 3, 44),
        (16, 19, 4, 44),
        (20, 23, 6, 42),
        (24, 27, 10, 38),
    ]
    for r_idx, (y1, y2, x1, x2) in enumerate(tile_rows):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                # 8x8 dark slate corridor/restroom tile grid (strictly low-contrast tarmac/asphalt!)
                if y % 8 == 3 or x % 8 == 2:
                    col = as_p[1]     # subtle dark grout line
                else:
                    checker = ((x // 8) + (y // 8)) % 2
                    col = tm[1] if checker == 0 else tm[0]
                    if (x - 3) % 8 == 0 and (y - 4) % 8 == 0:
                        col = tm[2]
                c.px(x, y, col)
        # Tapered corner pixels so patch feathers cleanly onto dark floors
        c.px(x1, y1, TRANSPARENT)
        c.px(x2, y2, TRANSPARENT)

    # Broken corner piece of dark rusted steel mirror frame lying near upper-left (x=8..16, y=7..12)
    c.line(9, 8, 16, 7, st[3])
    c.line(9, 9, 16, 8, st[1])
    c.line(9, 8, 8, 12, st[2])
    c.line(10, 9, 9, 12, kr[0])

    # --- GLITTERING SHATTERED MIRROR & WINDOW GLASS SHARDS ---
    # 1. Large jagged triangular mirror shard #1 (center-left, x=13..22, y=12..19)
    c.poly_fill([(13, 16), (20, 12), (22, 18), (16, 19)], gl[3])
    c.line(13, 17, 16, 20, kr[0])     # crisp 1px dark contact shadow on tile
    c.line(16, 20, 22, 19, kr[0])
    c.line(13, 16, 20, 12, cw[5])     # razor-sharp top-left bevel highlight!
    c.line(15, 16, 19, 14, gl[5])     # diagonal mirror reflection band
    c.line(16, 17, 20, 15, wh[6])     # brilliant specular glint!
    c.px(20, 17, gl[1])

    # 2. Large elongated dagger-like mirror shard #2 (center-right, x=25..36, y=10..17)
    c.poly_fill([(25, 14), (34, 10), (36, 13), (28, 16)], gl[4])
    c.line(25, 15, 28, 17, kr[0])
    c.line(28, 17, 36, 14, kr[0])
    c.line(25, 14, 34, 10, wh[6])     # gleaming white glass cut edge
    c.line(29, 13, 33, 12, gl[6])
    c.px(27, 14, gl[2])
    c.px(34, 13, kw[2])               # silvered mirror backing corner

    # 3. Medium angular glass shard #3 (upper-center, x=19..25, y=7..11)
    c.poly_fill([(19, 9), (24, 7), (25, 10), (21, 11)], gl[3])
    c.line(19, 9, 24, 7, cw[5])
    c.px(22, 9, wh[6])
    c.hline(20, 24, 11, kr[0])

    # 4. Medium overturned dark-backed mirror shard #4 (lower-center, x=21..28, y=19..24)
    c.poly_fill([(21, 21), (26, 19), (28, 23), (23, 24)], kw[3])
    c.line(21, 21, 26, 19, cw[4])
    c.line(23, 22, 26, 21, gl[5])
    c.hline(22, 27, 24, kr[0])

    # 5. Medium window-glass triangle #5 (far right, x=34..41, y=17..22)
    c.poly_fill([(34, 19), (40, 17), (41, 21), (36, 21)], gl[3])
    c.line(34, 19, 40, 17, gl[6])
    c.px(38, 19, wh[6])
    c.hline(35, 40, 22, kr[0])

    # 6. Medium shard #6 (lower-left, x=9..15, y=19..23)
    c.poly_fill([(9, 21), (13, 19), (15, 22), (11, 23)], gl[4])
    c.line(9, 21, 13, 19, cw[5])
    c.px(12, 21, wh[6])
    c.hline(10, 14, 23, kr[0])

    # 7. Dozen small glittering crystalline splinters & micro-shards radiating outward
    splinters = [
        (7, 15, gl[5], cw[5]),
        (12, 11, gl[4], wh[6]),
        (17, 23, gl[5], cw[4]),
        (24, 15, wh[6], gl[4]),
        (29, 8, gl[5], cw[5]),
        (31, 18, gl[6], gl[3]),
        (31, 24, cw[5], gl[3]),
        (38, 11, gl[5], wh[6]),
        (41, 14, cw[4], gl[3]),
        (15, 25, gl[4], cw[4]),
        (35, 25, gl[5], cw[4]),
    ]
    for sx, sy, c1, c2 in splinters:
        c.px(sx, sy, c1)
        c.px(sx + 1, sy, c2)
        c.px(sx + 1, sy + 1, kr[0])

    # Tiny single-pixel diamond sparkles of crushed glass dust
    for gx, gy in ((6, 18), (11, 14), (18, 10), (23, 13), (27, 21), (33, 15), (37, 23), (42, 19)):
        c.px(gx, gy, cw[5])

    c.save("jp-j17-broken-glass-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j17-sealed-iron-dr", 3, 3, "A"),
    ("jp-j17-cursed-locker-r", 3, 3, "A"),
    ("jp-j17-blood-sink-mir", 3, 3, "A"),
    ("jp-j17-ritual-candles", 2, 3, "A"),
    ("jp-j17-ghost-lantern-r", 3, 2, "B"),
    ("jp-j17-broken-jizo-hd", 2, 2, "B"),
    ("jp-j17-cursed-mailbox", 2, 3, "A"),
    ("jp-j17-tape-recorder-t", 3, 2, "B"),
    ("jp-j17-shadow-curtain", 3, 3, "A"),
    ("jp-j17-broken-glass-dc", 3, 2, "C"),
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
        "J17 Japanese Horror & Occult - Batch j17_b09 Midnight Horror Props, Sealed Doors, Altar & Candlesticks (4x QA + 1x | fable-city.json)",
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
    gen_sealed_iron_dr()
    gen_cursed_locker_r()
    gen_blood_sink_mir()
    gen_ritual_candles()
    gen_ghost_lantern_r()
    gen_broken_jizo_hd()
    gen_cursed_mailbox()
    gen_tape_recorder_t()
    gen_shadow_curtain()
    gen_broken_glass_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
