#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Batch c01_b06 (거실 조명·가전·공조 10종).

All colors are strictly locked to harness/object-gen-v2/palettes/fable-city.json
with binary alpha (0 or 255) and 0 pure-black (#000000) pixels.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.im.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c01-lamp-arc-floor (2x3 -> 32x48, Class C)
#    Iconic mid-century curved brass arc floor lamp with heavy marble base
#    and glowing warm dome shade.
# ---------------------------------------------------------------------------
def draw_lamp_arc_floor() -> Path:
    c = Canvas(2, 3)
    wht = R["white"]
    cw = R["coolwhite"]
    stn = R["stone"]
    asp = R["asphalt"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    wd = R["wood"]

    # Grounded shadow under heavy marble cylinder base
    c.fill_ellipse(8.8, 44.5, 6.2, 2.0, asp[1])
    c.fill_ellipse(8.5, 44.2, 5.4, 1.5, asp[0])

    # Heavy cylindrical white marble base (x=3..13, y=37..44) in strict 3/4 view
    # Vertical cylinder front wall (y=39..44)
    for y in range(39, 45):
        for x in range(3, 14):
            if y == 44 and x in (3, 4, 12, 13):
                continue
            if x in (3, 13):
                c.set(x, y, cw[0])
            elif x <= 5:
                c.set(x, y, wht[6])
            elif x <= 8:
                c.set(x, y, wht[5])
            elif x <= 10:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, cw[2])
    c.hline(5, 11, 44, cw[0])
    c.set(4, 43, cw[0])
    c.set(12, 43, cw[0])

    # Elliptical 3/4 top cap of marble cylinder (5px tall: y=37..41, x=3..13)
    top_spans = [
        (37, 5, 11),
        (38, 4, 12),
        (39, 3, 13),
        (40, 4, 12),
        (41, 5, 11),
    ]
    for y, lx, rx in top_spans:
        for x in range(lx, rx + 1):
            if y == 37 or (y == 38 and x in (4, 12)) or (y == 39 and x in (3, 13)):
                c.set(x, y, cw[0])
            elif y == 41 or (y == 40 and x in (4, 12)):
                # Front bevel rim of marble top
                c.set(x, y, wht[6] if x <= 9 else cw[3])
            else:
                c.set(x, y, wht[6] if x <= 9 else cw[5])

    # Subtle grey marble veining across top & cylinder wall
    for vx, vy in [(5, 39), (6, 40), (7, 42), (10, 38), (11, 40), (9, 41), (10, 42)]:
        c.set(vx, vy, stn[4])
    c.set(6, 41, cw[3])
    c.set(9, 42, cw[3])

    # Brass collar mount at center of marble top
    c.rect(7, 38, 8, 39, yel[2])
    c.set(7, 38, yel[4])

    # Vertical lower brass stem (x=7..8, y=19..38)
    for y in range(19, 38):
        c.set(6, y, yel[0])
        c.set(7, y, yel[4] if y % 7 != 0 else yel[5])
        c.set(8, y, yel[2])
        c.set(9, y, yel[0])
    # Telescoping brass joint collar around y=27
    c.hline(6, 9, 27, yel[0])
    c.set(7, 27, yel[5])
    c.set(8, 27, yel[3])

    # Graceful slim sweeping brass arc from (7, 18) up to apex (15..18, 4) and down to (23, 11)
    # Single-pixel crisp core path + 1px metallic shading & dark brass outline
    arc_core: list[tuple[int, int]] = [
        (7, 18), (7, 17), (7, 16), (7, 15),
        (8, 14), (8, 13), (8, 12),
        (9, 11), (9, 10),
        (10, 9), (10, 8),
        (11, 7), (12, 6), (13, 5), (14, 5),
        (15, 4), (16, 4), (17, 4), (18, 4),
        (19, 5), (20, 5), (21, 6), (22, 7),
        (22, 8), (23, 9), (23, 10), (23, 11),
    ]
    # Inner/under metallic companion pixels so thickness stays a uniform slim ~1.5-2px everywhere
    arc_shade: list[tuple[int, int]] = [
        (8, 18), (8, 17), (8, 16), (8, 15),
        (9, 13), (9, 12), (10, 10), (11, 8),
        (12, 7), (13, 6), (15, 5), (16, 5), (17, 5), (18, 5),
        (20, 6), (21, 7), (23, 11),
    ]
    all_arc = set(arc_core) | set(arc_shade)
    for ax, ay in all_arc:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (ax + ox, ay + oy) not in all_arc:
                c.set_if_empty(ax + ox, ay + oy, yel[0])
    for ax, ay in arc_shade:
        c.set(ax, ay, yel[2])
    for ax, ay in arc_core:
        c.set(ax, ay, yel[5] if (ay <= 5 or ax <= 11) else yel[4])

    # Brass suspension cap above dome shade (x=22..24, y=11..12)
    c.rect(22, 11, 24, 12, yel[1])
    c.set(22, 11, yel[4])
    c.set(23, 11, yel[5])
    c.set(21, 12, yel[0])
    c.set(25, 12, yel[0])

    # Iconic mid-century hemispherical brass dome shade (x=15..30, y=13..23)
    dome_rows = [
        (13, 20, 25),
        (14, 18, 27),
        (15, 17, 28),
        (16, 16, 29),
        (17, 15, 30),
        (18, 15, 30),
        (19, 15, 30),
        (20, 15, 30),
    ]
    for y, lx, rx in dome_rows:
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 13:
                c.set(x, y, wd[1] if x == rx else yel[0])
            else:
                t = (x - lx) / max(1, (rx - lx))
                if t < 0.20:
                    c.set(x, y, yel[4])
                elif t < 0.45:
                    c.set(x, y, yel[5] if y <= 16 else yel[4])
                elif t < 0.72:
                    c.set(x, y, yel[3])
                elif t < 0.88:
                    c.set(x, y, yel[2])
                else:
                    c.set(x, y, yel[1])
    # Crisp specular highlight on upper-left curve of brass dome
    c.set(19, 14, crm[6])
    c.set(20, 14, crm[6])
    c.set(18, 15, crm[6])
    c.set(19, 15, yel[5])

    # Elliptical glowing underside opening of the dome shade (y=19..23, x=15..30)
    for y in range(19, 24):
        for x in range(15, 31):
            nx = (x - 22.5) / 7.6
            ny = (y - 21.0) / 2.2
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.74:
                    c.set(x, y, yel[0] if y >= 22 else yel[1])
                elif d > 0.44:
                    c.set(x, y, org[4] if x > 23 else org[5])
                else:
                    c.set(x, y, yel[5])
    # Warm glowing bulb core peeking inside dome center
    c.rect(21, 20, 24, 21, crm[6])
    c.set(22, 22, crm[6])
    c.set(23, 22, yel[5])

    return c.save("mo2k-c01-lamp-arc-floor")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-lamp-tripod-wood (1x3 -> 16x48, Class C)
#    Warm oak tripod floor lamp with cylindrical cream linen shade casting
#    a soft top glow.
# ---------------------------------------------------------------------------
def draw_lamp_tripod_wood() -> Path:
    c = Canvas(1, 3)
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    ced = R["cedar"]
    wd = R["wood"]
    asp = R["asphalt"]

    # Grounded 3-point tripod contact shadows (back leg higher at y=42, front two at y=45..46)
    c.hline(6, 9, 42, asp[1])
    c.rect(1, 45, 4, 46, asp[1])
    c.set(2, 45, asp[0])
    c.rect(11, 45, 14, 46, asp[1])
    c.set(13, 45, asp[0])

    # Central wooden spider hub under drum shade (x=6..9, y=19..21)
    c.rect(6, 19, 9, 21, wd[1])
    c.set(7, 20, ced[4])
    c.set(8, 20, wd[3])

    # Back receding oak leg (center, darker & ending at y=42 for true 3/4 depth)
    for y in range(21, 42):
        c.set(7, y, wd[3])
        c.set(8, y, wd[1])
    c.hline(7, 8, 41, wd[0])

    # Small triangular wooden leg-lock collar at y=28 uniting the 3 legs cleanly
    c.hline(5, 10, 28, wd[2])
    c.set(6, 28, ced[4])

    # Front-left sunlit warm oak leg: from (6.3, 20) down-left to (2.0, 45)
    for y in range(20, 46):
        t = (y - 20) / 25.0
        xf = 6.3 * (1.0 - t) + 2.0 * t
        xi = int(round(xf))
        c.set(xi - 1, y, wd[1])
        c.set(xi, y, ced[5] if y < 38 else ced[4])
        c.set(xi + 1, y, wd[2])
    c.hline(1, 3, 45, wd[0])

    # Front-right warm oak leg: from (8.7, 20) down-right to (13.0, 45)
    for y in range(20, 46):
        t = (y - 20) / 25.0
        xf = 8.7 * (1.0 - t) + 13.0 * t
        xi = int(round(xf))
        c.set(xi - 1, y, wd[2])
        c.set(xi, y, ced[4] if y < 38 else ced[3])
        c.set(xi + 1, y, wd[1])
    c.hline(12, 14, 45, wd[0])

    # Cylindrical cream linen drum shade (x=2..13, y=3..19)
    for y in range(7, 19):
        for x in range(2, 14):
            if x in (2, 13):
                c.set(x, y, crm[0])
            else:
                dist_glow = math.hypot((x - 6.5) / 3.5, (y - 12.5) / 4.2)
                if dist_glow < 0.72:
                    c.set(x, y, crm[6])
                elif dist_glow < 1.12:
                    c.set(x, y, yel[5] if (x + y) % 3 == 0 else crm[5])
                elif x <= 9:
                    c.set(x, y, crm[5] if (x + y) % 4 != 0 else crm[4])
                elif x <= 11:
                    c.set(x, y, crm[3])
                else:
                    c.set(x, y, crm[2])

    # Curved elliptical bottom hem of cylindrical shade (y=18..19)
    c.hline(4, 11, 19, crm[0])
    c.set(3, 18, crm[0])
    c.set(12, 18, crm[0])
    c.hline(4, 9, 18, crm[4])
    c.hline(10, 11, 18, crm[2])

    # True 3/4 elliptical top opening (5px tall: y=3..7) casting a soft warm top glow
    top_rows = [
        (3, 4, 11),
        (4, 3, 12),
        (5, 2, 13),
        (6, 3, 12),
        (7, 4, 11),
    ]
    for y, lx, rx in top_rows:
        for x in range(lx, rx + 1):
            if y == 3 or (y == 4 and x in (3, 12)) or (y == 5 and x in (2, 13)):
                c.set(x, y, crm[0])
            elif y == 7 or (y == 6 and x in (3, 12)):
                # Crisp front fabric rim separating top opening from vertical drum wall
                c.set(x, y, crm[2] if x >= 9 else crm[3])
            else:
                # Warm illuminated inner diffuser & bulb glow
                if 6 <= x <= 9 and y == 5:
                    c.set(x, y, crm[6])
                elif 5 <= x <= 10:
                    c.set(x, y, yel[5])
                else:
                    c.set(x, y, org[5])

    return c.save("mo2k-c01-lamp-tripod-wood")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-lamp-mushroom (1x1 -> 16x16, Class C)
#    Glossy amber-orange mid-century glass mushroom lamp on a compact base.
# ---------------------------------------------------------------------------
def draw_lamp_mushroom() -> Path:
    c = Canvas(1, 1)
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Grounded base shadow (y=13..15)
    c.fill_ellipse(8.2, 14.0, 4.6, 1.3, asp[1])
    c.hline(5, 11, 14, asp[0])

    # Flared mid-century translucent amber glass stem & base (x=4..11, y=9..14)
    stem_rows = [
        (9, 5, 10),
        (10, 5, 10),
        (11, 5, 10),
        (12, 4, 11),
        (13, 4, 11),
    ]
    for y, lx, rx in stem_rows:
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                c.set(x, y, org[0])
            elif x == lx + 1:
                c.set(x, y, org[5] if y <= 11 else org[4])
            elif x <= 7:
                c.set(x, y, yel[5] if y == 9 else org[4])
            elif x == 8:
                c.set(x, y, org[3])
            else:
                c.set(x, y, org[2] if y < 12 else red[1])
    c.hline(5, 10, 14, org[0])
    c.set(4, 13, org[0])
    c.set(11, 13, org[0])

    # Glossy amber-orange mushroom dome cap (x=1..14, y=1..8)
    cap_rows = [
        (1, 5, 10),
        (2, 3, 12),
        (3, 2, 13),
        (4, 2, 13),
        (5, 1, 14),
        (6, 1, 14),
        (7, 2, 13),
        (8, 3, 12),
    ]
    for y, lx, rx in cap_rows:
        for x in range(lx, rx + 1):
            is_edge = (
                y == 1
                or (y == 2 and x in (3, 12))
                or (y in (3, 4) and x in (2, 13))
                or (y in (5, 6) and x in (1, 14))
                or (y == 7 and x in (2, 13))
                or y == 8
            )
            if is_edge:
                c.set(x, y, org[0] if x <= 9 else red[0])
            else:
                d = math.hypot((x - 6.5) / 5.0, (y - 4.8) / 3.2)
                if d < 0.48:
                    c.set(x, y, yel[4])
                elif d < 0.78:
                    c.set(x, y, org[4] if x <= 9 else org[3])
                else:
                    c.set(x, y, org[3] if x <= 8 else red[2])

    # Crisp curved glossy glass specular window highlight (top-left)
    for hx, hy in [(4, 3), (5, 2), (6, 2), (4, 4), (5, 3)]:
        c.set(hx, hy, crm[6])
    c.set(3, 5, org[5])
    c.set(6, 3, yel[5])
    c.hline(4, 10, 7, org[5])
    c.hline(5, 8, 7, yel[5])
    c.hline(4, 11, 8, org[1])

    return c.save("mo2k-c01-lamp-mushroom")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-ac-stand-tower (1x3 -> 16x48, Class A)
#    Sleek matte-white cylindrical-front Korean tower air conditioner with
#    dual circular air vents and cyan temp LED.
# ---------------------------------------------------------------------------
def draw_ac_stand_tower() -> Path:
    c = Canvas(1, 3)
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Grounded shadow (y=45..46)
    c.rect(3, 45, 14, 46, asp[1])
    c.hline(4, 12, 45, asp[0])

    # Plinth base (x=2..13, y=43..45)
    c.rect(2, 43, 13, 44, stl[2])
    c.hline(3, 10, 43, stl[4])
    c.hline(3, 12, 45, stl[1])
    c.set(2, 44, stl[1])
    c.set(13, 44, stl[1])

    # Main vertical tower body (x=2..13, y=7..43) — strict vertical sides, cylindrical-front shading
    for y in range(7, 43):
        for x in range(2, 14):
            if x in (2, 13):
                c.set(x, y, cw[0])
            elif x <= 4:
                c.set(x, y, wht[6])
            elif x <= 8:
                c.set(x, y, wht[5])
            elif x <= 10:
                c.set(x, y, cw[4])
            elif x == 11:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, cw[2])

    # Class A 3/4 Top Cap (5px deep: y=2..6) with distinct top plane + crisp front edge + eave shadow
    c.hline(3, 12, 2, cw[0])
    for y in range(3, 7):
        c.set(2, y, cw[0])
        c.set(13, y, cw[0])
    c.rect(3, 3, 12, 5, cw[5])
    c.hline(4, 11, 4, cw[3])  # Recessed top intake seam
    c.hline(3, 10, 6, wht[6])  # Crisp 1px bright front crown edge
    c.hline(11, 12, 6, cw[4])
    c.hline(3, 12, 7, cw[2])   # 1px under-crown bevel shadow
    c.set(3, 7, cw[3])

    # Dual circular whirlwind air vents (upper: cy=13, lower: cy=22, cx=7.5)
    for cy in (13, 22):
        for y in range(cy - 4, cy + 5):
            for x in range(4, 12):
                d = math.hypot(x - 7.5, y - cy)
                if d <= 3.7:
                    if d > 2.85:
                        c.set(x, y, cw[2] if (x + y) > (7.5 + cy) else cw[4])
                    elif d > 1.85:
                        c.set(x, y, stl[1] if x >= 7 else gls[3])
                    elif d > 1.0:
                        c.set(x, y, gls[6] if x <= 7 else cw[4])
                    else:
                        c.set(x, y, stl[2])

    # Sleek black-glass LED display panel (x=5..10, y=28..31) with glowing cyan temp readout
    c.rect(5, 28, 10, 31, gls[0])
    c.hline(5, 10, 28, stl[1])
    c.vline(6, 29, 30, gls[6])
    c.rect(8, 29, 9, 30, gls[5])
    c.set(8, 29, gls[6])
    c.set(10, 29, gls[6])

    # Lower subtle micro-fluted champagne/coolwhite panel (y=33..42)
    c.hline(3, 12, 33, cw[3])
    for y in range(34, 43):
        for fx in (5, 7, 9, 11):
            c.set(fx, y, cw[4] if fx <= 7 else cw[2])
        if y % 2 == 1:
            for dx in (4, 6, 8, 10):
                c.set(dx, y, cw[3] if dx <= 8 else cw[2])

    return c.save("mo2k-c01-ac-stand-tower")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-air-purifier (1x2 -> 16x32, Class A)
#    Modern white perforated cylindrical air purifier with top circular grille
#    and glowing green air-quality ring.
# ---------------------------------------------------------------------------
def draw_air_purifier() -> Path:
    c = Canvas(1, 2)
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]
    grn = R["green"]
    asp = R["asphalt"]

    # Grounded floor shadow (y=29..30)
    c.fill_ellipse(8.2, 29.4, 5.5, 1.4, asp[1])
    c.hline(4, 12, 29, asp[0])

    # Cylindrical vertical body (x=2..13, y=5..28) — clean outer outline strictly at x=2, 13
    for y in range(5, 29):
        for x in range(2, 14):
            if y == 28 and x in (2, 3, 12, 13):
                continue
            if x in (2, 13):
                c.set(x, y, cw[0])
            elif x <= 4:
                c.set(x, y, wht[6])
            elif x <= 7:
                c.set(x, y, wht[5])
            elif x <= 9:
                c.set(x, y, cw[4])
            elif x <= 11:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, cw[2])

    # Elliptical bottom rim of cylinder (y=28..29)
    c.set(3, 28, cw[0])
    c.set(12, 28, cw[0])
    c.hline(4, 11, 29, cw[0])
    c.hline(4, 8, 28, wht[5])
    c.hline(9, 11, 28, cw[3])

    # Refined 360-degree perforated intake matrix on lower cylinder (y=15..26)
    c.hline(3, 12, 14, cw[3])
    c.set(3, 14, cw[4])
    for y in range(15, 27):
        offset = y % 2
        for x in range(3 + offset, 13, 2):
            if x <= 5:
                c.set(x, y, cw[4])
            elif x <= 8:
                c.set(x, y, cw[3])
            elif x <= 10:
                c.set(x, y, cw[2])
            else:
                c.set(x, y, cw[1])

    # Front PM2.5 digital sensor badge on smooth upper band (x=6..9, y=10..12)
    c.rect(6, 10, 9, 12, stl[1])
    c.set(7, 11, grn[5])
    c.set(8, 11, grn[4])

    # True 3/4 Elliptical Top Cap (6px tall: y=2..7, x=2..13)
    top_rows = [
        (2, 4, 11),
        (3, 3, 12),
        (4, 2, 13),
        (5, 2, 13),
        (6, 3, 12),
        (7, 4, 11),
    ]
    for y, lx, rx in top_rows:
        for x in range(lx, rx + 1):
            if y == 2 or (y == 3 and x in (3, 12)) or (y in (4, 5) and x in (2, 13)):
                c.set(x, y, cw[0])
            elif y == 7 or (y == 6 and x in (3, 12)):
                # White outer cylinder bezel rim around top ellipse
                c.set(x, y, wht[6] if x <= 9 else cw[4])
            else:
                c.set(x, y, cw[5])

    # Continuous elliptical glowing green air-quality ring + dark circular top grille (y=3..6, x=4..11)
    c.hline(5, 10, 3, grn[4])
    c.hline(5, 10, 6, grn[5])
    c.set(4, 4, grn[5])
    c.set(4, 5, grn[5])
    c.set(11, 4, grn[3])
    c.set(11, 5, grn[4])
    # Dark radial circular outlet louver grille inside green ring (x=5..10, y=4..5)
    for x in range(5, 11):
        c.set(x, 4, stl[1] if x % 2 == 1 else stl[2])
        c.set(x, 5, stl[2] if x % 2 == 1 else stl[1])
    # Center touch button hub
    c.set(7, 4, wht[6])
    c.set(8, 5, cw[4])
    # Subtle under-rim cylinder shadow at y=8
    c.hline(4, 11, 8, cw[3])
    c.set(4, 8, cw[4])

    return c.save("mo2k-c01-air-purifier")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-robot-vac-dock (1x2 -> 16x32, Class A)
#    Compact white auto-empty docking tower with sleek circular matte-black
#    robot vacuum docked at base.
# ---------------------------------------------------------------------------
def draw_robot_vac_dock() -> Path:
    c = Canvas(1, 2)
    wht = R["white"]
    cw = R["coolwhite"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    org = R["orange"]
    asp = R["asphalt"]

    # Grounded shadow beneath dock ramp & circular robot vacuum
    c.fill_ellipse(8.0, 29.3, 6.4, 1.5, asp[1])
    c.hline(3, 12, 29, asp[0])

    # Rear compact white Clean Station auto-empty tower (x=3..12, y=2..21)
    for y in range(6, 22):
        for x in range(3, 13):
            if x in (3, 12):
                c.set(x, y, cw[0])
            elif x <= 5:
                c.set(x, y, wht[6])
            elif x <= 8:
                c.set(x, y, wht[5])
            elif x <= 10:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, cw[2])

    # Class A 3/4 Top Lid of Clean Station (5px deep: y=2..6)
    c.hline(4, 11, 2, cw[0])
    for y in range(3, 7):
        c.set(3, y, cw[0])
        c.set(12, y, cw[0])
    c.rect(4, 3, 11, 5, cw[5])
    c.hline(5, 10, 4, cw[3])  # Dustbin lid seam
    c.hline(4, 10, 6, wht[6])
    c.set(11, 6, cw[4])
    c.hline(4, 11, 7, cw[3])
    c.hline(6, 9, 7, stl[3])  # Silver lid latch

    # Clean Station vertical status LED & canister seam
    c.vline(7, 9, 11, gls[5])
    c.set(7, 9, gls[6])
    c.hline(4, 11, 15, cw[3])
    # Suction/charging bay tucked low at y=17..20 right behind robot rear edge
    c.rect(5, 17, 10, 20, kur[1])

    # White dock base ramp peeking at bottom sides (x=2..13, y=26..28)
    c.rect(2, 26, 13, 28, cw[3])
    c.set(2, 27, cw[0])
    c.set(13, 27, cw[0])
    c.set(2, 28, cw[0])
    c.set(13, 28, cw[0])

    # Sleek circular matte-black robot vacuum disc docked in front (x=1..14, y=18..28)
    # Explicit row-by-row elliptical disc + 2px front bumper thickness for razor-clean silhouette!
    disc_top_rows = [
        (18, 5, 10),
        (19, 3, 12),
        (20, 2, 13),
        (21, 1, 14),
        (22, 1, 14),
        (23, 1, 14),
        (24, 2, 13),
        (25, 3, 12),
        (26, 5, 10),
    ]
    # 1) 2px vertical front bumper wall shifted +2px in Y (y=20..28)
    for y, lx, rx in disc_top_rows:
        by = y + 2
        if by >= 23:
            for x in range(lx, rx + 1):
                if x in (lx, rx) or by == 28 or (by == 27 and x in (3, 4, 11, 12)):
                    c.set(x, by, kur[0])
                else:
                    c.set(x, by, kur[2] if x <= 7 else kur[1])

    # 2) Elliptical 3/4 top deck of circular matte-black robot disc (y=18..26)
    for y, lx, rx in disc_top_rows:
        for x in range(lx, rx + 1):
            is_outer = (
                y == 18
                or (y == 19 and x in (3, 4, 11, 12))
                or (y == 20 and x in (2, 13))
                or (y in (21, 22, 23) and x in (1, 14))
                or (y == 24 and x in (2, 13))
            )
            is_front_bevel = (
                y == 26
                or (y == 25 and x in (3, 4, 11, 12))
                or (y == 24 and x in (3, 12))
            )
            if is_outer:
                c.set(x, y, kur[0])
            elif is_front_bevel:
                c.set(x, y, kur[5] if x <= 8 else kur[3])
            elif x <= 5 and y <= 22:
                c.set(x, y, kur[4])
            elif x <= 9:
                c.set(x, y, kur[3])
            else:
                c.set(x, y, kur[2])

    # Raised circular LiDAR turret dome in center of robot disc (x=6..9, y=20..22)
    c.rect(6, 20, 9, 22, kur[1])
    c.hline(6, 9, 20, org[4])
    c.set(6, 20, org[5])
    c.set(7, 21, kur[4])
    # Glowing clean/power button LED on front half of robot
    c.set(7, 24, wht[6])
    c.set(8, 24, gls[5])

    return c.save("mo2k-c01-robot-vac-dock")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-humidifier-tower (1x2 -> 16x32, Class A)
#    Slim white ultrasonic mist humidifier with subtle cool blue water-level
#    window and fine mist top.
# ---------------------------------------------------------------------------
def draw_humidifier_tower() -> Path:
    c = Canvas(1, 2)
    wht = R["white"]
    cw = R["coolwhite"]
    gls = R["glass"]
    stl = R["steel"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Grounded shadow (y=29..30)
    c.fill_ellipse(8.0, 29.3, 4.8, 1.4, asp[1])
    c.hline(4, 11, 29, asp[0])

    # Slim vertical cylindrical humidifier body (x=3..12, y=8..28)
    for y in range(8, 29):
        for x in range(3, 13):
            if y == 28 and x in (3, 12):
                continue
            if x in (3, 12):
                c.set(x, y, cw[0])
            elif x == 4:
                c.set(x, y, wht[6])
            elif x <= 7:
                c.set(x, y, wht[5])
            elif x <= 9:
                c.set(x, y, cw[4])
            elif x == 10:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, cw[2])

    c.hline(5, 10, 29, cw[0])
    c.set(4, 28, cw[0])
    c.set(11, 28, cw[0])
    c.hline(4, 11, 24, cw[3])
    c.set(4, 24, cw[4])

    # Cool blue vertical water-level window (x=7..8, y=13..22)
    c.rect(7, 13, 8, 15, gls[2])
    c.rect(7, 16, 8, 22, gls[4])
    c.hline(7, 8, 16, gls[6])
    c.set(7, 18, gls[5])
    c.set(7, 20, gls[6])
    c.set(7, 21, gls[5])

    # Touch power button & glowing mist-mode LED on base (y=26)
    c.set(7, 26, tel[5])
    c.set(8, 26, stl[3])

    # True 3/4 Elliptical Top Cap (5px tall: y=6..10, x=3..12) with complete closed outline!
    top_rows = [
        (6, 5, 10),
        (7, 4, 11),
        (8, 3, 12),
        (9, 4, 11),
        (10, 5, 10),
    ]
    for y, lx, rx in top_rows:
        for x in range(lx, rx + 1):
            if y == 6 or (y == 7 and x in (4, 11)) or (y == 8 and x in (3, 12)):
                c.set(x, y, cw[0])
            elif y == 10 or (y == 9 and x in (4, 11)):
                c.set(x, y, wht[6] if x <= 8 else cw[4])
            else:
                c.set(x, y, cw[5] if x >= 8 else wht[6])

    # Dark-teal mist outlet nozzle slit centered inside the top ellipse (x=7..8, y=8)
    c.set(7, 8, gls[2])
    c.set(8, 8, gls[3])
    c.hline(5, 10, 11, cw[3])

    # Delicate rising ultrasonic mist wisps above the closed top cap (y=1..5)
    mist_pixels = [
        (7, 5, gls[6]),
        (8, 4, wht[6]),
        (9, 4, gls[6]),
        (7, 3, cw[5]),
        (8, 3, gls[6]),
        (9, 2, wht[6]),
        (7, 2, gls[5]),
        (8, 1, cw[5]),
    ]
    for mx, my, mc in mist_pixels:
        c.set(mx, my, mc)

    return c.save("mo2k-c01-humidifier-tower")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-fan-standing (1x2 -> 16x32, Class C)
#    Minimalist matte-white standing circulator fan with slim pole,
#    round caged blades, and weighted round base.
# ---------------------------------------------------------------------------
def draw_fan_standing() -> Path:
    c = Canvas(1, 2)
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]
    grn = R["green"]
    asp = R["asphalt"]

    # Grounded shadow under weighted round base (y=29..30)
    c.fill_ellipse(8.2, 29.3, 5.2, 1.4, asp[1])
    c.hline(4, 11, 29, asp[0])

    # Weighted round 3/4 disc base (5px tall: y=25..29, x=3..12) with complete closed outline
    base_rows = [
        (25, 5, 10),
        (26, 4, 11),
        (27, 3, 12),
        (28, 3, 12),
        (29, 5, 10),
    ]
    for y, lx, rx in base_rows:
        for x in range(lx, rx + 1):
            is_outline = (
                y in (25, 29)
                or (y == 26 and x in (4, 11))
                or (y in (27, 28) and x in (3, 12))
                or (y == 28 and x in (4, 11))
            )
            if is_outline:
                c.set(x, y, cw[0])
            elif y == 28:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, wht[6] if x <= 7 else wht[5])
    # Tiny touch controls & green power LED on base top
    c.set(5, 27, grn[4])
    c.set(9, 27, cw[3])
    c.set(10, 27, cw[3])

    # Slim minimalist matte-white vertical pole (x=7..8, y=14..26)
    for y in range(14, 27):
        c.set(6, y, cw[0])
        c.set(7, y, wht[6])
        c.set(8, y, cw[3])
        c.set(9, y, cw[0])
    # Brushed steel height-adjustment collar ring at y=20
    c.set(7, 20, stl[5])
    c.set(8, 20, stl[3])

    # Round caged circulator head (x=2..13, y=2..13) with 3/4 top/rear shroud depth
    # Smooth uniform dark-slate air cavity (NO noisy checkerboard!) + crisp sculpted fan blades
    head_rows = [
        (2, 5, 10),
        (3, 4, 11),
        (4, 3, 12),
        (5, 2, 13),
        (6, 2, 13),
        (7, 2, 13),
        (8, 2, 13),
        (9, 2, 13),
        (10, 2, 13),
        (11, 3, 12),
        (12, 4, 11),
        (13, 5, 10),
    ]
    for y, lx, rx in head_rows:
        for x in range(lx, rx + 1):
            is_outer = (
                y in (2, 13)
                or (y in (3, 12) and x in (4, 11))
                or (y in (4, 11) and x in (3, 12))
                or (5 <= y <= 10 and x in (2, 13))
            )
            is_rim = (
                (y == 3 and 5 <= x <= 10)
                or (y == 12 and 5 <= x <= 10)
                or (y in (4, 11) and x in (4, 11))
                or (5 <= y <= 10 and x in (3, 12))
            )
            if is_outer:
                c.set(x, y, cw[0])
            elif is_rim:
                # Matte-white 3/4 fan shroud hoop (bright top-left, cool shade bottom-right)
                c.set(x, y, wht[6] if (x + y) <= 15 else cw[3])
            else:
                # Smooth calm dark interior so light blades read super clearly!
                c.set(x, y, stl[2] if (x + y) <= 15 else stl[1])

    # 4 smooth curved minimalist fan blades + crisp center hub inside cage
    blades = [
        # Upper-left blade
        (5, 5, wht[5]), (6, 5, wht[6]), (5, 6, cw[4]), (6, 6, wht[5]),
        # Upper-right blade
        (9, 5, wht[5]), (10, 5, cw[4]), (9, 6, cw[5]), (10, 6, cw[3]),
        # Lower-right blade
        (9, 9, cw[5]), (10, 9, cw[4]), (9, 10, cw[4]), (10, 10, cw[3]),
        # Lower-left blade
        (5, 9, wht[5]), (6, 9, cw[5]), (5, 10, cw[4]), (6, 10, cw[3]),
    ]
    for bx, by, bc in blades:
        c.set(bx, by, bc)

    # Subtle wire guard highlights + crisp 2x2 center spinner cap
    for gx, gy in [(7, 4), (8, 11), (4, 7), (11, 8)]:
        c.set(gx, gy, cw[4])
    c.rect(7, 7, 8, 8, wht[5])
    c.set(7, 7, wht[6])
    c.set(8, 8, cw[3])

    return c.save("mo2k-c01-fan-standing")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-heater-oil (2x2 -> 32x32, Class B)
#    Classic cream finned oil-filled electric space heater on caster wheels
#    with amber power switch.
#    CRITICAL: Realistic thin individual ribbed radiator fins separated by
#    air/shadow gaps on caster wheels — NEVER a solid concrete cube!
# ---------------------------------------------------------------------------
def draw_heater_oil() -> Path:
    c = Canvas(2, 2)
    crm = R["cream"]
    stn = R["stone"]
    stl = R["steel"]
    kur = R["kuro"]
    org = R["orange"]
    yel = R["yellow"]
    wht = R["white"]
    asp = R["asphalt"]

    # Dark grounded shadows under caster wheel assemblies & radiator footprint
    c.hline(5, 27, 29, asp[1])
    c.rect(4, 29, 9, 30, asp[0])
    c.rect(22, 29, 27, 30, asp[0])

    # Caster wheel brackets & 4 swivel wheels (front pair lower y=27..30, rear pair higher y=26..28)
    for wx in (8, 26):
        c.rect(wx, 26, wx + 1, 28, kur[1])
        c.set(wx, 27, stl[3])
    c.hline(5, 9, 26, stl[3])
    c.hline(23, 27, 26, stl[3])
    for wx in (5, 23):
        c.rect(wx, 27, wx + 1, 30, kur[0])
        c.set(wx, 28, kur[3])
        c.set(wx + 1, 28, stl[4])

    # Upper & lower internal oil manifold pipes connecting the separated fins (x=8..27)
    for x in range(8, 28):
        c.set(x, 9, stn[2])
        c.set(x, 10, crm[1])
        c.set(x, 11, stn[1])
        c.set(x, 22, stn[2])
        c.set(x, 23, crm[1])
        c.set(x, 24, stn[1])

    # 7 distinct thin vertical stamped-metal radiator fins (2px wide + 1px open air/shadow channels)
    fin_xs = [9, 12, 15, 18, 21, 24, 27]
    for idx, fx in enumerate(fin_xs):
        c.hline(fx, fx + 1, 5, crm[0])
        c.hline(fx, fx + 1, 26, crm[0])

        # Rounded 3/4 top shoulder of each thin fin (3px deep: y=6..8)
        c.set(fx, 6, crm[6])
        c.set(fx + 1, 6, crm[5])
        c.set(fx, 7, crm[6])
        c.set(fx + 1, 7, crm[4])
        c.set(fx, 8, crm[5])
        c.set(fx + 1, 8, crm[3])

        for y in range(9, 26):
            if 12 <= y <= 21:
                c.set(fx, y, crm[5])
                c.set(fx + 1, y, crm[2] if y % 2 == 0 else crm[3])
            else:
                c.set(fx, y, crm[5])
                c.set(fx + 1, y, crm[3])

        if idx == len(fin_xs) - 1:
            for y in range(6, 26):
                c.set(fx + 1, y, crm[2] if y >= 9 else crm[4])
                c.set(fx + 2, y, crm[0])
        else:
            for y in range(12, 22):
                c.set(fx + 2, y, stn[0])

    # Left front control housing box (x=3..8, y=6..26)
    c.hline(4, 7, 6, crm[0])
    c.rect(4, 7, 7, 8, crm[6])
    c.hline(4, 7, 9, crm[5])
    for y in range(7, 26):
        c.set(3, y, crm[0])
        c.set(8, y, stn[1])
    for y in range(10, 26):
        c.set(4, y, crm[5])
        c.set(5, y, crm[4])
        c.set(6, y, crm[4])
        c.set(7, y, crm[3])
    c.hline(4, 7, 26, crm[0])

    # Recessed finger carry-handle pocket, glowing amber power switch, rotary dials & cord wrap
    c.rect(5, 10, 6, 11, stn[1])
    c.set(5, 13, yel[5])
    c.set(6, 13, org[5])
    c.set(5, 14, org[4])
    c.set(6, 14, org[3])
    c.set(5, 17, stl[2])
    c.set(6, 17, wht[6])
    c.set(5, 20, stl[2])
    c.set(6, 20, wht[6])
    c.rect(5, 23, 6, 24, kur[2])
    c.set(5, 23, stl[4])

    return c.save("mo2k-c01-heater-oil")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-dehumidifier (1x2 -> 16x32, Class A)
#     Compact boxy white-and-silver portable dehumidifier with top louvre
#     vent, handle, and water tank window.
# ---------------------------------------------------------------------------
def draw_dehumidifier() -> Path:
    c = Canvas(1, 2)
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    grn = R["green"]
    asp = R["asphalt"]

    # Grounded shadow + hidden mini caster wheels (y=28..30)
    c.rect(3, 29, 14, 30, asp[1])
    c.hline(4, 12, 29, asp[0])
    c.rect(3, 28, 4, 29, stl[1])
    c.rect(11, 28, 12, 29, stl[1])

    # Boxy portable dehumidifier body (x=2..13, y=8..28)
    for y in range(8, 28):
        for x in range(2, 14):
            if x in (2, 13):
                c.set(x, y, cw[0])
            elif x <= 4:
                c.set(x, y, wht[6])
            elif x <= 8:
                c.set(x, y, wht[5])
            elif x <= 10:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, cw[3])
    c.hline(3, 12, 28, cw[0])

    # Class A 3/4 Top Deck (5px deep: y=3..7, x=2..13) with silver bezel, louvre vent & handle
    c.hline(3, 12, 2, cw[0])
    for y in range(3, 8):
        c.set(2, y, cw[0])
        c.set(13, y, cw[0])
    c.rect(3, 3, 12, 7, stl[5])
    c.hline(4, 11, 3, wht[6])
    c.set(4, 3, stl[3])
    c.set(11, 3, stl[3])
    c.rect(4, 4, 11, 5, stl[1])
    c.hline(5, 10, 4, wht[6])
    c.hline(4, 11, 6, stl[4])
    c.set(5, 6, grn[5])
    c.set(7, 6, gls[6])
    c.set(9, 6, stl[2])
    c.set(10, 6, stl[2])
    c.hline(3, 10, 7, wht[6])
    c.hline(11, 12, 7, cw[4])
    c.hline(3, 12, 8, stl[4])
    c.set(3, 8, cw[4])

    # Brushed-silver horizontal waist band separating upper compressor & lower water tank (y=17)
    c.hline(3, 12, 17, stl[4])
    c.hline(3, 7, 17, stl[5])
    for y in range(19, 22):
        c.set(3, y, stl[3])
        c.set(12, y, stl[2])

    # Clear vertical/rectangular water-tank level window on front bucket (x=6..9, y=19..26)
    c.box(5, 18, 10, 26, cw[3])
    c.rect(6, 19, 9, 21, gls[1])
    c.rect(6, 22, 9, 26, gls[4])
    c.hline(6, 9, 22, gls[6])
    c.set(7, 23, gls[5])
    c.set(8, 24, gls[5])
    c.set(6, 22, wht[6])

    return c.save("mo2k-c01-dehumidifier")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a clean 4x visual inspection sheet."""
    scale = 4
    cols = 5
    rows = (len(paths) + cols - 1) // cols
    cell_w = 196
    cell_h = 250
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h

        draw.rounded_rectangle(
            [ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5],
            radius=8,
            fill=(48, 51, 64, 255),
            outline=(76, 80, 98, 255),
            width=1,
        )

        sp = Image.open(p).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)

        stage_x = ox + (cell_w - up.width) // 2
        stage_y = oy + 20 + (192 - up.height) // 2
        for ty in range(0, up.height, 16 * scale):
            for tx in range(0, up.width, 16 * scale):
                tile_alt = ((tx // (16 * scale)) + (ty // (16 * scale))) % 2
                bg = (74, 78, 94, 255) if tile_alt == 0 else (66, 70, 86, 255)
                draw.rectangle(
                    [stage_x + tx, stage_y + ty, stage_x + tx + 16 * scale - 1, stage_y + ty + 16 * scale - 1],
                    fill=bg,
                )
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + up.width, stage_y + up.height],
            outline=(96, 102, 124, 255),
            width=1,
        )
        sheet.alpha_composite(up, (stage_x, stage_y))

        short = p.stem.replace("mo2k-c01-", "")
        dims = f"{sp.width}x{sp.height}"
        draw.text((ox + 12, oy + cell_h - 24), f"{short} ({dims})", fill=(224, 228, 238, 255))

    sheet.save(PREVIEW_PATH, "PNG")
    return PREVIEW_PATH


def main() -> None:
    builders = [
        draw_lamp_arc_floor,
        draw_lamp_tripod_wood,
        draw_lamp_mushroom,
        draw_ac_stand_tower,
        draw_air_purifier,
        draw_robot_vac_dock,
        draw_humidifier_tower,
        draw_fan_standing,
        draw_heater_oil,
        draw_dehumidifier,
    ]
    paths = [fn() for fn in builders]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
