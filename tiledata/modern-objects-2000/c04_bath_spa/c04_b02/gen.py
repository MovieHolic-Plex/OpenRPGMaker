#!/usr/bin/env python3
"""1-Pass Carbon Medium pixel-art generator for Batch c04_b02 (욕조·샤워부스·히노키탕 10종).

Outputs 10 palette-locked, binary-alpha 3/4 top-down sprites into `pieces/<id>.png`
and renders a 4x nearest-neighbor inspection sheet `preview_4x.png`.
"""
from __future__ import annotations

import json
import math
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
            cols.append((int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict pixel-art canvas with bounds-safe binary-alpha primitives."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


def draw_steam_wisps(cv: Canvas, xs: list[int], base_y: int) -> None:
    """Crisp binary-alpha curling pixel steam wisps above hot bathwater."""
    w5, w6, cw4 = R["white"][5], R["white"][6], R["coolwhite"][4]
    for idx, bx in enumerate(xs):
        shift = 1 if idx % 2 == 0 else -1
        cv.set(bx, base_y, cw4)
        cv.set(bx, base_y - 1, w5)
        cv.set(bx + shift, base_y - 2, w6)
        cv.set(bx + shift, base_y - 3, w6)
        cv.set(bx, base_y - 4, w5)
        if base_y - 5 >= 1:
            cv.set(bx - shift, base_y - 5, cw4)


# ---------------------------------------------------------------------------
# 1. mo2k-c04-bathtub-freestand (3x2 = 48x32, Form Class A)
# Sculptural glossy white freestanding oval soaking tub filled with bubbly
# turquoise-tinted water and gold floor tap
# ---------------------------------------------------------------------------
def gen_bathtub_freestand() -> Path:
    cv = Canvas(48, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    ink = R["ink"]

    # Ground contact shadow (offset slightly down-right for top-left light)
    cv.ellipse_fill(22.5, 28.5, 18.5, 2.6, ink[1])
    cv.rect(40, 27, 46, 29, ink[1])

    # Freestanding brass/gold floor-mounted tap base & lower riser (right side)
    cv.rect(41, 26, 45, 28, yl[2])
    cv.hline(42, 44, 26, yl[4])
    cv.set(41, 28, yl[0])
    cv.set(45, 28, yl[0])
    cv.vline(43, 4, 26, yl[3])
    cv.vline(44, 5, 26, yl[1])
    cv.vline(42, 5, 25, yl[4])

    # Sculptural curved outer porcelain bowl (front 3/4 eggshell silhouette)
    # Row-by-row curved hull from y=12..29 so silhouette tapers like a designer oval tub
    cx = 21.5
    for y in range(11, 30):
        if y <= 15:
            rx = 19.6
        else:
            # Smooth sculptural inward taper toward base
            t = (y - 15) / 14.0
            rx = 19.6 - 4.2 * (t ** 1.45)
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        for x in range(x0, x1 + 1):
            # Ceramic outline on left/right/bottom
            if x == x0 or x == x1 or y == 29:
                cv.set(x, y, cw[0])
            elif y == 28 and (x <= x0 + 2 or x >= x1 - 2):
                cv.set(x, y, cw[0])
            else:
                # 3D eggshell shading: warm bright upper-left belly, cool shade lower-right
                nx = (x - cx) / max(1.0, rx)
                ny = (y - 15) / 14.0
                shade = -0.55 * nx + -0.55 * ny
                if shade > 0.32:
                    col = wh[6]
                elif shade > 0.02:
                    col = wh[5]
                elif shade > -0.28:
                    col = wh[4]
                elif shade > -0.55:
                    col = cw[3]
                else:
                    col = cw[2]
                cv.set(x, y, col)

    # Bottom outline clean curve
    for x in range(7, 36):
        if cv.get(x, 29) != CLEAR:
            cv.set(x, 29, cw[0])

    # Wide 3/4 elliptical top plane (y=5..18 -> 14px deep top!)
    # Outer rim outline
    cv.ellipse_fill(cx, 11.8, 19.8, 6.8, cw[0])
    # Sculptural porcelain rim top surface
    cv.ellipse_fill(cx, 11.8, 18.8, 5.9, wh[5])
    # Top-left bright highlight along rim
    for x in range(4, 38):
        for y in range(6, 18):
            nx = (x - cx) / 18.8
            ny = (y - 11.8) / 5.9
            d2 = nx * nx + ny * ny
            if 0.72 <= d2 <= 1.0 and (nx + ny) < 0.15:
                cv.set(x, y, wh[6])

    # Inner recessed tub cavity (y=7..16)
    cv.ellipse_fill(cx, 11.7, 16.4, 4.4, cw[1])
    # Inner north porcelain wall visible above waterline (3D basin depth!)
    cv.ellipse_fill(cx, 12.0, 15.8, 4.0, cw[3])
    for x in range(7, 36):
        if cv.get(x, 8) == cw[3]:
            cv.set(x, 8, cw[4])

    # Sparkling turquoise-cyan warm bathwater surface (y=9..15)
    cv.ellipse_fill(cx, 12.6, 15.5, 3.4, tl[3])
    cv.ellipse_fill(cx - 1.0, 12.7, 13.8, 2.8, tl[4])
    cv.ellipse_fill(cx - 2.0, 12.9, 10.5, 2.0, gl[5])

    # Water ripples & turquoise highlights
    cv.hline(11, 18, 11, tl[5])
    cv.hline(20, 29, 13, tl[5])
    cv.hline(14, 23, 14, gl[6])
    cv.set(16, 12, wh[6])
    cv.set(25, 11, wh[6])

    # Lush bubbly white bath foam clusters (especially near right tap splash & left curve)
    foam_blobs = [
        (31, 11, 3.2, 1.6),
        (34, 12, 2.3, 1.4),
        (28, 13, 2.2, 1.2),
        (10, 12, 2.6, 1.4),
        (13, 13, 2.0, 1.1),
        (21, 10, 2.1, 1.0),
    ]
    for fx, fy, frx, fry in foam_blobs:
        cv.ellipse_fill(fx, fy, frx, fry, cw[4])
        cv.ellipse_fill(fx - 0.3, fy - 0.3, max(1.0, frx - 0.7), max(0.8, fry - 0.5), wh[6])
    for bx, by in [(19, 12), (24, 14), (27, 11), (15, 14), (32, 13)]:
        cv.set(bx, by, wh[6])

    # Smooth parametric front rim highlight & 1px under-lip shadow arc
    for x in range(4, 40):
        nx = (x - cx) / 18.8
        if abs(nx) <= 0.98:
            y_front = int(round(11.8 + 5.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            cv.set(x, y_front - 1, wh[5])
            cv.set(x, y_front, wh[6])
            if cv.get(x, y_front + 1) != cw[0]:
                cv.set(x, y_front + 1, cw[2])

    # Arched gold tap gooseneck spout curving over right rim + pouring water stream
    cv.rect(38, 2, 43, 3, yl[4])
    cv.hline(38, 42, 2, yl[5])
    cv.hline(39, 42, 4, yl[1])
    cv.rect(37, 3, 38, 6, yl[4])
    cv.set(37, 3, yl[5])
    cv.set(36, 5, yl[3])
    cv.set(36, 6, yl[2])
    # Sparkling water stream from gold spout into foam
    cv.vline(36, 7, 11, gl[6])
    cv.vline(37, 7, 10, tl[4])
    cv.set(36, 9, wh[6])
    # Gold mixer lever & handheld shower wand on bracket + small hose loop
    cv.hline(44, 46, 14, yl[4])
    cv.set(46, 13, yl[5])
    cv.set(41, 15, yl[2])
    cv.vline(40, 13, 17, yl[4])
    cv.set(40, 13, yl[5])
    cv.line(40, 18, 42, 21, yl[2])

    return cv.save("mo2k-c04-bathtub-freestand")


# ---------------------------------------------------------------------------
# 2. mo2k-c04-bathtub-builtin (3x2 = 48x32, Form Class A)
# Built-in modern tiled bathtub with wooden bath caddy tray holding book,
# candle, and rubber duck (+ neat gathered shower curtain tie-back on left)
# ---------------------------------------------------------------------------
def gen_bathtub_builtin() -> Path:
    cv = Canvas(48, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    ti = R["tile"]
    tl = R["teal"]
    gl = R["glass"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    st = R["steel"]
    ink = R["ink"]

    # Ground contact shadow
    cv.rect(2, 30, 46, 31, ink[1])

    # Strict rectangular 3/4 built-in tub housing (x=1..46, y=4..29) — vertical left & right walls!
    cv.rect(1, 4, 46, 29, ti[0])

    # Top 3/4 tiled deck surround (y=5..17 -> 13px deep top surface!)
    cv.rect(2, 5, 45, 17, cw[4])
    # Subtle tile grid on deck surround
    for gx in range(8, 44, 8):
        cv.vline(gx, 5, 17, cw[3])
    cv.hline(2, 45, 5, wh[5])
    cv.hline(2, 45, 17, wh[6])  # Crisp 1px front deck edge highlight

    # 1px under-eave shadow below deck front lip (y=18)
    cv.hline(2, 45, 18, ti[1])

    # Front tiled apron vertical face (y=19..28)
    cv.rect(2, 19, 45, 28, cw[3])
    # Clean architectural bathroom tile pattern on front apron (7x3px tiles)
    for ty in (19, 22, 25):
        cv.hline(2, 45, ty, ti[4])
        for tx in range(2, 45):
            if (tx + (3 if ty == 22 else 0)) % 7 == 0:
                cv.vline(tx, ty, min(28, ty + 2), ti[3])
            elif ty + 1 <= 28:
                cv.set(tx, ty + 1, cw[4] if tx < 32 else cw[3])
    # Bottom baseboard shadow above floor
    cv.hline(2, 45, 28, ti[2])

    # Recessed inner rectangular-rounded porcelain tub basin (x=7..43, y=6..16)
    cv.rect(7, 6, 43, 16, ti[1])
    cv.rect(8, 7, 42, 15, cw[2])  # North inner porcelain wall (y=7..8)
    cv.hline(8, 42, 7, wh[5])
    cv.hline(8, 42, 8, cw[3])

    # Warm sparkling turquoise bathwater (y=9..15)
    cv.rect(8, 9, 42, 15, tl[3])
    cv.rect(9, 10, 41, 14, tl[4])
    cv.hline(10, 23, 11, tl[5])
    cv.hline(12, 22, 13, gl[5])
    cv.hline(34, 41, 12, tl[5])
    cv.hline(35, 40, 14, gl[6])

    # Soft bubble foam pockets along corners of water
    for fx, fy in [(9, 10), (10, 10), (11, 10), (9, 11), (39, 10), (40, 10), (41, 10), (41, 11), (37, 14), (38, 14)]:
        cv.set(fx, fy, wh[6])
    for fx, fy in [(12, 10), (10, 12), (38, 10), (40, 12), (21, 14)]:
        cv.set(fx, fy, cw[5])

    # Chrome wall/deck mixer tap on left inner rim (x=7..10, y=7..11)
    cv.rect(7, 8, 9, 10, st[4])
    cv.set(8, 8, st[6])
    cv.set(10, 10, st[5])
    cv.set(10, 11, gl[6])

    # Cute floating yellow RUBBER DUCK (x=14..18, y=9..13)
    cv.rect(14, 11, 18, 13, yl[4])
    cv.rect(15, 9, 17, 11, yl[5])
    cv.set(14, 12, yl[3])
    cv.set(18, 11, yl[5])  # tail perk
    cv.set(16, 12, yl[3])  # wing contour
    cv.set(15, 10, ink[0])  # duck eye
    cv.set(13, 10, og[3])  # orange beak
    cv.set(14, 10, og[4])

    # Cedar WOODEN BATH CADDY TRAY bridging north-to-south across rims (x=25..34, y=5..18)
    cv.rect(25, 5, 34, 18, cd[1])
    cv.rect(26, 5, 33, 17, cd[4])
    cv.vline(26, 5, 17, cd[5])
    cv.vline(29, 5, 17, cd[3])  # plank slat groove
    cv.vline(33, 5, 17, cd[2])
    cv.hline(26, 33, 17, cd[5])  # front caddy bevel
    cv.hline(25, 34, 18, cd[1])  # caddy front lip shadow

    # Open BOOK on wooden caddy (x=27..32, y=6..10)
    cv.rect(27, 6, 32, 10, rd[2])  # red hardcover edge
    cv.rect(27, 6, 32, 9, wh[5])
    cv.rect(27, 6, 29, 9, wh[6])  # left page bright
    cv.vline(30, 6, 9, cw[2])     # book spine crease
    cv.set(28, 7, cw[2])
    cv.set(28, 8, cw[2])
    cv.set(31, 7, cw[2])

    # Glowing SCENTED CANDLE on caddy (x=28..31, y=12..16)
    cv.rect(28, 13, 31, 16, R["cream"][5])
    cv.vline(28, 13, 16, R["cream"][6])
    cv.vline(31, 13, 16, R["cream"][3])
    cv.set(29, 11, yl[5])  # flame tip
    cv.set(29, 12, og[4])  # flame core
    cv.set(30, 12, yl[4])

    # Sleek chrome curtain rod on left post & neatly tied-back pleated shower curtain on far left (x=1..6)
    cv.rect(1, 2, 7, 3, st[3])
    cv.hline(1, 7, 2, st[5])
    for rx in (2, 4, 6):
        cv.set(rx, 2, st[6])
    # Pleated white/aqua curtain gathered neatly on left (x=2..6, y=3..28) so 3/4 tub top stays 88% open
    for y in range(3, 29):
        wobble = 1 if 13 <= y <= 17 else 0
        left_x = 2
        right_x = 6 - wobble
        cv.set(left_x, y, ti[1])
        for x in range(left_x + 1, right_x + 1):
            if (x - left_x) % 2 == 1:
                cv.set(x, y, wh[6] if y < 22 else wh[5])
            else:
                cv.set(x, y, gl[6] if y % 6 == 0 else cw[3])
        cv.set(right_x + 1, y, ti[1])
    # Teal tie-back ribbon sash at y=15
    cv.hline(2, 6, 15, tl[3])
    cv.hline(3, 5, 15, tl[5])

    return cv.save("mo2k-c04-bathtub-builtin")


# ---------------------------------------------------------------------------
# 3. mo2k-c04-bathtub-clawfoot (3x2 = 48x32, Form Class A)
# Classic white enamel roll-top clawfoot bathtub on brass lion-paw feet
# with handheld telephone shower
# ---------------------------------------------------------------------------
def gen_bathtub_clawfoot() -> Path:
    cv = Canvas(48, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    ink = R["ink"]

    # Ground shadow beneath suspended belly & clawfeet
    cv.ellipse_fill(24.0, 29.0, 18.5, 2.0, ink[1])

    # Rear darker brass clawfeet peeking slightly higher (3/4 depth offset)
    for rx in (12, 34):
        cv.rect(rx, 25, rx + 2, 28, yl[1])
        cv.set(rx, 28, yl[0])
        cv.set(rx + 2, 28, yl[0])

    # Curved vintage cast-iron glossy white enameled tub belly (x=3..44, y=12..27)
    cx = 23.5
    for y in range(12, 28):
        t = max(0.0, (y - 14) / 13.0)
        rx = 20.0 - 4.8 * (t ** 1.6)
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 27:
                cv.set(x, y, cw[0])
            else:
                nx = (x - cx) / max(1.0, rx)
                ny = (y - 17) / 10.0
                # Smooth 3D enamel bowl curvature (glossy white belly + cool porcelain under-curve)
                if ny < 0.32 and nx < 0.28:
                    col = wh[6]
                elif ny < 0.58 and nx < 0.55:
                    col = wh[5]
                elif ny < 0.78 and nx < 0.78:
                    col = cw[4]
                else:
                    col = cw[3] if y < 26 else cw[2]
                cv.set(x, y, col)

    # Wide 3/4 rolled-lip porcelain rim (y=5..18 -> 14px deep 3/4 oval-stadium top!)
    cv.ellipse_fill(cx, 11.6, 20.8, 6.6, cw[0])
    cv.ellipse_fill(cx, 11.6, 19.8, 5.8, wh[5])
    # Sculpted thick roll-top outer shine
    for x in range(4, 44):
        for y in range(6, 18):
            nx = (x - cx) / 19.8
            ny = (y - 11.6) / 5.8
            d2 = nx * nx + ny * ny
            if 0.68 <= d2 <= 1.0 and (nx * 0.4 + ny) < 0.25:
                cv.set(x, y, wh[6])

    # Inner basin outline & visible north enamel wall (y=7..9)
    cv.ellipse_fill(cx, 11.8, 17.0, 4.3, cw[1])
    cv.ellipse_fill(cx, 12.0, 16.4, 3.9, cw[3])
    cv.hline(10, 37, 8, wh[4])

    # Sparkling turquoise-cyan bathwater + fluffy soap bubbles (y=9..15)
    cv.ellipse_fill(cx, 12.6, 16.0, 3.3, tl[3])
    cv.ellipse_fill(cx, 12.7, 14.2, 2.7, tl[4])
    cv.ellipse_fill(cx + 1.0, 12.8, 10.5, 1.9, gl[5])
    cv.hline(15, 24, 12, tl[5])
    cv.hline(25, 34, 13, gl[6])
    # Bubble mounds near left tap
    for fx, fy, rx, ry in [(12, 12, 3.0, 1.5), (16, 13, 2.2, 1.2), (34, 12, 2.4, 1.3)]:
        cv.ellipse_fill(fx, fy, rx, ry, cw[5])
        cv.ellipse_fill(fx - 0.3, fy - 0.3, rx - 0.8, ry - 0.5, wh[6])

    # Smooth parametric 1px front rolled lip & 1px under-roll shadow
    for x in range(4, 43):
        nx = (x - cx) / 19.8
        if abs(nx) <= 0.98:
            y_front = int(round(11.6 + 5.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            cv.set(x, y_front - 1, wh[5])
            cv.set(x, y_front, wh[6])
            if cv.get(x, y_front + 1) != cw[0]:
                cv.set(x, y_front + 1, cw[2])

    # Four sculpted BRASS LION-PAW CLAWFEET (prominent front pair gripping belly at x=7..11 & x=36..40)
    for fx in (7, 36):
        # Upper acanthus leaf bracket gripping tub curve
        cv.rect(fx, 23, fx + 4, 29, yl[0])
        cv.rect(fx + 1, 23, fx + 3, 26, yl[3])
        cv.set(fx + 2, 22, yl[4])
        cv.set(fx + 1, 24, yl[5])
        # Sculpted lion-paw toes flaring at floor (y=28..30)
        cv.rect(fx, 27, fx + 4, 29, yl[4])
        cv.set(fx, 29, yl[5])
        cv.set(fx + 2, 29, yl[5])
        cv.set(fx + 4, 29, yl[3])
        cv.set(fx + 1, 29, og[1])  # claw toe separation
        cv.set(fx + 3, 29, og[1])
        cv.hline(fx, fx + 4, 30, yl[0])

    # Classic brass TELEPHONE SHOWER MIXER rising on left rim (x=6..14, y=1..12)
    # Dual brass riser pillars
    cv.vline(8, 4, 10, yl[3])
    cv.vline(11, 4, 9, yl[4])
    # Cross-handle valves
    cv.hline(6, 13, 6, yl[4])
    cv.set(6, 6, yl[5])
    cv.set(13, 6, yl[5])
    # Telephone shower cradle & white-porcelain-grip brass handset horizontally cradled at y=1..3
    cv.rect(6, 2, 13, 3, yl[3])
    cv.rect(8, 2, 11, 2, wh[6])  # classic white porcelain telephone handle grip!
    cv.rect(5, 1, 7, 3, yl[4])   # left bell showerhead
    cv.set(5, 2, yl[5])
    cv.rect(12, 1, 13, 3, yl[4])
    # Brass spout & flexible hose loop
    cv.rect(10, 7, 12, 9, yl[4])
    cv.vline(12, 9, 11, gl[6])   # water trickle
    cv.line(6, 4, 5, 9, yl[2])
    cv.line(5, 9, 7, 11, yl[3])

    return cv.save("mo2k-c04-bathtub-clawfoot")


# ---------------------------------------------------------------------------
# 4. mo2k-c04-bathtub-jacuzzi (3x3 = 48x48, Form Class A)
# Luxury built-in corner whirlpool Jacuzzi tub with bubbling cyan water jets,
# headrest pillows, and control keypad
# ---------------------------------------------------------------------------
def gen_bathtub_jacuzzi() -> Path:
    cv = Canvas(48, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]
    kr = R["kuro"]
    cd = R["cedar"]
    bl = R["blue"]
    ink = R["ink"]

    # Ground contact shadow
    cv.rect(2, 46, 46, 47, ink[1])

    # Strict vertical-walled 3/4 built-in spa platform housing (x=1..46, y=3..45)
    cv.rect(1, 3, 46, 45, kr[0])

    # Huge 3/4 veined-marble spa top deck (y=4..29 -> 26px deep 3/4 top!)
    cv.rect(2, 4, 45, 29, wh[5])
    cv.hline(2, 45, 4, wh[6])
    cv.vline(2, 4, 29, wh[6])
    # Delicate luxury Carrara marble diagonal veins across top deck
    for vx, vy in [
        (4, 6), (5, 7), (6, 7), (7, 8),
        (38, 6), (39, 7), (40, 8), (41, 8),
        (4, 24), (5, 25), (6, 26), (7, 26),
        (33, 27), (34, 28), (22, 5), (23, 6),
    ]:
        cv.set(vx, vy, cw[3])
        cv.set(vx + 1, vy, cw[4])

    # Crisp 2px bullnose marble front ledge (y=29..30) + 1px overhang shadow (y=31)
    cv.hline(2, 45, 29, wh[6])
    cv.hline(2, 45, 30, cw[4])
    cv.hline(2, 45, 31, kr[1])

    # Front architectural slatted cedar-wood & slate spa skirt (y=32..44)
    cv.rect(2, 32, 45, 44, cd[2])
    for y in range(32, 44):
        col = cd[4] if y % 3 == 1 else (cd[3] if y % 3 == 2 else cd[1])
        cv.hline(3, 44, y, col)
    # Left & right slate corner pilasters on front face
    cv.rect(2, 32, 6, 44, kr[2])
    cv.vline(6, 32, 44, kr[3])
    cv.rect(41, 32, 45, 44, kr[2])
    cv.vline(41, 32, 44, kr[1])

    # Integrated 3/4 front spa entry step (x=12..35, y=39..46)
    cv.rect(11, 39, 36, 46, kr[0])
    cv.rect(12, 40, 35, 42, cd[5])  # 3px 3/4 wooden step top
    cv.hline(12, 35, 40, cd[6])
    cv.hline(12, 35, 43, cd[2])     # step front riser
    cv.hline(12, 35, 44, cd[3])
    cv.hline(12, 35, 45, cd[1])

    # Recessed chamfered-octagon whirlpool basin (x=7..40, y=8..26)
    for y in range(8, 27):
        cut = max(0, 11 - y) + max(0, y - 23)
        x0 = 7 + cut
        x1 = 40 - cut
        cv.hline(x0, x1, y, cw[1])
        if 9 <= y <= 25:
            cv.hline(x0 + 1, x1 - 1, y, cw[3] if y <= 11 else tl[3])

    # Inner ergonomic submerged bench shelf & north porcelain wall (y=9..12)
    cv.hline(10, 37, 9, wh[4])
    cv.hline(9, 38, 10, cw[3])
    cv.hline(8, 39, 11, cw[2])

    # Chrome hydro-massage JET NOZZLES along inner walls
    for jx in (13, 20, 27, 34):
        cv.rect(jx, 10, jx + 1, 11, st[2])
        cv.set(jx, 10, st[5])
    cv.rect(8, 16, 9, 17, st[4])
    cv.rect(38, 16, 39, 17, st[4])

    # Vigorous bubbling cyan Jacuzzi water & aerated white jet plumes (y=12..25)
    for y in range(12, 26):
        cut = max(0, y - 23)
        x0 = 8 + cut
        x1 = 39 - cut
        cv.hline(x0, x1, y, tl[4] if 13 <= y <= 23 else tl[3])
    cv.rect(11, 14, 36, 22, gl[5])
    cv.rect(14, 16, 33, 20, tl[5])

    # Foaming white whirlpool jet plumes radiating inward from nozzles
    jet_plumes = [
        (13, 13, 2.3, 1.5), (20, 13, 2.3, 1.5), (27, 13, 2.3, 1.5), (34, 13, 2.3, 1.5),
        (11, 17, 2.6, 1.6), (36, 17, 2.6, 1.6),
        (16, 22, 2.8, 1.4), (31, 22, 2.8, 1.4), (24, 18, 3.2, 1.6),
    ]
    for fx, fy, rx, ry in jet_plumes:
        cv.ellipse_fill(fx, fy, rx, ry, gl[6])
        cv.ellipse_fill(fx, fy, max(1.0, rx - 0.8), max(0.8, ry - 0.5), wh[6])

    # Two plush charcoal spa HEADREST PILLOWS mounted on back rim (x=11..19 & x=28..36, y=4..8)
    for px0 in (11, 28):
        cv.rect(px0 + 1, 4, px0 + 7, 8, kr[0])
        cv.rect(px0, 5, px0 + 8, 7, kr[0])
        cv.rect(px0 + 1, 5, px0 + 7, 7, kr[3])
        cv.hline(px0 + 2, px0 + 6, 5, kr[4])

    # Left deck chrome waterfall spout & 2 diverter dials (x=3..7, y=13..21)
    cv.rect(4, 13, 7, 15, st[4])
    cv.hline(4, 7, 13, st[6])
    cv.rect(7, 14, 8, 16, gl[6])  # waterfall sheet into tub
    cv.rect(4, 17, 5, 18, st[5])
    cv.rect(4, 20, 5, 21, st[5])

    # Front-right flush digital CONTROL KEYPAD with glowing cyan/blue LEDs (x=36..43, y=25..28)
    cv.rect(36, 25, 43, 28, kr[1])
    cv.rect(37, 26, 42, 27, kr[2])
    cv.set(38, 26, tl[5])
    cv.set(39, 26, tl[5])
    cv.set(41, 26, bl[4])
    cv.set(38, 27, R["red"][4])
    cv.set(41, 27, wh[6])

    return cv.save("mo2k-c04-bathtub-jacuzzi")


# ---------------------------------------------------------------------------
# 5. mo2k-c04-bathtub-hinoki (3x2 = 48x32, Form Class A)
# Traditional-modern Japanese/Korean fragrant cedar hinoki wooden soaking tub
# steaming with warm water and wooden ladle
# ---------------------------------------------------------------------------
def gen_bathtub_hinoki() -> Path:
    cv = Canvas(48, 32)
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    kr = R["kuro"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    yl = R["yellow"]
    gn = R["green"]
    ink = R["ink"]

    # Ground shadow under tub skids
    cv.rect(3, 30, 45, 31, ink[1])

    # Wooden skid feet at bottom left & right
    cv.rect(5, 29, 10, 30, wd[1])
    cv.rect(37, 29, 42, 30, wd[1])

    # Strict vertical-sided rectangular box-jointed hinoki tub (x=2..45, y=5..29)
    cv.rect(2, 5, 45, 29, wd[0])

    # Thick 3px hinoki top rim frame (y=6..18 -> 13px deep 3/4 top!)
    cv.rect(3, 6, 44, 18, cd[5])
    cv.hline(3, 44, 6, cd[6])
    cv.hline(3, 44, 18, cd[6])  # bright 1px front plank bevel
    # Authentic box-jointed corner tenons at all 4 corners
    for cx0, cy0 in [(3, 6), (42, 6), (3, 16), (42, 16)]:
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 2, cd[3])
        cv.set(cx0 + 1, cy0 + 1, cd[4])

    # Recessed inner wooden basin (x=6..41, y=8..16)
    cv.rect(6, 8, 41, 16, wd[1])
    # Visible north & side inner cedar staves above water (y=9..10)
    cv.rect(7, 9, 40, 10, cd[3])
    for sx in range(11, 40, 6):
        cv.vline(sx, 9, 10, cd[2])

    # Crystal-warm steaming aqua mineral water (y=11..15)
    cv.rect(7, 11, 40, 15, tl[3])
    cv.rect(8, 11, 39, 14, tl[4])
    cv.hline(10, 26, 12, gl[5])
    cv.hline(14, 23, 13, tl[5])
    cv.hline(25, 33, 14, gl[6])

    # Two fragrant golden YUZU citrus fruits floating in the hinoki bath
    for yx, yy in [(13, 12), (18, 13)]:
        cv.rect(yx, yy, yx + 1, yy + 1, yl[4])
        cv.set(yx, yy, yl[5])
        cv.set(yx + 1, yy - 1, gn[3])

    # 1px under-rim shadow (y=19) separating thick rim overhang from front staves
    cv.hline(3, 44, 19, wd[1])

    # Front vertical/horizontal hinoki cedar plank wall (y=20..28)
    for y in range(20, 29):
        base = cd[4] if y < 24 else cd[3]
        cv.hline(3, 44, y, base)
    # Individual vertical stave seams & warm woodgrain highlights
    for sx in range(3, 44):
        if sx % 5 == 0:
            cv.vline(sx, 20, 28, cd[2])
        elif sx % 5 == 1 and sx < 38:
            cv.vline(sx, 20, 25, cd[5])
        elif sx % 7 == 3:
            cv.set(sx, 23, fw[4])
    # Corner mortise finger-joints down the front left & right edges
    for y in range(20, 29, 2):
        cv.rect(3, y, 4, y, cd[2])
        cv.rect(43, y, 44, y, cd[1])

    # Two traditional dark copper-iron horizontal binding bands (y=22 & y=26)
    for by in (22, 26):
        cv.hline(3, 44, by, kr[1])
        cv.hline(4, 40, by, kr[2])
        for rx in (7, 19, 29, 40):
            cv.set(rx, by, kr[4])  # metal rivet glint

    # Wooden HINOKI LADLE / SCOOP (hishaku) resting diagonally on right rim (x=32..43, y=7..15)
    # Round wooden cup bowl (x=32..37, y=9..14)
    cv.ellipse_fill(34.5, 11.5, 3.0, 2.5, wd[1])
    cv.ellipse_fill(34.5, 11.3, 2.2, 1.8, cd[5])
    cv.ellipse_fill(34.5, 11.4, 1.3, 1.0, cd[2])  # hollow inside scoop
    cv.set(34, 11, gl[5])  # drop of water inside ladle
    # Long wooden handle angling up-right across rim corner
    cv.line(37, 10, 43, 6, cd[6])
    cv.line(37, 11, 43, 7, cd[3])

    # Rising white pixel steam wisps (y=1..8)
    draw_steam_wisps(cv, [11, 21, 29], 7)

    return cv.save("mo2k-c04-bathtub-hinoki")


# ---------------------------------------------------------------------------
# 6. mo2k-c04-shower-glass-booth (2x3 = 32x48, Form Class B)
# Frameless clear-glass walk-in shower enclosure with chrome rain showerhead,
# niche bottles, and tiled floor drain — thin 1px glass top edge, NO 5px roof!
# ---------------------------------------------------------------------------
def gen_shower_glass_booth() -> Path:
    cv = Canvas(32, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    ti = R["tile"]
    gl = R["glass"]
    st = R["steel"]
    tl = R["teal"]
    pk = R["pink"]
    cr = R["cream"]
    ink = R["ink"]

    # Ground shadow at base
    cv.rect(3, 46, 29, 47, ink[1])

    # Outer shower stall frame silhouette (x=2..29, y=3..45)
    cv.rect(2, 3, 29, 45, ti[0])

    # Back tiled shower wall (y=4..35):
    # Left zone x=3..16 is seen THROUGH clear glass (cooler aqua-tinted tile tone),
    # Right zone x=18..28 is the open walk-in zone (direct bright coolwhite tile tone).
    for y in range(4, 36):
        for x in range(3, 29):
            in_glass = x <= 16
            grout = (y % 5 == 0) or ((x + (3 if (y // 5) % 2 else 0)) % 6 == 0)
            if in_glass:
                col = ti[3] if grout else (gl[5] if (x + y) % 7 == 0 else ti[5])
            else:
                col = cw[2] if grout else cw[4]
            cv.set(x, y, col)

    # Recessed WALL SHAMPOO NICHE visible behind clear glass (x=5..13, y=17..23)
    cv.rect(5, 17, 13, 23, ti[1])
    cv.rect(6, 18, 12, 22, ti[2])
    cv.hline(6, 12, 23, ti[4])  # niche bottom ledge
    # 3 spa pump bottles inside niche
    cv.rect(6, 19, 7, 22, tl[4])
    cv.set(6, 18, wh[5])
    cv.rect(9, 19, 10, 22, pk[4])
    cv.set(9, 18, wh[5])
    cv.vline(11, 20, 22, cr[5])

    # Chrome OVERHEAD RAIN SHOWERHEAD & wall mixer cleanly in right zone (x=19..27, y=5..28)
    cv.vline(26, 5, 26, st[4])
    cv.vline(27, 5, 26, st[2])
    # Top arched arm + thin 3/4 oval chrome rain showerhead disk (x=19..25, y=5..9)
    cv.hline(21, 26, 5, st[5])
    cv.rect(19, 7, 24, 8, st[5])
    cv.hline(20, 23, 6, st[6])
    cv.hline(19, 24, 9, st[3])
    # Falling water droplets beneath rain head
    for wx, wy in [(19, 11), (21, 13), (23, 11), (24, 14), (20, 16), (22, 18), (24, 20)]:
        cv.set(wx, wy, wh[6] if wy % 2 == 0 else gl[6])
    # Chrome thermostatic mixer bar & handheld shower wand + hose
    cv.hline(23, 27, 22, st[5])
    cv.set(23, 22, st[6])
    cv.rect(24, 17, 25, 20, st[5])
    cv.line(25, 23, 26, 28, st[3])
    cv.line(26, 28, 25, 21, st[4])

    # Bottom 3/4 TILED SHOWER FLOOR PAN (y=36..43 -> 8px deep horizontal floor plane!)
    for y in range(36, 44):
        for x in range(3, 29):
            grout = (y == 39 or y == 42) or (x % 5 == 0)
            if x <= 16:
                cv.set(x, y, ti[4] if grout else gl[6])
            else:
                cv.set(x, y, cw[3] if grout else cw[5])
    cv.hline(3, 28, 36, ti[2])  # wall-to-floor corner crease

    # Brushed-steel square FLOOR DRAIN GRATE in shower floor (x=19..24, y=39..41)
    cv.rect(19, 39, 24, 41, st[2])
    cv.set(20, 40, st[0])
    cv.set(22, 40, st[0])
    cv.set(23, 40, st[4])

    # Slim 2px white acrylic 3/4 front threshold curb (y=44..45)
    cv.hline(3, 28, 44, wh[6])
    cv.hline(3, 28, 45, cw[3])

    # FRAMELESS CLEAR-GLASS ENCLOSURE PANEL (x=2..17, y=3..43)
    # Strictly 1px razor-thin top glass bevel & slim chrome stabilizer bar (NO clunky 5px roof!)
    cv.hline(2, 29, 3, st[4])     # 1px slim top stabilizer rod across walk-in
    cv.hline(3, 17, 4, wh[6])     # 1px crisp top tempered-glass polished edge
    cv.vline(17, 4, 44, wh[6])    # exposed vertical polished edge of frameless glass!
    cv.vline(16, 4, 44, gl[5])
    # Small chrome wall-to-glass mounting hinge clips on left edge
    cv.rect(2, 10, 4, 11, st[5])
    cv.rect(2, 34, 4, 35, st[5])
    # Sleek vertical chrome towel/pull bar on glass (x=14, y=21..27)
    cv.vline(14, 21, 27, st[6])
    cv.set(15, 21, st[3])
    cv.set(15, 27, st[3])

    # Crisp diagonal white/ice specular reflection streaks across glass panel
    cv.line(5, 13, 13, 5, wh[6])
    cv.line(6, 13, 14, 5, gl[6])
    cv.line(5, 32, 14, 23, gl[6])
    cv.line(6, 33, 13, 26, wh[6])
    cv.line(8, 41, 15, 34, wh[6])

    return cv.save("mo2k-c04-shower-glass-booth")


# ---------------------------------------------------------------------------
# 7. mo2k-c04-shower-black-grid (2x3 = 32x48, Form Class B)
# Industrial matte-black grid-frame glass shower booth with brass rain shower
# and warm tile interior — slim 1~2px black frame top, NO clunky 5px roof!
# ---------------------------------------------------------------------------
def gen_shower_black_grid() -> Path:
    cv = Canvas(32, 48)
    kr = R["kuro"]
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    fl = R["foliage"]
    wh = R["white"]
    gl = R["glass"]
    ink = R["ink"]

    # Ground contact shadow
    cv.rect(3, 46, 29, 47, ink[1])

    # Outer enclosure bounds (x=2..29, y=3..45)
    cv.rect(2, 3, 29, 45, kr[0])

    # Warm travertine / subway tile interior back wall (y=4..35):
    # Behind tinted Crittall glass (x=3..16): slightly muted warm-stone tone (stone/kinari),
    # Direct open walk-in entrance on right (x=18..28): bright warm cream tile!
    for y in range(4, 36):
        for x in range(3, 29):
            grout = (y % 5 == 0) or ((x + (3 if (y // 5) % 2 else 0)) % 6 == 0)
            if x <= 16:
                col = st[2] if grout else (kn[3] if (x + y) % 5 else kn[4])
            else:
                col = cr[2] if grout else (cr[5] if y < 24 else cr[4])
            cv.set(x, y, col)

    # Warm recessed shampoo niche behind grid glass (x=4..11, y=16..22)
    cv.rect(4, 16, 11, 22, st[1])
    cv.rect(5, 17, 10, 21, st[2])
    # Amber apothecary bottle & green botanical bottle
    cv.rect(6, 18, 7, 21, og[3])
    cv.set(6, 17, kr[1])
    cv.rect(9, 19, 10, 21, fl[4])
    cv.set(9, 18, yl[4])

    # Brushed BRASS RAIN SHOWER assembly cleanly in warm open right zone (x=19..27, y=5..28)
    cv.vline(26, 5, 26, yl[3])
    cv.vline(27, 5, 26, yl[1])
    cv.hline(21, 26, 5, yl[4])
    # Wide brass rain head disk (x=19..24, y=7..9)
    cv.rect(19, 7, 24, 8, yl[4])
    cv.hline(20, 23, 6, yl[5])
    cv.hline(19, 24, 9, yl[2])
    # Sparkling warm shower droplets
    for wx, wy in [(19, 11), (21, 12), (23, 15), (20, 14), (22, 18)]:
        cv.set(wx, wy, wh[6] if wy % 2 == 1 else gl[6])
    # Brass mixer valve & handheld brass wand
    cv.hline(23, 27, 22, yl[4])
    cv.set(23, 22, yl[5])
    cv.rect(24, 17, 25, 20, yl[5])
    cv.line(25, 23, 27, 27, yl[2])

    # Bottom 3/4 warm stone shower pan floor (y=36..43 -> 8px deep 3/4 floor!)
    for y in range(36, 44):
        for x in range(3, 29):
            grout = (y == 40) or (x % 6 == 0)
            if x <= 16:
                cv.set(x, y, st[3] if grout else kn[4])
            else:
                cv.set(x, y, cr[3] if grout else cr[5])
    cv.hline(3, 28, 36, st[2])

    # Matte-black & brass linear floor drain grate (x=19..26, y=39..40)
    cv.rect(19, 39, 26, 40, kr[1])
    cv.hline(20, 25, 39, yl[2])

    # Slim 2px matte-black & stone threshold curb (y=44..45)
    cv.hline(3, 28, 44, kr[3])
    cv.hline(3, 28, 45, kr[1])

    # INDUSTRIAL MATTE-BLACK CRITTALL GRID-FRAME GLASS PARTITION (x=2..17, y=3..44)
    # Slim 1~2px matte-black header bar & outer frame (NEVER a 5px roof!)
    cv.hline(2, 29, 3, kr[1])   # 1px top tie bar across opening
    cv.hline(2, 17, 4, kr[2])   # 1px upper steel frame highlight
    cv.vline(2, 3, 45, kr[0])
    cv.vline(3, 4, 44, kr[1])
    cv.vline(17, 3, 44, kr[0])  # crisp right vertical steel stile
    cv.vline(16, 4, 44, kr[2])

    # 1px crisp matte-black grid mullions & transoms (3 columns x 4 rows of panes)
    for mx in (7, 12):
        cv.vline(mx, 4, 43, kr[0])
    for my in (13, 23, 33):
        cv.hline(3, 16, my, kr[0])

    # Diagonal white/glass reflection streaks inside individual panes
    pane_streaks = [
        (4, 10, 6, 8),
        (8, 11, 11, 8),
        (13, 10, 15, 8),
        (8, 21, 11, 18),
        (4, 31, 6, 29),
        (13, 31, 15, 29),
        (8, 41, 11, 38),
    ]
    for x0, y0, x1, y1 in pane_streaks:
        cv.line(x0, y0, x1, y1, wh[6])
        cv.set(min(15, x0 + 1), y0, gl[6])

    return cv.save("mo2k-c04-shower-black-grid")


# ---------------------------------------------------------------------------
# 8. mo2k-c04-shower-column-pan (1x3 = 16x48, Form Class B)
# Wall-mounted brushed-steel hydromassage shower column with overhead rain head,
# body jets, and hand wand
# ---------------------------------------------------------------------------
def gen_shower_column_pan() -> Path:
    cv = Canvas(16, 48)
    st = R["steel"]
    kr = R["kuro"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    bl = R["blue"]

    # Subtle wall-mount drop shadow on right & bottom of column
    cv.vline(11, 8, 42, kr[1])
    cv.hline(4, 11, 42, kr[1])

    # Main vertical brushed-stainless column housing (x=3..10, y=3..41)
    cv.rect(3, 3, 10, 41, st[0])
    for y in range(9, 41):
        cv.set(4, y, st[5])   # top-left metallic sheen edge
        cv.set(5, y, st[6] if y < 26 else st[5])
        cv.set(6, y, st[4])
        cv.set(7, y, st[4])
        cv.set(8, y, st[3])
        cv.set(9, y, st[2])   # right cylinder curve shade

    # Cantilevered 3/4 forward-projecting OVERHEAD RAIN HEAD canopy (x=2..11, y=3..8)
    cv.rect(2, 3, 11, 8, st[0])
    cv.rect(3, 4, 10, 6, st[5])   # 3px 3/4 top brushed hood plane
    cv.hline(3, 9, 4, st[6])
    cv.hline(3, 10, 7, st[3])     # 1px front hood lip
    # Glowing cyan/white micro-nozzle plate on underside (y=8) + water droplets
    for nx in (4, 6, 8, 9):
        cv.set(nx, 8, gl[6])
    cv.set(5, 10, gl[6])
    cv.set(8, 11, wh[6])

    # Four recessed circular hydro-massage BODY JETS (2 pairs at y=14..15 & y=19..20)
    for jy in (14, 19):
        for jx in (5, 8):
            cv.rect(jx, jy, jx + 1, jy + 1, st[1])
            cv.set(jx, jy, tl[4])
            cv.set(jx + 1, jy + 1, st[5])

    # Flush dark glass digital temperature readout (x=5..8, y=23..26)
    cv.rect(5, 23, 8, 26, kr[0])
    cv.set(6, 24, tl[5])  # glowing "38°" LED digits
    cv.set(7, 24, wh[6])
    cv.set(6, 25, bl[4])

    # Dual polished chrome thermostatic & diverter knobs (y=28..33)
    for ky in (28, 32):
        cv.rect(5, ky, 8, ky + 2, st[2])
        cv.rect(6, ky, 7, ky + 1, st[6])
        cv.set(8, ky + 1, st[3])

    # Lower waterfall tub filler spout at bottom of column (y=37..39)
    cv.rect(5, 37, 8, 39, st[2])
    cv.hline(5, 8, 37, st[6])
    cv.hline(6, 7, 39, gl[6])

    # Side-mounted HAND SHOWER WAND on bracket (x=11..14, y=21..31) + flexible steel hose loop
    cv.hline(10, 12, 26, st[3])  # wall bracket
    # Sleek chrome hand wand head & grip
    cv.rect(12, 21, 14, 24, st[0])
    cv.rect(12, 22, 13, 23, st[6])
    cv.set(14, 22, gl[5])
    cv.vline(12, 25, 31, st[5])
    cv.vline(13, 25, 31, st[2])
    # Flexible metallic hose looping smoothly down to y=45 and up into column bottom
    hose_pts = [(12, 32), (12, 36), (12, 40), (11, 43), (10, 45), (8, 45), (7, 44), (7, 41)]
    for i in range(len(hose_pts) - 1):
        x0, y0 = hose_pts[i]
        x1, y1 = hose_pts[i + 1]
        cv.line(x0, y0, x1, y1, st[3])
    for hx, hy in [(12, 34), (12, 38), (11, 42), (9, 45), (7, 43)]:
        cv.set(hx, hy, st[5])  # ribbed stainless hose specular glints

    return cv.save("mo2k-c04-shower-column-pan")


# ---------------------------------------------------------------------------
# 9. mo2k-c04-bath-tray-caddy (2x1 = 32x16, Form Class B)
# Extendable bamboo bathtub bridge tray holding wine glass, scented candle,
# book, and bath sponge
# ---------------------------------------------------------------------------
def gen_bath_tray_caddy() -> Path:
    cv = Canvas(32, 16)
    cd = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    gl = R["glass"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    ink = R["ink"]

    # Drop shadow beneath bridge tray & extendable arms
    cv.hline(2, 30, 13, ink[1])
    cv.rect(7, 13, 25, 14, ink[1])

    # Left & right extendable bamboo grip arms (x=1..6 & x=25..30, y=7..12)
    for ax0, ax1 in [(1, 6), (25, 30)]:
        cv.rect(ax0, 7, ax1, 12, wd[0])
        cv.rect(ax0 + 1, 8, ax1 - 1, 10, cd[5])
        cv.hline(ax0 + 1, ax1 - 1, 9, cd[3])  # extendable slide groove
        cv.hline(ax0 + 1, ax1 - 1, 11, cd[3])  # front thickness
    # Non-slip white silicone rim pads at outer tips
    cv.rect(1, 8, 2, 10, wh[5])
    cv.rect(29, 8, 30, 10, wh[5])

    # Central wide 3/4 slatted bamboo caddy tray deck (x=6..25, y=5..13)
    cv.rect(6, 5, 25, 13, wd[0])
    cv.rect(7, 6, 24, 11, cd[5])
    cv.hline(7, 24, 6, cd[6])
    # Horizontal bamboo slat grooves on 3/4 top surface
    cv.hline(7, 24, 8, cd[4])
    cv.hline(7, 24, 10, cd[4])
    cv.hline(7, 24, 11, cd[6])  # crisp 1px front top edge
    cv.hline(7, 24, 12, cd[3])  # 1px wooden front thickness face

    # 1. Stemmed WINE GLASS with ruby red wine on left slot (x=7..10, y=1..10)
    cv.hline(8, 10, 10, gl[6])   # glass base foot in caddy slot
    cv.vline(9, 7, 9, gl[5])     # stem
    cv.rect(8, 2, 10, 6, gl[5])  # goblet bowl
    cv.hline(8, 10, 2, wh[6])    # crystal rim highlight
    cv.rect(8, 4, 10, 6, rd[3])  # ruby wine fill
    cv.set(8, 4, rd[4])
    cv.set(10, 5, rd[1])
    cv.set(8, 3, wh[6])          # glass glint

    # 2. Propped open BOOK on wooden reading stand (x=12..18, y=2..10)
    cv.hline(12, 18, 10, cd[2])  # bamboo book-rest bar
    cv.rect(12, 2, 18, 9, rd[2])  # hardcover border
    cv.rect(12, 2, 18, 8, cr[6])  # open pages
    cv.rect(16, 2, 18, 8, cr[5])  # right page softer light
    cv.vline(15, 2, 8, cr[2])     # center spine crease
    # Tiny readable pixel text lines
    for ty in (4, 6):
        cv.hline(13, 14, ty, cw[1])
        cv.hline(16, 17, ty, cw[1])
    cv.vline(15, 8, 10, rd[4])    # red bookmark ribbon hanging down

    # 3. Lit ivory SCENTED CANDLE in jar (x=19..21, y=3..10)
    cv.rect(19, 6, 21, 10, wh[5])
    cv.vline(19, 6, 10, wh[6])
    cv.vline(21, 6, 10, cw[3])
    cv.set(20, 3, yl[5])          # bright flame tip
    cv.set(20, 4, og[4])          # warm flame core
    cv.set(20, 5, yl[4])

    # 4. Natural porous golden BATH SPONGE / LOOFAH on right (x=22..24, y=7..10)
    cv.rect(22, 7, 24, 10, yl[4])
    cv.set(22, 7, cr[6])
    cv.set(23, 8, yl[5])
    cv.set(24, 8, yl[2])          # sponge pore dot
    cv.set(22, 9, yl[2])          # sponge pore dot
    cv.set(24, 10, cd[2])

    return cv.save("mo2k-c04-bath-tray-caddy")


# ---------------------------------------------------------------------------
# 10. mo2k-c04-outdoor-onsen-tub (3x2 = 48x32, Form Class A)
# Natural slate stone soaking spa tub filled with steaming blue-green mineral
# water and bamboo water spout
# ---------------------------------------------------------------------------
def gen_outdoor_onsen_tub() -> Path:
    cv = Canvas(48, 32)
    kr = R["kuro"]
    ib = R["ibushi"]
    kw = R["kawara"]
    tl = R["teal"]
    md = R["midori"]
    gl = R["glass"]
    ms = R["moss"]
    fl = R["foliage"]
    cd = R["cedar"]
    wh = R["white"]
    ink = R["ink"]

    # Ground shadow around irregular boulder base
    cv.ellipse_fill(24.0, 29.0, 22.0, 2.5, ink[1])

    # Sculpted natural slate outer boulder basin mass (x=1..46, y=5..29)
    cx, cy = 24.0, 12.2
    # Fill rough lower rock base footprint from rim equator downward (y=12..29)
    for y in range(12, 30):
        t = max(0.0, (y - 13) / 16.0)
        rx = 22.0 - 2.2 * (t ** 1.3)
        # Slight organic rock undulation
        wob_l = int(round(0.9 * math.sin(y * 0.9)))
        wob_r = int(round(0.9 * math.cos(y * 0.8)))
        x0 = max(1, int(round(cx - rx)) + wob_l)
        x1 = min(46, int(round(cx + rx)) + wob_r)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 29:
                cv.set(x, y, kr[0])
            else:
                cv.set(x, y, ib[2] if y >= 19 else ib[4])

    # Carve chiseled 3D individual front slate boulders along front wall (y=18..29)
    boulder_seams = [8, 16, 25, 34, 41]
    for y in range(18, 29):
        for x in range(2, 46):
            if cv.get(x, y) == CLEAR or cv.get(x, y) == kr[0]:
                continue
            # Find nearest seam to give each boulder chiseled left-top highlight & right-bottom fissure
            seg = 0
            for idx, sx in enumerate(boulder_seams):
                if x >= sx:
                    seg = idx + 1
            shift = (y - 18) // 3 if seg % 2 == 0 else -((y - 18) // 3)
            on_seam = any(abs((x + shift) - sx) == 0 for sx in boulder_seams)
            if on_seam or (y == 24 and (10 <= x <= 24 or 35 <= x <= 43)):
                cv.set(x, y, kr[1])
            else:
                local_top = y <= 20 or (y == 25 and 10 <= x <= 24)
                if local_top and x < 38:
                    cv.set(x, y, ib[4])
                elif y >= 27 or x >= 40:
                    cv.set(x, y, kr[2])
                else:
                    cv.set(x, y, ib[3] if (x + seg) % 3 else kw[3])

    # Wide 3/4 irregular stone rim top facets (y=5..19 -> 15px deep 3/4 boulder rim!)
    cv.ellipse_fill(cx, 12.0, 21.2, 6.8, kr[0])
    cv.ellipse_fill(cx, 12.0, 20.2, 6.0, ib[4])
    # Individual flat top-lit slate rim stones around perimeter
    rim_stones = [
        (11, 7, 3.5, 1.6, ib[5]),
        (18, 6, 3.8, 1.5, ib[6]),
        (26, 6, 4.0, 1.5, ib[5]),
        (34, 7, 3.6, 1.6, kw[5]),
        (40, 10, 3.0, 2.0, ib[4]),
        (6, 11, 3.0, 2.2, ib[5]),
        (9, 16, 3.6, 1.6, ib[5]),
        (17, 17, 4.2, 1.5, ib[6]),
        (26, 17, 4.4, 1.5, ib[5]),
        (35, 17, 3.8, 1.5, kw[5]),
        (41, 14, 2.8, 1.8, ib[4]),
    ]
    for rx0, ry0, rrx, rry, rcol in rim_stones:
        cv.ellipse_fill(rx0, ry0, rrx, rry, rcol)
    # Dark mortar crevices across stone rim + lush moss tufts on damp rocks
    for mx, my in [(14, 6), (22, 6), (30, 6), (37, 8), (13, 17), (22, 18), (31, 18), (39, 16)]:
        cv.vline(mx, my, my + 1, kr[1])
    # Moss clusters nestling on back-left & front-right damp stones
    for mx, my in [(14, 7), (15, 7), (15, 8), (37, 16), (38, 16), (38, 17)]:
        cv.set(mx, my, ms[4] if (mx + my) % 2 == 0 else ms[3])

    # Recessed dark wet inner rock wall (y=8..10) + glowing mineral hot spring water (y=10..16)
    cv.ellipse_fill(cx, 12.2, 16.6, 4.5, kr[1])
    cv.ellipse_fill(cx, 12.4, 16.0, 4.1, kr[2])  # wet north rock inner face
    # Steaming milky blue-green mineral water
    cv.ellipse_fill(cx, 13.0, 15.6, 3.5, tl[3])
    cv.ellipse_fill(cx, 13.1, 14.0, 2.9, tl[4])
    cv.ellipse_fill(cx - 1.0, 13.1, 11.2, 2.2, md[5])
    cv.ellipse_fill(cx - 2.0, 13.0, 8.5, 1.6, gl[5])
    cv.hline(17, 26, 12, tl[5])
    cv.hline(20, 28, 14, gl[6])

    # Floating cedar wooden sake tray & little white porcelain cup on right water (x=31..35, y=12..14)
    cv.rect(31, 12, 35, 14, cd[3])
    cv.hline(31, 35, 12, cd[5])
    cv.rect(32, 11, 33, 12, wh[6])

    # Natural green BAMBOO WATER SPOUT (kakehi) at back-left (x=3..13, y=1..12)
    # Vertical bamboo post
    cv.rect(4, 1, 6, 10, fl[1])
    cv.vline(5, 1, 9, ms[4])
    cv.vline(4, 1, 9, ms[5])
    cv.hline(4, 6, 4, fl[2])  # bamboo node ring
    cv.hline(4, 6, 8, fl[2])
    # Angled bamboo pouring pipe extending right-down over water (x=3..12, y=3..8)
    cv.line(3, 3, 12, 7, ms[5])
    cv.line(3, 4, 12, 8, ms[3])
    cv.line(3, 5, 11, 8, fl[2])
    cv.set(8, 5, fl[1])       # node joint on spout
    cv.set(8, 6, fl[1])
    # Dark tied twine binding at bamboo cross-joint (x=5..6, y=4..5)
    cv.rect(5, 4, 6, 5, kr[1])
    # Sparkling hot spring water stream pouring from bamboo mouth (x=12..13, y=8..12) + splash ripples
    cv.vline(12, 8, 12, wh[6])
    cv.vline(13, 8, 12, gl[6])
    cv.hline(10, 15, 13, wh[6])
    cv.hline(11, 14, 12, tl[5])

    # Rising white pixel steam wisps over hot mineral bath
    draw_steam_wisps(cv, [20, 28], 8)

    return cv.save("mo2k-c04-outdoor-onsen-tub")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor visual QA sheet with dark checkerboard cells."""
    scale = 4
    cols = 5
    rows = (len(paths) + cols - 1) // cols
    cell_w, cell_h = 236, 236
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Checkerboard stage box
        bx0, by0, bx1, by1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(by0, by1, 12):
            for cx in range(bx0, bx1, 12):
                even = ((cx - bx0) // 12 + (cy - by0) // 12) % 2 == 0
                fill = (42, 48, 62, 255) if even else (35, 40, 52, 255)
                draw.rectangle([cx, cy, min(bx1, cx + 11), min(by1, cy + 11)], fill=fill)
        draw.rectangle([bx0, by0, bx1, by1], outline=(78, 88, 110, 255))

        im = Image.open(p).convert("RGBA")
        w, h = im.size
        short_id = p.stem.replace("mo2k-c04-", "")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {short_id} ({w}x{h})", fill=(232, 238, 248, 255))
        up = im.resize((w * scale, h * scale), Image.NEAREST)
        px = bx0 + ((bx1 - bx0) - up.width) // 2
        py = by0 + ((by1 - by0) - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    written = [
        gen_bathtub_freestand(),
        gen_bathtub_builtin(),
        gen_bathtub_clawfoot(),
        gen_bathtub_jacuzzi(),
        gen_bathtub_hinoki(),
        gen_shower_glass_booth(),
        gen_shower_black_grid(),
        gen_shower_column_pan(),
        gen_bath_tray_caddy(),
        gen_outdoor_onsen_tub(),
    ]
    sheet = build_preview_4x(written)
    print(f"Generated {len(written)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x preview sheet: {sheet}")


if __name__ == "__main__":
    main()
