#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Art Generator for Modern Objects 2000 — Batch c14_b09
Theme: 테마파크·유원지·동물원·포토존 10종 (Theme Park, Amusement Midway, Zoo & Photo Spots)
Locked Palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)

# Compact 3x5 pixel font for crisp signage ('TICKETS', 'ZOO', 'STROLLERS')
FONT_3X5: dict[str, list[str]] = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "E": ["###", "#..", "##.", "#..", "###"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "O": [".#.", "#.#", "#.#", "#.#", ".#."],
    "P": ["##.", "#.#", "##.", "#..", "#.."],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": [".##", "#..", ".#.", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", ".#.", "#..", "###"],
}


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
        only_empty: bool = False,
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    if not only_empty or self.get(x, y)[3] == 0:
                        self.px(x, y, c)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        c_outer = R["pavement"][1]
        c_inner = R["tarmac"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                col = c_outer if (y == y0 or y == y1 or x == x0 or x == x1) else c_inner
                if self.get(x, y)[3] == 0:
                    self.px(x, y, col)

    def text_3x5(
        self,
        x: int,
        y: int,
        text: str,
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
        spacing: int = 1,
    ) -> None:
        cx = x
        for ch in text:
            glyph = FONT_3X5.get(ch)
            if glyph:
                if shadow is not None:
                    for gy, row in enumerate(glyph):
                        for gx, bit in enumerate(row):
                            if bit == "#":
                                self.px(cx + gx + 1, y + gy + 1, shadow)
                for gy, row in enumerate(glyph):
                    for gx, bit in enumerate(row):
                        if bit == "#":
                            self.px(cx + gx, y + gy, fg)
            cx += 3 + spacing

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.im.save(out)
        return out


# ==============================================================================
# 1. mo2k-c14-ticket-booth-pk (3x3 = 48x48, Class A)
#    Festive red-and-cream striped theme-park ticket booth crowned with warm
#    marquee bulbs and 'TICKETS' banner
# ==============================================================================
def gen_ticket_booth_pk() -> Path:
    c = Canvas(3, 3)  # 48x48
    red = R["red"]
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    nav = R["navy"]
    gls = R["glass"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]

    # Ground contact shadow (bottom-right bias)
    c.ground_shadow(6, 44, 44, 46)

    # Decorative top crest / finial crown centered above the 3/4 roof slab
    c.rect(18, 1, 29, 3, yel[3])
    c.hline(19, 28, 1, yel[5])
    c.px(18, 1, org[2])
    c.px(29, 1, org[2])
    c.px(23, 0, yel[5])
    c.px(24, 0, yel[4])
    # Star jewel in crest
    c.px(23, 2, red[3])
    c.px(24, 2, red[4])

    # CLASS A ROOF TOP PLANE (y=3..11 -> 9px parallel rectangular 3/4 top deck!)
    # Strictly parallel vertical outer edges x=5..42 (zero trapezoid!)
    c.rect(5, 3, 42, 11, crm[5])
    # Alternating red & cream circus stripes running front-to-back across roof top
    for sx in range(6, 42):
        stripe_idx = ((sx - 6) // 4) % 2
        for sy in range(4, 11):
            if stripe_idx == 0:
                col = red[4] if sy < 6 else (red[3] if sy < 9 else red[2])
            else:
                col = crm[6] if sy < 6 else (crm[5] if sy < 9 else crm[4])
            c.px(sx, sy, col)
    # Roof perimeter material-tinted trim & bright front roof lip
    c.hline(5, 42, 3, red[1])
    c.vline(5, 3, 11, red[1])
    c.vline(42, 3, 11, red[0])
    # Gold roof molding border inset
    c.hline(6, 41, 4, yel[4])
    c.hline(5, 42, 11, yel[4])  # 1px crisp front edge of roof top

    # Warm marquee light-bulb cornice band (y=12..14)
    c.rect(4, 12, 43, 14, red[1])
    c.hline(4, 43, 12, yel[3])
    for bx in range(6, 43, 4):
        c.px(bx, 13, yel[5])
        c.px(bx + 1, 13, yel[4])
        c.px(bx, 14, org[4])
    c.vline(4, 12, 21, red[0])
    c.vline(43, 12, 21, red[0])

    # 'TICKETS' Marquee Fascia Banner (y=15..21, 7px tall)
    c.rect(5, 15, 42, 21, nav[1])
    c.hline(5, 42, 15, yel[3])
    c.hline(5, 42, 21, yel[2])
    c.vline(5, 15, 21, yel[3])
    c.vline(42, 15, 21, yel[2])
    # 'TICKETS' 7 letters * 4 - 1 = 27px wide -> x=11..37, y=16..20
    c.text_3x5(11, 16, "TICKETS", yel[5], shadow=red[1], spacing=1)

    # Eave overhang shadow under marquee (y=22..23)
    c.hline(6, 41, 22, nav[0])
    c.hline(6, 41, 23, red[0])

    # Booth vertical front body (x=6..41, y=24..44) — strictly straight parallel walls!
    c.vline(6, 23, 44, red[0])
    c.vline(41, 23, 44, red[0])

    # Left & Right festive striped pilasters (x=7..12, x=35..40)
    for x in range(7, 13):
        is_red = ((x - 7) // 2) % 2 == 0
        for y in range(24, 36):
            c.px(x, y, (red[3] if y > 24 else red[2]) if is_red else (crm[5] if y > 24 else crm[3]))
    for x in range(35, 41):
        is_red = ((x - 35) // 2) % 2 == 0
        for y in range(24, 36):
            c.px(x, y, (red[2] if x > 38 else red[3]) if is_red else (crm[4] if x > 38 else crm[5]))

    # Brass decorative wall sconces on pilasters
    for lx in (9, 38):
        c.px(lx, 26, yel[5])
        c.px(lx, 27, org[4])
        c.px(lx, 28, wod[2])

    # Central Teller Glass Window (x=13..34, y=24..34)
    c.box(13, 24, 34, 34, gls[2], wod[1])
    # Lit warm booth interior visible through glass
    c.rect(14, 25, 33, 33, gls[1])
    # Interior warm back glow + ticket roll dispenser + monitor
    c.rect(15, 26, 20, 32, nav[2])
    c.rect(16, 27, 19, 29, gls[4])  # small POS screen
    # Colorful ticket rolls on right interior
    c.rect(28, 27, 32, 32, wod[3])
    c.rect(29, 28, 30, 30, red[4])
    c.rect(31, 28, 32, 30, yel[4])
    # Circular brass speaking grille in center of glass (x=22..25, y=27..29)
    c.rect(22, 27, 25, 29, yel[3])
    c.px(23, 28, wod[1])
    c.px(24, 28, yel[5])
    # Semi-circular pass-through ticket slot at bottom of glass (x=21..26, y=32..33)
    c.rect(21, 32, 26, 33, nav[0])
    c.hline(21, 26, 31, yel[3])
    # Crisp diagonal glass reflection streaks
    c.line(15, 31, 20, 26, gls[5])
    c.line(16, 32, 21, 27, gls[4])
    c.px(18, 27, gls[6])

    # Protruding 3/4 Wooden/Brass Ticket Counter Ledge (x=5..42, y=35..38)
    c.rect(5, 35, 42, 36, ced[5])   # 2px counter top plane
    c.hline(5, 42, 35, ced[6])      # top highlight
    c.hline(5, 42, 37, yel[3])      # brass front trim edge
    c.vline(5, 35, 37, wod[1])
    c.vline(42, 35, 37, wod[1])
    # Small yellow ticket & brochure lying on counter ledge
    c.rect(15, 35, 17, 36, gls[5])
    c.rect(23, 35, 25, 36, yel[5])
    c.hline(7, 40, 38, red[0])      # counter under-shadow

    # Lower Booth Striped Wainscot Apron (x=7..40, y=39..43)
    for x in range(7, 41):
        stripe = ((x - 7) // 3) % 2 == 0
        for y in range(39, 44):
            if stripe:
                col = red[3] if x < 36 else red[2]
            else:
                col = crm[5] if x < 36 else crm[4]
            c.px(x, y, col)
    # Framed gold price plaque on lower front center
    c.box(18, 39, 29, 43, nav[1], yel[3])
    c.hline(20, 27, 41, yel[5])

    # Heavy dark stone/steel booth plinth base (x=5..42, y=44..45)
    c.hline(5, 42, 44, stl[2])
    c.hline(5, 42, 45, stl[0])

    return c.save("mo2k-c14-ticket-booth-pk")


# ==============================================================================
# 2. mo2k-c14-balloon-cart-pk (2x3 = 32x48, Class C)
#    Cheerful striped amusement-park vendor cart tethered with a buoyant bouquet
#    of colorful star & round helium balloons + pinwheels
# ==============================================================================
def gen_balloon_cart_pk() -> Path:
    c = Canvas(2, 3)  # 32x48
    red = R["red"]
    yel = R["yellow"]
    blu = R["blue"]
    pnk = R["pink"]
    tel = R["teal"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    asp = R["asphalt"]

    c.ground_shadow(4, 43, 29, 46)

    def draw_round_balloon(cx: int, cy: int, rx: int, ry: int, ramp: list[tuple[int, int, int, int]]) -> None:
        # Outer silhouette & shaded volume
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                nx = (x - cx) / (rx + 0.35)
                ny = (y - cy) / (ry + 0.35)
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 > 0.72:
                        col = ramp[1] if (nx + ny) > 0 else ramp[2]
                    elif nx < -0.15 and ny < -0.15:
                        col = ramp[5]
                    elif nx < 0.25 and ny < 0.25:
                        col = ramp[4]
                    else:
                        col = ramp[3]
                    c.px(x, y, col)
        # Specular shine
        c.px(cx - rx // 2, cy - ry // 2, wht[6])
        c.px(cx - rx // 2 + 1, cy - ry // 2, ramp[5])
        # Bottom tie knot
        c.px(cx, cy + ry + 1, ramp[2])

    def draw_star_balloon(cx: int, cy: int, ramp: list[tuple[int, int, int, int]]) -> None:
        # 9x9 festive foil star balloon
        pts = [
            (0, -4),
            (-1, -2), (0, -2), (1, -2),
            (-4, -1), (-3, -1), (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1), (3, -1), (4, -1),
            (-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0),
            (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
            (-3, 2), (-2, 2), (-1, 2), (1, 2), (2, 2), (3, 2),
            (-3, 3), (-2, 3), (2, 3), (3, 3),
        ]
        pt_set = set(pts)
        for dx, dy in pts:
            is_edge = any((dx + ox, dy + oy) not in pt_set for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                col = ramp[2] if (dx + dy) <= 0 else ramp[1]
            elif dx <= 0 and dy <= 0:
                col = ramp[5]
            else:
                col = ramp[4]
            c.px(cx + dx, cy + dy, col)
        c.px(cx - 1, cy - 1, wht[6])
        c.px(cx, cy + 3, ramp[2])

    # Tether anchor on left-center of cart deck (x=11, y=28)
    anchor_x, anchor_y = 11, 28

    # Tether strings first (behind foreground balloons)
    balloon_anchors = [
        (7, 13), (22, 12), (14, 9), (5, 20), (18, 19), (25, 19), (11, 17)
    ]
    for bx, by in balloon_anchors:
        c.line(bx, by, anchor_x, anchor_y, stl[4])

    # Back-layer balloons
    draw_round_balloon(7, 9, 4, 4, blu)
    draw_round_balloon(22, 8, 4, 4, tel)
    draw_round_balloon(5, 16, 3, 4, org)
    draw_round_balloon(25, 15, 4, 4, pnk)

    # Mid/Front-layer balloons
    draw_star_balloon(14, 5, yel)         # Crown golden star foil balloon!
    draw_round_balloon(18, 14, 4, 5, red)  # Glossy crimson balloon
    draw_round_balloon(11, 13, 4, 4, pnk)  # Pastel pink balloon

    # Brass tether post & ring rising from cart
    c.vline(anchor_x, 25, 29, yel[4])
    c.px(anchor_x - 1, 26, yel[3])
    c.px(anchor_x + 1, 26, yel[2])

    # Colorful Pinwheel Display Rack on right side of cart (x=21..27, y=22..29)
    c.vline(23, 24, 30, wod[4])
    # Pinwheel 1 (x=21, y=24)
    c.px(21, 24, wht[6])
    c.px(20, 23, red[4]); c.px(19, 23, red[3])
    c.px(22, 23, yel[5]); c.px(22, 22, yel[4])
    c.px(22, 25, blu[4]); c.px(23, 25, blu[3])
    c.px(20, 25, tel[4]); c.px(20, 26, tel[3])
    # Pinwheel 2 (x=26, y=25)
    c.px(26, 25, wht[6])
    c.px(25, 24, pnk[4]); c.px(27, 24, yel[5])
    c.px(27, 26, tel[4]); c.px(25, 26, org[4])

    # Wheeled Vendor Cart (x=4..27, y=28..43)
    # Push handlebar on left (x=1..4, y=29..34)
    c.hline(2, 4, 29, stl[4])
    c.vline(2, 29, 33, stl[3])
    c.hline(2, 4, 33, stl[2])

    # Cart 3/4 Top Counter Deck (y=28..32 -> 5px parallel rectangular top face!)
    c.box(4, 28, 27, 32, crm[5], red[1])
    c.rect(5, 29, 26, 31, crm[6])
    # Helium nozzle & ribbon spools on top deck
    c.rect(6, 29, 8, 31, blu[3])
    c.px(7, 28, yel[4])
    c.rect(14, 29, 16, 30, red[4])
    c.rect(17, 29, 18, 30, yel[4])

    # Festive red-and-white striped mini valance trim (y=32..34)
    for x in range(4, 28):
        is_r = ((x - 4) // 2) % 2 == 0
        c.px(x, 32, red[4] if is_r else wht[6])
        c.px(x, 33, red[3] if is_r else crm[4])
        if (x - 4) % 2 == 0:
            c.px(x, 34, red[2] if is_r else crm[3])

    # Cart Front Body (x=5..26, y=35..41)
    c.box(5, 34, 26, 41, blu[3], blu[0])
    c.rect(7, 36, 24, 39, crm[5])
    # Cute star & stripe carnival badge on front panel
    c.rect(13, 36, 18, 39, red[3])
    c.px(15, 37, yel[5]); c.px(16, 37, yel[5])
    c.px(15, 38, yel[4]); c.px(16, 38, yel[4])

    # Back wheel peek + Front spoked vendor wheels (3/4 depth offset!)
    # Rear wheels slightly higher & darker
    c.rect(7, 41, 10, 43, asp[1])
    c.rect(21, 41, 24, 43, asp[1])
    # Front big spoked wheel on left (cx=10, cy=42, r=3) & caster on right (x=21..25, y=40..45)
    for wy in range(39, 46):
        for wx in range(7, 14):
            d = (wx - 10) ** 2 + (wy - 42) ** 2
            if 5 <= d <= 10:
                c.px(wx, wy, asp[1] if wy > 42 else asp[2])
            elif d < 5:
                c.px(wx, wy, yel[4] if (wx == 10 or wy == 42) else blu[0])
    c.px(10, 42, yel[5])
    # Right wheel
    for wy in range(40, 46):
        for wx in range(20, 26):
            d = (wx - 22.5) ** 2 + (wy - 42.5) ** 2
            if 3.5 <= d <= 8.5:
                c.px(wx, wy, asp[1] if wy > 42 else asp[2])
            elif d < 3.5:
                c.px(wx, wy, yel[4])

    return c.save("mo2k-c14-balloon-cart-pk")


# ==============================================================================
# 3. mo2k-c14-photo-cutout-pk (2x3 = 32x48, Class B)
#    Whimsical wooden tourist-spot painted face-in-hole photo standee depicting
#    a cute bear & explorer scene + 3/4 timber base platform
# ==============================================================================
def gen_photo_cutout_pk() -> Path:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    blu = R["blue"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    org = R["orange"]
    ink = R["ink"]
    flw = R["floorwood"]

    c.ground_shadow(3, 43, 29, 46)

    # Rear diagonal wooden A-brace feet peeking at back corners (y=37..42)
    c.rect(2, 38, 4, 42, wod[1])
    c.rect(27, 38, 29, 42, wod[1])

    # CLASS B LOWER BASE: Sturdy 3/4 Wooden Standee Platform Deck (x=3..28, y=39..45)
    # 5px visible 3/4 top planked deck (y=39..43) + 2px front riser (y=44..45)
    c.box(3, 39, 28, 45, ced[4], wod[0])
    c.rect(4, 40, 27, 42, ced[5])
    for px_x in range(8, 27, 5):
        c.vline(px_x, 40, 42, ced[3])
    c.hline(4, 27, 43, ced[6])  # crisp front deck edge
    c.hline(4, 27, 44, wod[3])  # front vertical riser

    # CLASS B UPPER PANEL: Slim upright painted wooden board (x=4..27, y=3..40)
    # 2px slim top timber edge (no bloated concrete roof!)
    # Scalloped arched wooden crown at top (y=2..8)
    c.rect(9, 2, 22, 4, wod[4])
    c.hline(9, 22, 2, wod[1])
    c.hline(10, 21, 3, ced[6])  # 1-2px slim top wood edge
    c.rect(4, 4, 27, 40, wod[2])
    c.hline(5, 8, 4, wod[1]); c.hline(23, 26, 4, wod[1])
    c.hline(5, 8, 5, ced[5]); c.hline(23, 26, 5, ced[5])  # 1-2px slim top thickness
    c.vline(4, 4, 40, wod[0])
    c.vline(27, 4, 40, wod[0])

    # Header badge 'ZOO' on arched wood crown (x=10..21, y=4..9)
    c.box(10, 4, 21, 9, grn[2], wod[1])
    c.text_3x5(11, 5, "ZOO", yel[5], spacing=1)

    # Painted Artwork Canvas inside wooden frame (x=5..26, y=10..39)
    # Sky & sunny clouds backdrop (y=10..21)
    c.rect(5, 10, 26, 21, blu[5])
    c.hline(5, 26, 10, blu[4])
    c.rect(7, 11, 10, 12, R["white"][6])
    c.rect(22, 11, 25, 12, R["white"][6])
    # Distant green hills & pine trees (y=19..28)
    c.rect(5, 21, 26, 28, fol[4])
    for tx in (6, 16, 25):
        c.vline(tx, 16, 22, fol[2])
        c.rect(tx - 1, 18, tx + 1, 21, fol[3])
    # Foreground meadow grass & wildflowers (y=29..39)
    c.rect(5, 29, 26, 39, fol[5])
    c.hline(5, 26, 38, fol[3])
    c.hline(5, 26, 39, wod[1])
    for fx, fy, fc in ((6, 36, yel[5]), (15, 37, R["pink"][4]), (25, 36, yel[5])):
        c.px(fx, fy, fc)

    # LEFT PAINTED CHARACTER: Plump Cute Forest Bear (x=6..15, y=13..37)
    # Round bear ears above face cutout!
    c.rect(6, 13, 8, 15, flw[2])
    c.px(7, 14, ced[5])
    c.rect(13, 13, 15, 15, flw[2])
    c.px(14, 14, ced[5])
    # Bear head outer ring around face hole (x=7..14, y=15..22)
    c.ellipse(10.5, 18.5, 4.2, 4.0, flw[3])
    # Bear plump body, red neckerchief & honey pot (y=23..37)
    c.rect(7, 23, 14, 34, flw[3])
    c.rect(9, 25, 12, 32, ced[5])  # cream belly patch
    c.hline(8, 13, 23, red[4])     # cheerful red bandana
    c.px(10, 24, red[3]); c.px(11, 24, red[4])
    # Bear paws & golden honey jar on left
    c.rect(6, 25, 7, 28, flw[2])
    c.rect(14, 25, 15, 29, flw[2])
    c.box(6, 28, 9, 32, yel[4], wod[1])  # honey pot with crisp wood outline!
    c.hline(6, 9, 28, org[3])
    c.px(7, 29, yel[5]); c.px(8, 30, yel[5])
    # Bear feet
    c.rect(7, 35, 9, 37, flw[1])
    c.rect(12, 35, 14, 37, flw[1])

    # RIGHT PAINTED CHARACTER: Cheerful Safari Explorer (x=17..25, y=13..37)
    # Safari pith helmet sitting flush right above the face cutout!
    c.rect(18, 13, 24, 15, crm[5])
    c.hline(17, 25, 15, crm[4])
    c.hline(18, 24, 14, wod[3])    # hat band
    c.rect(18, 16, 24, 22, flw[2]) # hair/collar framing the explorer face cutout seamlessly!
    # Explorer collar, khaki safari vest, red shirt & binoculars (y=23..37)
    c.rect(18, 23, 24, 32, crm[3])  # safari vest
    c.vline(21, 23, 31, red[4])     # shirt center
    # Binoculars hanging on chest
    c.rect(20, 26, 22, 28, R["steel"][1])
    c.px(20, 27, R["glass"][5]); c.px(22, 27, R["glass"][5])
    # Arms & boots
    c.rect(17, 24, 18, 29, crm[4])
    c.rect(24, 24, 25, 29, crm[4])
    c.rect(19, 32, 20, 35, ced[3])
    c.rect(22, 32, 23, 35, ced[3])
    c.rect(18, 36, 20, 37, wod[1])
    c.rect(22, 36, 24, 37, wod[1])

    # FACE-IN-HOLE OVAL CUTOUTS! (Showing 1px inner plywood thickness at top, dark void behind)
    # Hole 1 (Bear face: x=8..13, y=16..21)
    for hy in range(16, 22):
        for hx in range(8, 14):
            if ((hx - 10.5) / 2.8) ** 2 + ((hy - 18.5) / 2.8) ** 2 <= 1.0:
                c.px(hx, hy, ced[4] if hy == 16 else ink[0])
    # Hole 2 (Explorer face: x=19..23, y=17..22)
    for hy in range(17, 23):
        for hx in range(19, 24):
            if ((hx - 21.0) / 2.5) ** 2 + ((hy - 19.5) / 2.7) ** 2 <= 1.0:
                c.px(hx, hy, ced[4] if hy == 17 else ink[0])

    return c.save("mo2k-c14-photo-cutout-pk")


# ==============================================================================
# 4. mo2k-c14-zoo-sign-fence (3x2 = 48x32, Class C)
#    Natural timber-and-mesh zoo enclosure viewing rail mounted with an
#    illustrated animal-fact educational plaque
# ==============================================================================
def gen_zoo_sign_fence() -> Path:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    stn = R["stone"]
    grn = R["green"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    blu = R["blue"]
    fol = R["foliage"]
    red = R["red"]

    # Ground contact shadow along fence line & posts
    c.ground_shadow(3, 27, 45, 30)

    # Open Wire-Mesh Enclosure Panels between posts (x=7..40, y=11..24)
    # Top & bottom steel channel bars
    c.hline(7, 40, 11, stl[1])
    c.hline(7, 40, 24, stl[1])
    c.hline(7, 40, 25, ced[3])  # lower wooden kick-rail
    c.hline(7, 40, 26, wod[1])
    # Crisp open Class-C woven wire mesh (transparent gaps preserved so ground shows through!)
    for y in range(12, 24):
        for x in range(8, 40):
            if (x % 3 == 0) or (y % 3 == 0):
                col = stl[3] if (x % 3 == 0 and y % 3 == 0) else stl[1]
                c.px(x, y, col)

    # Top Horizontal 3/4 Timber Viewing Handrail (x=3..44, y=6..10)
    # 3px 3/4 top wood face (y=6..8) + 2px front shaded face (y=9..10)
    c.hline(3, 44, 6, wod[1])
    c.hline(4, 43, 7, ced[6])
    c.hline(4, 43, 8, ced[5])
    c.hline(4, 43, 9, ced[3])
    c.hline(4, 43, 10, wod[1])

    # Three Heavy Timber Fence Posts (left x=3..7, center x=22..25, right x=40..44)
    for px0, px1 in ((3, 7), (22, 25), (40, 44)):
        # Stone footing collar at bottom (y=25..28)
        c.box(px0 - 1, 25, px1 + 1, 28, stn[3], stn[0])
        c.hline(px0, px1, 25, stn[5])
        # Vertical timber post shaft (y=5..26)
        c.box(px0, 5, px1, 26, ced[3], wod[0])
        # 3/4 Post top cap (3px visible bevel top y=4..6)
        c.rect(px0, 4, px1, 6, ced[5])
        c.hline(px0, px1, 4, wod[1])
        c.hline(px0 + 1, px1 - 1, 5, ced[6])
        c.hline(px0 + 1, px1 - 1, 7, wod[2])
        # Wood bark vertical highlights
        c.vline(px0 + 1, 8, 25, ced[4])
        if px1 - px0 >= 4:
            c.vline(px0 + 2, 8, 25, ced[3])
            c.vline(px1 - 1, 8, 25, wod[2])

    # Illustrated Animal Educational Plaque mounted at angled 3/4 tilt on front center (x=12..35, y=8..22)
    # Drop shadow onto mesh behind plaque
    c.rect(13, 10, 36, 23, stl[0])
    # Forest-green powder-coated aluminum lectern frame
    c.box(12, 8, 35, 21, grn[2], grn[0])
    c.hline(13, 34, 9, grn[4])  # angled top bevel rim catchlight

    # Cream illustrated info board inside frame (x=14..33, y=10..19)
    c.rect(14, 10, 33, 19, crm[6])

    # Left half of plaque (x=15..22, y=11..18): Adorable Lion / Giraffe Portrait!
    c.rect(15, 11, 22, 18, blu[5])  # sky portrait box
    c.hline(15, 22, 18, fol[4])     # savanna grass strip
    # Cute Lion head: fluffy orange/brown mane + golden face + ears!
    c.rect(16, 12, 21, 17, org[2])  # fluffy mane ring
    c.px(16, 12, blu[5]); c.px(21, 12, blu[5])
    c.px(16, 11, yel[4]); c.px(21, 11, yel[4])  # round ears peeking
    c.rect(17, 13, 20, 16, yel[4])  # golden lion face
    c.px(17, 14, wod[0]); c.px(20, 14, wod[0])  # cute eyes
    c.px(18, 15, red[3]); c.px(19, 15, crm[6])  # nose & muzzle

    # Right half of plaque (x=24..32, y=11..18): Title banner, facts & paw/status icon
    c.hline(24, 32, 11, org[3])
    c.hline(24, 30, 12, org[4])     # species header bar
    c.hline(24, 32, 14, stl[2])     # text line 1
    c.hline(24, 31, 16, stl[3])     # text line 2
    # Conservation status green dot & map badge
    c.rect(24, 18, 26, 18, grn[3])
    c.rect(29, 17, 32, 18, yel[4])

    return c.save("mo2k-c14-zoo-sign-fence")


# ==============================================================================
# 5. mo2k-c14-souvenir-cart-pk (3x3 = 48x48, Class A)
#    Vibrant canopy theme-park merchandise kiosk packed with cute animal-ear
#    headbands, plushies, and bubble wands
# ==============================================================================
def gen_souvenir_cart_pk() -> Path:
    c = Canvas(3, 3)  # 48x48
    tel = R["teal"]
    pnk = R["pink"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    ced = R["cedar"]
    wod = R["wood"]
    kuro = R["kuro"]
    asp = R["asphalt"]

    c.ground_shadow(5, 43, 44, 46)

    # Golden brass finials atop canopy corners & center peak
    for fx in (6, 23, 41):
        c.px(fx, 1, yel[5])
        c.px(fx, 2, yel[3])
        if fx == 23:
            c.px(24, 1, yel[4]); c.px(24, 2, yel[3])

    # CLASS A CANOPY ROOF TOP (x=4..43, y=3..11 -> 9px deep parallel rectangular 3/4 awning!)
    # Strictly straight vertical sides x=4..43 (zero trapezoid!)
    stripe_ramps = [tel, crm, pnk, crm]
    for x in range(4, 44):
        sr = stripe_ramps[((x - 4) // 4) % 4]
        for y in range(3, 12):
            if y == 3:
                col = sr[2]
            elif y < 6:
                col = sr[5]
            elif y < 10:
                col = sr[4]
            else:
                col = sr[3]
            c.px(x, y, col)
    c.vline(4, 3, 14, tel[0])
    c.vline(43, 3, 14, pnk[0])
    c.hline(4, 43, 11, yel[4])  # 1px crisp gold front awning rib

    # Scalloped Festive Valance (y=12..15)
    for x in range(4, 44):
        sr = stripe_ramps[((x - 4) // 4) % 4]
        local_x = (x - 4) % 4
        c.px(x, 12, sr[3])
        c.px(x, 13, sr[2])
        if local_x in (1, 2):
            c.px(x, 14, sr[2])
            c.px(x, 15, yel[3])  # gold tassel fringe
        else:
            c.px(x, 14, yel[3])

    # Canopy brass support poles (left x=6..7, right x=40..41, y=15..29)
    for px0 in (6, 40):
        c.vline(px0, 15, 29, yel[4])
        c.vline(px0 + 1, 15, 29, yel[2])

    # Warm display pegboard & dark plush shelf backdrop (x=9..38, y=15..28)
    c.rect(9, 15, 38, 21, crm[3])      # warm cream-tan pegboard so dark mouse ears pop!
    c.hline(9, 38, 15, wod[2])
    c.rect(9, 22, 38, 28, R["navy"][1])
    c.hline(9, 38, 22, wod[3])         # middle wooden display shelf

    # ROW 1 (y=16..21): Cute Animal-Ear Headbands on T-bar stands!
    # 1) Mouse-ear headband with red bow (x=11..16)
    c.px(11, 16, kuro[1]); c.px(12, 16, kuro[2])
    c.px(11, 17, kuro[1]); c.px(12, 17, kuro[1])
    c.px(15, 16, kuro[2]); c.px(16, 16, kuro[1])
    c.px(15, 17, kuro[1]); c.px(16, 17, kuro[1])
    c.px(13, 17, red[4]); c.px(14, 17, red[3])  # cute red bow!
    c.hline(12, 15, 18, kuro[1])
    c.vline(12, 19, 21, kuro[1]); c.vline(15, 19, 21, kuro[1])

    # 2) Pastel Bunny-ear headband (x=19..24)
    c.vline(20, 16, 18, wht[6]); c.px(20, 17, pnk[4])
    c.vline(23, 16, 18, wht[6]); c.px(23, 17, pnk[4])
    c.hline(20, 23, 19, pnk[3])
    c.vline(20, 20, 21, pnk[2]); c.vline(23, 20, 21, pnk[2])

    # 3) Bear-ear brown plush headband (x=26..31)
    c.rect(26, 17, 27, 18, wod[3]); c.px(27, 18, ced[6])
    c.rect(30, 17, 31, 18, wod[3]); c.px(30, 18, ced[6])
    c.hline(27, 30, 19, wod[3])
    c.vline(27, 20, 21, wod[2]); c.vline(30, 20, 21, wod[2])

    # 4) Tiger/Cat orange headband (x=33..37)
    c.px(33, 17, org[3]); c.px(37, 17, org[3])
    c.hline(33, 37, 18, org[4])
    c.vline(34, 19, 21, org[2]); c.vline(36, 19, 21, org[2])

    # ROW 2 (y=23..28): Plump Stuffed Plushies sitting on shelf!
    # Plush 1: Pink Teddy (x=10..15, y=23..28)
    c.px(10, 23, pnk[3]); c.px(14, 23, pnk[3])
    c.rect(11, 23, 13, 25, pnk[4])
    c.px(11, 24, wod[0]); c.px(13, 24, wod[0])
    c.rect(10, 26, 14, 28, pnk[4])
    c.px(10, 26, pnk[3]); c.px(14, 26, pnk[3])
    c.rect(11, 26, 13, 27, pnk[5])
    # Plush 2: Sunny Yellow Chick/Duckling (x=17..21, y=23..28)
    c.rect(18, 23, 20, 25, yel[5])
    c.px(18, 24, wod[0]); c.px(20, 24, wod[0]); c.px(19, 25, org[4])
    c.rect(17, 26, 21, 28, yel[4])
    c.px(17, 27, org[4]); c.px(21, 27, org[4])
    # Plush 3: Sky-Blue Whale/Penguin Plush (x=23..28, y=23..28)
    c.rect(24, 23, 27, 25, blu[4])
    c.px(24, 24, wod[0]); c.px(27, 24, wod[0])
    c.rect(23, 26, 28, 28, blu[3])
    c.rect(25, 26, 26, 28, wht[6])
    # Plush 4: Cream Puppy Plush with floppy brown ears (x=30..34, y=23..28)
    c.vline(30, 24, 25, wod[3]); c.vline(34, 24, 25, wod[3])
    c.rect(31, 23, 33, 25, crm[6])
    c.px(31, 24, wod[0]); c.px(33, 24, wod[0])
    c.rect(30, 26, 34, 28, crm[5])
    c.px(32, 26, red[4])  # tiny red collar!

    # CLASS A COUNTER DECK (x=5..42, y=29..33 -> 5px deep parallel 3/4 counter top!)
    c.box(5, 29, 42, 33, ced[5], wod[1])
    c.rect(6, 30, 41, 32, crm[5])
    c.hline(5, 42, 33, yel[4])  # crisp gold counter edge

    # Bubble Wands Jar standing on right side of counter (x=35..40, y=24..31)
    c.rect(36, 28, 39, 31, R["glass"][4])
    c.hline(36, 39, 28, R["glass"][6])
    # Colorful bubble-wand loops poking out!
    c.px(35, 25, pnk[4]); c.px(36, 24, pnk[5]); c.px(36, 26, pnk[4]); c.px(36, 27, pnk[3])
    c.px(38, 24, yel[5]); c.px(39, 25, yel[4]); c.px(38, 26, yel[4]); c.px(38, 27, yel[3])
    c.px(40, 26, tel[5]); c.px(39, 27, tel[4])
    # Merchandise basket & price card on left counter
    c.rect(9, 30, 14, 31, red[4])
    c.rect(18, 30, 22, 31, wht[6])

    # Lower Kiosk Wagon Body (x=6..41, y=34..42)
    c.box(6, 34, 41, 42, tel[2], tel[0])
    c.hline(7, 40, 34, tel[1])  # counter overhang shadow
    # Decorative pastel inset panels with gold molding
    c.box(9, 36, 22, 40, crm[5], yel[3])
    c.box(25, 36, 38, 40, crm[5], yel[3])
    # Cute heart/star emblems inside panels
    c.rect(15, 37, 16, 39, pnk[4])
    c.rect(31, 37, 32, 39, tel[4])

    # Vintage Decorative Spoked Wagon Wheels on left & right lower corners (cy=41)
    for wcx in (11, 36):
        for wy in range(38, 46):
            for wx in range(wcx - 4, wcx + 5):
                d2 = (wx - wcx) ** 2 + (wy - 41.5) ** 2
                if 6.5 <= d2 <= 14.5:
                    c.px(wx, wy, asp[1] if wy > 41 else wod[2])
                elif d2 < 6.5:
                    if wx == wcx or int(round(wy)) == 42:
                        c.px(wx, wy, yel[4])
        c.px(wcx, 41, yel[5])

    return c.save("mo2k-c14-souvenir-cart-pk")


# ==============================================================================
# 6. mo2k-c14-ringtoss-booth (3x3 = 48x48, Class A)
#    Carnival striped-awning midway game booth stocked with colorful bottle
#    targets, hanging plush prizes, and fairy lights
# ==============================================================================
def gen_ringtoss_booth() -> Path:
    c = Canvas(3, 3)  # 48x48
    blu = R["blue"]
    yel = R["yellow"]
    red = R["red"]
    crm = R["cream"]
    pnk = R["pink"]
    grn = R["green"]
    tel = R["teal"]
    org = R["orange"]
    nav = R["navy"]
    wod = R["wood"]
    ced = R["cedar"]
    wht = R["white"]

    c.ground_shadow(5, 44, 44, 46)

    # CLASS A CARNIVAL STRIPED AWNING TOP (x=4..43, y=3..10 -> 8px parallel rectangular 3/4 roof!)
    # Strictly straight vertical outer edges x=4..43 (zero trapezoid!)
    for x in range(4, 44):
        is_blue = ((x - 4) // 4) % 2 == 0
        for y in range(3, 11):
            if is_blue:
                col = blu[2] if y == 3 else (blu[4] if y < 7 else blu[3])
            else:
                col = yel[3] if y == 3 else (yel[5] if y < 7 else yel[4])
            c.px(x, y, col)
    c.vline(4, 3, 14, blu[0])
    c.vline(43, 3, 14, blu[0])
    c.hline(4, 43, 10, red[3])  # bold carnival trim rib

    # Awning Front Valance + Glowing Fairy Lights String (y=11..14)
    for x in range(4, 44):
        is_blue = ((x - 4) // 4) % 2 == 0
        c.px(x, 11, blu[3] if is_blue else yel[4])
        c.px(x, 12, blu[2] if is_blue else yel[3])
        if (x - 4) % 4 in (1, 2):
            c.px(x, 13, blu[1] if is_blue else org[3])
    # Warm fairy light bulbs draped across eave (y=14..15)
    for lx in range(7, 42, 4):
        c.px(lx, 14, yel[5])
        c.px(lx + 2, 15, org[4])

    # Booth Timber Side Walls & Dark Midway Interior Stage (x=5..42, y=14..31)
    c.rect(5, 15, 7, 31, wod[3])
    c.vline(5, 14, 44, wod[0])
    c.rect(40, 15, 42, 31, wod[2])
    c.vline(42, 14, 44, wod[0])
    c.rect(8, 15, 39, 30, nav[0])

    # Hanging Carnival Plush Prizes dangling from top rafter! (y=16..21)
    # 1) Pink teddy bear prize (x=10..14)
    c.px(10, 16, pnk[3]); c.px(14, 16, pnk[3])  # teddy ears
    c.rect(11, 16, 13, 18, pnk[4]); c.px(11, 17, wod[0]); c.px(13, 17, wod[0])
    c.rect(10, 19, 14, 20, pnk[3]); c.px(12, 19, pnk[5])
    # 2) Emerald frog plush prize (x=17..21)
    c.px(17, 16, wht[6]); c.px(21, 16, wht[6])
    c.rect(18, 16, 20, 18, grn[4]); c.px(18, 17, wod[0]); c.px(20, 17, wod[0])
    c.rect(17, 19, 21, 20, grn[3]); c.hline(18, 20, 19, yel[5])
    # 3) Golden star cushion prize (x=25..29)
    c.px(27, 15, yel[5])
    c.hline(25, 29, 17, yel[5]); c.rect(26, 16, 28, 19, yel[4])
    c.px(26, 20, org[4]); c.px(28, 20, org[4]); c.px(27, 17, wht[6])
    # 4) Sky-blue bunny/whale prize (x=33..37)
    c.px(34, 15, tel[4]); c.px(36, 15, tel[4])
    c.rect(34, 16, 36, 18, tel[4]); c.px(34, 17, wod[0]); c.px(36, 17, wod[0])
    c.rect(33, 19, 37, 20, tel[3]); c.px(35, 19, wht[6])

    # LEFT GAME ZONE (x=9..22, y=22..29): Balloon-Dart Corkboard Grid!
    c.box(9, 22, 22, 29, ced[3], wod[1])
    balloon_cols = [red[4], yel[5], tel[4], pnk[4], grn[4], org[4]]
    bi = 0
    for by in (23, 26):
        for bx in (11, 14, 17, 20):
            bc = balloon_cols[bi % len(balloon_cols)]
            c.px(bx, by, bc); c.px(bx + 1, by, bc)
            c.px(bx, by + 1, bc); c.px(bx + 1, by + 1, bc)
            c.px(bx, by, wht[6])  # tiny specular pop
            bi += 1

    # RIGHT GAME ZONE (x=24..38, y=22..30): Ring-Toss Bottle Pyramid!
    # Stepped red/wood target table inside booth
    c.rect(25, 28, 37, 30, red[2])
    c.hline(25, 37, 28, red[4])
    # Upright colorful glass bottles (x=26, 29, 32, 35)
    bottle_ramps = [tel, wht, grn, tel]
    for idx, bx in enumerate((26, 29, 32, 35)):
        br = bottle_ramps[idx]
        c.px(bx, 24, br[5])          # bottle neck top
        c.px(bx, 25, br[4])
        c.rect(bx, 26, bx + 1, 27, br[4])
        c.px(bx, 26, br[5])
    # Winning gold ring looped around bottle at x=29!
    c.hline(28, 31, 26, yel[5])
    c.px(28, 27, org[4]); c.px(31, 27, org[4])

    # CLASS A FRONT PLAY COUNTER (x=4..43, y=31..35 -> 5px deep parallel 3/4 counter top!)
    c.box(4, 31, 43, 35, ced[5], wod[0])
    c.rect(5, 32, 42, 34, ced[6])
    c.hline(5, 42, 34, ced[4])
    # Stacks of colorful toss rings & feathered dart cup sitting on counter top!
    c.hline(9, 12, 32, red[4]); c.hline(9, 12, 33, red[3])      # red toss rings
    c.hline(14, 17, 32, yel[5]); c.hline(14, 17, 33, org[4])    # gold toss rings
    # Dart holder cup at x=21..22
    c.rect(21, 31, 22, 33, blu[3])
    c.px(21, 30, red[4]); c.px(22, 30, yel[5])                  # dart flights!
    # Extra toss rings on right
    c.hline(31, 34, 32, pnk[4]); c.hline(31, 34, 33, pnk[3])

    # Carnival Harlequin Diamond Front Apron (x=5..42, y=36..44)
    c.rect(5, 36, 42, 44, blu[2])
    c.hline(5, 42, 36, nav[0])  # counter overhang shadow
    for x in range(6, 42):
        for y in range(37, 44):
            # Crisp carnival diamond check pattern in red, cream, and royal blue
            dx = (x - 6) % 8
            dy = y - 37
            dist = abs(dx - 3.5) + abs(dy - 3.0)
            if dist < 2.6:
                c.px(x, y, red[3] if dx < 4 else red[2])
            elif dist < 3.8:
                c.px(x, y, yel[4])
            else:
                c.px(x, y, crm[5] if y < 42 else crm[4])
    c.hline(4, 43, 44, wod[1])
    c.hline(4, 43, 45, nav[0])

    return c.save("mo2k-c14-ringtoss-booth")


# ==============================================================================
# 7. mo2k-c14-stroller-wagon-p (3x2 = 48x32, Class C)
#    Neat row of 2 colorful theme-park rental kids' buggies parked under a
#    cheerful blue 'STROLLERS' sign
# ==============================================================================
def gen_stroller_wagon_p() -> Path:
    c = Canvas(3, 2)  # 48x32
    blu = R["blue"]
    yel = R["yellow"]
    red = R["red"]
    tel = R["teal"]
    pnk = R["pink"]
    wht = R["white"]
    stl = R["steel"]
    nav = R["navy"]
    asp = R["asphalt"]
    org = R["orange"]

    # Ground contact shadows under signposts & both rental buggies
    c.ground_shadow(4, 27, 44, 30)

    # Twin Steel Rental Station Posts (left x=5..6, right x=41..42, y=3..28)
    for px0 in (5, 41):
        c.rect(px0 - 1, 26, px0 + 2, 28, stl[2])
        c.hline(px0 - 1, px0 + 2, 26, stl[4])
        c.vline(px0, 3, 27, stl[4])
        c.vline(px0 + 1, 3, 27, stl[1])
        c.px(px0, 2, yel[4]); c.px(px0 + 1, 2, yel[3])  # cheerful yellow post finial

    # Overhead Cheerful Sky-Blue 'STROLLERS' Banner Sign (x=6..41, y=2..10)
    # 2px 3/4 slim top rim (Class C thin signboard proportion!)
    c.box(6, 2, 41, 10, blu[3], blu[0])
    c.hline(7, 40, 3, blu[5])  # 3/4 top edge catchlight
    # Full 9-letter 'STROLLERS': custom compact kerning so all 9 letters fit x=7..40 cleanly!
    stroller_offsets = [("S", 7), ("T", 11), ("R", 15), ("O", 19), ("L", 23), ("L", 26), ("E", 29), ("R", 33), ("S", 37)]
    for ch, lx in stroller_offsets:
        glyph = FONT_3X5[ch]
        width_lim = 2 if ch == "L" else 3
        for gy, row in enumerate(glyph):
            for gx in range(width_lim):
                if row[gx] == "#":
                    c.px(lx + gx + 1, 4 + gy + 1, blu[1])
        for gy, row in enumerate(glyph):
            for gx in range(width_lim):
                if row[gx] == "#":
                    c.px(lx + gx, 4 + gy, wht[6])

    # Helper to draw a colorful 3/4 theme-park rental kids' canopy buggy
    def draw_rental_buggy(
        x0: int,
        hood_ramp: list[tuple[int, int, int, int]],
        body_ramp: list[tuple[int, int, int, int]],
        trim_ramp: list[tuple[int, int, int, int]],
    ) -> None:
        # Rear push-handle bar (x0+11..x0+13, y=13..19)
        c.hline(x0 + 11, x0 + 14, 13, stl[3])
        c.vline(x0 + 13, 13, 21, stl[2])

        # 3/4 Sun-Hood Canopy (x0+4..x0+12, y=12..17 -> 4px rounded 3/4 top hood!)
        c.box(x0 + 4, 12, x0 + 12, 17, hood_ramp[4], hood_ramp[1])
        c.rect(x0 + 5, 13, x0 + 11, 15, hood_ramp[5])  # bright 3/4 hood top face
        c.hline(x0 + 4, x0 + 12, 16, trim_ramp[4])     # cheerful front visor stripe
        # Canopy side support strut
        c.vline(x0 + 11, 17, 21, stl[2])

        # Open cabin & cozy padded toddler seat + tiny steering wheel (y=18..22)
        c.rect(x0 + 6, 18, x0 + 11, 22, nav[1])
        c.rect(x0 + 8, 18, x0 + 10, 21, nav[3])        # padded backrest/seat
        c.px(x0 + 5, 19, yel[5]); c.px(x0 + 5, 20, stl[2])  # toy steering wheel!

        # Cute Coupe Buggy Body facing front-left 3/4 (x0+1..x0+13, y=21..26)
        # 3px 3/4 front hood nose top (x0+1..x0+5, y=20..22)
        c.rect(x0 + 1, 20, x0 + 5, 22, body_ramp[5])
        c.hline(x0 + 1, x0 + 5, 20, body_ramp[2])
        # Buggy lower tub body
        c.box(x0 + 1, 22, x0 + 13, 26, body_ramp[3], body_ramp[0])
        c.hline(x0 + 2, x0 + 12, 23, body_ramp[4])
        # Cute headlight 'eyes' & smile bumper on front nose (x0+1..x0+4)
        c.px(x0 + 2, 23, wht[6])
        c.px(x0 + 4, 23, wht[6])
        c.hline(x0 + 1, x0 + 4, 25, trim_ramp[5])
        # Number tag on side ('1' / '2')
        c.rect(x0 + 8, 23, x0 + 10, 25, wht[6])

        # 4 Rubber Buggy Wheels with 3/4 back/front depth offset!
        # Far-side wheels (y=26..27)
        c.rect(x0 + 1, 26, x0 + 2, 27, asp[0])
        # Front-near & rear-near wheels (y=25..28) with bright hubcaps
        for wx in (x0 + 3, x0 + 10):
            c.rect(wx, 25, wx + 2, 28, asp[1])
            c.px(wx + 1, 26, trim_ramp[5])
            c.px(wx + 1, 27, stl[4])

    # Buggy 1 (left, x=8..22): Sunny Yellow canopy + Festive Red coupe body
    draw_rental_buggy(8, yel, red, yel)
    c.px(17, 24, red[3])

    # Buggy 2 (right, x=25..39): Mint-Turquoise canopy + Coral-Pink/Sky-Blue body
    draw_rental_buggy(25, tel, pnk, org)
    c.px(34, 24, tel[3])

    return c.save("mo2k-c14-stroller-wagon-p")


# ==============================================================================
# 8. mo2k-c14-bench-character (3x3 = 48x48, Class C)
#    Romantic park photo-spot white bench framed by a glowing pastel-pink
#    heart-shaped floral arch
# ==============================================================================
def gen_bench_character() -> Path:
    c = Canvas(3, 3)  # 48x48
    pnk = R["pink"]
    red = R["red"]
    wht = R["white"]
    cwh = R["coolwhite"]
    fol = R["foliage"]
    yel = R["yellow"]
    crm = R["cream"]
    stn = R["stone"]

    # Paved stone photo-spot base shadow
    c.ground_shadow(6, 42, 42, 46)

    # HEART-SHAPED FLORAL ARCH (x=4..43, y=2..37)
    # Parametric heart curve centerline anchored cleanly into the twin side planters (no stray pixels under bench!)
    heart_centers: list[tuple[int, int]] = []
    for deg in list(range(12, 138, 4)) + list(range(223, 349, 4)):
        t = math.radians(deg)
        hx = 23.5 + 1.12 * (16.0 * (math.sin(t) ** 3))
        hy = 19.5 - 1.05 * (
            13.0 * math.cos(t)
            - 5.0 * math.cos(2 * t)
            - 2.0 * math.cos(3 * t)
            - math.cos(4 * t)
        )
        if hy <= 36.5:
            heart_centers.append((int(round(hx)), int(round(hy))))

    # Layer 1: Deep emerald foliage & dark rose shadow backing (3..4px radius clusters)
    for idx, (cx, cy) in enumerate(heart_centers):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 10:
                    if ((cx + dx) * 7 + (cy + dy) * 13) % 5 == 0:
                        c.px(cx + dx, cy + dy, fol[1] if dy > 0 else fol[3])
                    else:
                        c.px(cx + dx, cy + dy, pnk[1] if (dx + dy > 1) else pnk[2])

    # Layer 2: Crisp emerald leaf clusters poking around outer/inner garland
    for idx, (cx, cy) in enumerate(heart_centers[::2]):
        ox = -3 if cx < 24 else 3
        c.px(cx + ox, cy, fol[4])
        c.px(cx + ox, cy + 1, fol[2])
        c.px(cx - ox // 2, cy + 2, fol[3])

    # Layer 3: Individual clustered 2x2 & 3x3 pastel-pink & crimson rose blossoms (no flat gradient!)
    for idx, (cx, cy) in enumerate(heart_centers[::2]):
        bx = cx + ((idx % 3) - 1)
        by = cy + (((idx // 2) % 3) - 1)
        is_crimson = (idx % 4 == 0)
        if is_crimson:
            c.rect(bx - 1, by - 1, bx + 1, by + 1, red[3])
            c.px(bx - 1, by - 1, red[4])
            c.px(bx, by, red[5])
            c.px(bx + 1, by + 1, red[1])
        else:
            c.rect(bx - 1, by - 1, bx + 1, by + 1, pnk[4])
            c.px(bx - 1, by - 1, pnk[5])
            c.px(bx, by - 1, wht[6])
            c.px(bx + 1, by + 1, pnk[2])

    # Layer 4: Glowing warm fairy-light bulbs twinkling along the floral heart arch!
    for idx, (cx, cy) in enumerate(heart_centers[::4]):
        c.px(cx, cy, yel[5])
        if idx % 2 == 0:
            c.px(cx + 1, cy, crm[6])

    # Twin White Sculpted Stone Planter Pedestals anchoring the floral arch (x=7..12 & x=35..40, y=36..43)
    for px0 in (7, 35):
        # Lush low flowers spilling over planter rim
        c.rect(px0, 35, px0 + 5, 37, fol[3])
        c.px(px0 + 1, 35, pnk[5]); c.px(px0 + 3, 35, yel[5]); c.px(px0 + 4, 36, pnk[4])
        # 3/4 White Planter Box (3px top rim + sculpted front)
        c.box(px0, 37, px0 + 5, 43, wht[4], cwh[0])
        c.hline(px0 + 1, px0 + 4, 38, wht[6])  # 3/4 top rim highlight
        c.rect(px0 + 1, 39, px0 + 4, 42, wht[5])
        c.hline(px0, px0 + 5, 43, cwh[1])

    # ROMANTIC WHITE WROUGHT-IRON / WOOD PARK PHOTO BENCH (x=13..34, y=27..44)
    # Backrest frame with delicate sculpted heart medallion in center (y=27..34)
    c.box(14, 28, 33, 34, wht[4], cwh[0])
    c.hline(14, 33, 27, cwh[0])
    c.hline(15, 32, 28, wht[6])  # slim 3/4 top rail highlight
    # Vertical white slats with open gaps showing dark foliage/space behind
    for sx in range(15, 33):
        if sx % 2 == 0:
            c.vline(sx, 29, 33, wht[5])
        else:
            c.vline(sx, 29, 33, cwh[1])
    # Center romantic pink heart emblem on bench backrest (x=22..25, y=29..32)
    c.px(22, 29, pnk[4]); c.px(25, 29, pnk[4])
    c.hline(22, 25, 30, pnk[5])
    c.hline(22, 25, 31, pnk[4])
    c.hline(23, 24, 32, pnk[3])

    # Curved white armrests on left & right (x=13..14, x=33..34, y=32..37)
    for ax in (13, 33):
        c.rect(ax, 32, ax + 1, 33, wht[6])
        c.vline(ax, 32, 38, cwh[0])
        c.vline(ax + 1, 33, 37, wht[4])

    # CLASS C 3/4 BENCH SEAT (x=13..34, y=34..38 -> 3px visible 3/4 top seat + 1px front lip)
    c.box(13, 34, 34, 38, wht[5], cwh[0])
    c.hline(14, 33, 35, wht[6])  # bright 3/4 seat plank 1
    c.hline(14, 33, 36, cwh[4])  # plank seam
    c.hline(14, 33, 37, wht[6])  # front edge of seat

    # Cute plush crimson cushion resting on bench seat (x=27..31, y=32..36)
    c.box(27, 32, 31, 36, red[4], red[1])
    c.px(28, 33, red[5]); c.px(29, 33, pnk[5])

    # Bench Legs with clear 3/4 front/back depth offset!
    # Rear legs (shorter/higher y=39..42, darker coolwhite)
    c.rect(16, 39, 17, 42, cwh[1])
    c.rect(30, 39, 31, 42, cwh[1])
    # Front legs (lower y=39..44, brighter white with dark outline)
    for lx in (14, 32):
        c.vline(lx, 39, 44, cwh[0])
        c.vline(lx + 1, 39, 44, wht[5])
        c.px(lx + 1, 44, cwh[1])

    # Fallen pink flower petals scattered charmingly on ground at front
    for px_x, px_y in ((11, 44), (19, 43), (26, 44), (35, 45)):
        c.px(px_x, px_y, pnk[4])

    return c.save("mo2k-c14-bench-character")


# ==============================================================================
# 9. mo2k-c14-penny-press-pk (2x2 = 32x32, Class A)
#    Tourist-landmark wooden stamp-rally desk beside a gleaming brass
#    hand-crank souvenir pressed-penny machine
# ==============================================================================
def gen_penny_press_pk() -> Path:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    stl = R["steel"]

    c.ground_shadow(2, 27, 30, 30)

    # ------------------------------------------------------------------
    # LEFT UNIT (x=2..15, y=7..28): Tourist Wooden Stamp-Rally Desk (Class A)
    # ------------------------------------------------------------------
    # Small green & cream 'STAMP' back header riser (x=3..14, y=7..10)
    c.box(3, 7, 14, 10, grn[2], wod[0])
    c.hline(4, 13, 8, grn[4])
    c.hline(5, 12, 9, crm[6])

    # CLASS A 3/4 WOODEN DESKTOP (x=2..15, y=10..16 -> 6px deep parallel rectangular top!)
    c.box(2, 10, 15, 16, ced[5], wod[0])
    c.rect(3, 11, 14, 15, ced[5])
    c.hline(3, 14, 11, ced[4])
    c.hline(3, 14, 15, ced[6])  # 1px bright front desktop edge

    # Open white stamp-rally booklet on left of desktop (x=4..8, y=12..14)
    c.rect(4, 12, 8, 14, wht[6])
    c.vline(6, 12, 14, stl[4])  # book spine
    c.px(5, 13, red[4])         # fresh red stamp mark!

    # Red ink pad & upright wooden rubber stamp handle on right of desktop (x=10..13)
    c.rect(10, 13, 13, 14, red[3])
    c.px(11, 13, red[4])
    # Stamp handle knob standing at (x=12, y=10..12) tethered by tiny chain
    c.px(12, 10, red[4])
    c.vline(12, 11, 12, wod[2])

    # Overhang eave shadow + Paneled Wooden Desk Cabinet Front (x=3..14, y=17..28)
    c.hline(3, 14, 17, wod[0])
    c.box(3, 17, 14, 28, ced[3], wod[0])
    c.box(5, 19, 12, 25, ced[4], wod[2])
    # Tiny green rally emblem on front panel
    c.rect(8, 21, 9, 23, grn[3])
    c.hline(3, 14, 27, wod[2])

    # ------------------------------------------------------------------
    # RIGHT UNIT (x=16..30, y=3..28): Gleaming Brass Pressed-Penny Machine (Class A)
    # ------------------------------------------------------------------
    # CLASS A 3/4 TOP CABINET CROWN (x=16..28, y=3..8 -> 6px parallel rectangular 3/4 top!)
    c.box(16, 3, 28, 8, yel[3], wod[0])
    c.rect(17, 4, 27, 7, yel[4])
    c.hline(17, 27, 4, org[3])
    c.hline(17, 27, 7, yel[5])  # gleaming brass front cornice lip
    # Small 'PENNY' marquee plaque on front cornice (y=8..10)
    c.rect(17, 8, 27, 9, red[2])
    c.hline(18, 26, 8, yel[5])

    # Upper Glass Viewing Case revealing heavy Brass Rolling Gears (x=16..28, y=10..18)
    c.box(16, 10, 28, 18, gls[1], wod[0])
    # Brass gear wheel 1 (x=18..21, y=12..15)
    c.rect(18, 12, 21, 15, yel[4])
    c.px(19, 13, yel[5]); c.px(20, 14, org[3])
    c.px(19, 14, wod[1])
    # Meshing copper/brass roller gear 2 (x=22..25, y=13..16)
    c.rect(22, 13, 25, 16, org[4])
    c.px(23, 14, yel[5]); c.px(24, 15, org[2])
    # Coin chute track from top-right
    c.line(26, 11, 23, 13, yel[5])
    # Crisp glass diagonal highlight
    c.line(17, 16, 20, 11, gls[5])
    c.px(18, 12, gls[6])

    # Gleaming Side/Front Hand-Crank Wheel & Red Handle Knob (x=28..30, y=12..18)
    c.vline(29, 12, 18, yel[4])
    c.px(28, 15, yel[3])
    c.px(30, 12, red[4]); c.px(30, 13, red[3])  # bright red crank knob!
    c.px(30, 18, yel[2])

    # Lower Mahogany & Brass Pedestal Cabinet (x=16..28, y=18..28)
    c.box(16, 18, 28, 28, wod[2], wod[0])
    c.hline(17, 27, 18, yel[4])  # middle brass belt molding
    # Pressed-penny coin dispense tray at (x=20..24, y=20..23)
    c.box(19, 20, 25, 24, wod[3], yel[3])
    c.rect(21, 21, 23, 22, stl[0])
    c.px(22, 22, org[4])         # shiny pressed copper souvenir penny sitting in tray!
    # Brass corner trim & plinth
    c.vline(17, 19, 26, yel[3])
    c.vline(27, 19, 26, yel[2])
    c.hline(16, 28, 27, yel[3])

    return c.save("mo2k-c14-penny-press-pk")


# ==============================================================================
# 10. mo2k-c14-carousel-horse (2x3 = 32x48, Class C)
#     Ornate white-and-gold painted vintage carousel horse figure mounted on a
#     twisted brass pole and circular red pedestal
# ==============================================================================
def gen_carousel_horse() -> Path:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]
    wod = R["wood"]

    # Elliptical ground shadow around circular pedestal
    c.ground_shadow(5, 43, 27, 46)

    # 1) CIRCULAR RED & GOLD PEDESTAL BASE (x=5..26, y=36..45)
    # Per view34-guide.png: cylinders/columns MUST have a true >=5px ellipse top cap!
    # Vertical curved cylinder side drum (y=39..44)
    for y in range(39, 45):
        for x in range(6, 26):
            # Rounded bottom contour of cylinder
            nx = (x - 15.5) / 10.2
            if abs(nx) <= 1.0:
                bot_y = 43.2 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y <= int(round(bot_y)):
                    is_bot_rim = y >= int(round(bot_y))
                    if x in (6, 25):
                        col = red[0]
                    elif is_bot_rim:
                        col = yel[4] if nx < 0 else yel[2]
                    else:
                        col = red[4] if nx < -0.35 else (red[3] if nx < 0.25 else (red[2] if nx < 0.7 else red[1]))
                    c.px(x, y, col)

    # 5px Tall 3/4 Elliptical Pedestal Top Cap (cx=15.5, cy=38.5, rx=10.0, ry=2.6 -> y=36..41)
    for y in range(36, 42):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.2
            ny = (y - 38.5) / 2.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.76:
                    col = yel[5] if ny < 0 else yel[3]  # gleaming gold outer rim
                elif d2 > 0.52:
                    col = red[4] if ny <= 0 else red[3]
                else:
                    col = red[3]
                c.px(x, y, col)
    # Brass pole socket collar on center of pedestal top (x=14..17, y=38..39)
    c.rect(14, 38, 17, 39, yel[4])
    c.px(14, 39, org[2]); c.px(17, 39, org[2])

    # 2) TWISTED BRASS CAROUSEL POLE (x=15..16, y=2..38)
    # Upper finial orb (y=2..5)
    c.rect(14, 2, 17, 4, yel[4])
    c.px(15, 1, yel[5]); c.px(16, 1, yel[4])
    c.px(15, 2, wht[6])
    c.hline(14, 17, 5, org[3])
    # Candy-twist spiral brass pole shaft (y=6..38)
    for y in range(6, 39):
        phase = y % 4
        if phase == 0:
            c.px(15, y, yel[5]); c.px(16, y, yel[3])
        elif phase == 1:
            c.px(15, y, yel[4]); c.px(16, y, org[3])
        elif phase == 2:
            c.px(15, y, org[3]); c.px(16, y, yel[4])
        else:
            c.px(15, y, yel[3]); c.px(16, y, yel[5])

    # 3) ORNATE VINTAGE WHITE & GOLD PRANCING CAROUSEL HORSE (x=3..28, y=10..35)
    # Far-side (back) foreleg & hindleg in cooler shaded white for 3/4 depth!
    c.line(10, 24, 8, 30, cwh[1])
    c.line(8, 30, 10, 32, cwh[1])
    c.px(10, 32, yel[3])  # gold hoof
    c.line(21, 24, 20, 31, cwh[1])
    c.px(20, 32, yel[2])

    # Flowing Sculpted Golden Tail on right (x=23..28, y=18..28)
    tail_pts = [
        (23, 19), (24, 18), (25, 18), (26, 19),
        (24, 19), (25, 19), (26, 20), (27, 20),
        (25, 20), (26, 21), (27, 21), (28, 22),
        (25, 21), (26, 22), (27, 23), (28, 23),
        (26, 23), (27, 24), (27, 25), (26, 25), (26, 26),
    ]
    for tx, ty in tail_pts:
        c.px(tx, ty, yel[5] if ty < 20 else (yel[4] if tx < 27 else org[3]))

    # Sculpted Pearl-White Horse Torso / Barrel & Hindquarters (x=9..23, y=17..25)
    for y in range(17, 26):
        for x in range(9, 24):
            nx = (x - 16.0) / 7.5
            ny = (y - 21.0) / 4.3
            if nx * nx + ny * ny <= 1.0:
                if ny > 0.55 or nx > 0.75:
                    col = cwh[2]
                elif ny < -0.3:
                    col = wht[6]
                else:
                    col = wht[5]
                c.px(x, y, col)
    # Outline underside & rump cleanly with material-tinted coolwhite[0] + brass pole belly collar
    c.hline(11, 21, 25, cwh[0])
    c.hline(14, 17, 26, yel[4])
    c.px(23, 20, cwh[0]); c.px(23, 21, cwh[0]); c.px(22, 24, cwh[0])

    # Proud Arched Horse Neck & Head facing left (x=4..13, y=10..21)
    # Neck polygon
    for y in range(13, 22):
        x_left = 7 + (y - 13) // 3
        x_right = 11 + (y - 13) // 2
        for x in range(x_left, x_right + 1):
            c.px(x, y, cwh[0] if x == x_left else (wht[6] if x <= x_left + 2 else wht[5]))
    # Perky ears at top of head (x=7..9, y=9..11)
    c.px(7, 10, cwh[0]); c.px(8, 9, wht[6]); c.px(9, 10, wht[5])
    # Sculpted horse head & muzzle (x=4..10, y=11..16)
    c.rect(6, 11, 10, 14, wht[6])
    c.rect(4, 13, 7, 16, wht[5])
    c.px(3, 14, cwh[2]); c.px(4, 16, cwh[1])  # nostril & chin shading
    c.hline(5, 9, 10, cwh[0])
    c.px(7, 12, wod[0])                       # expressive dark eye!

    # Flowing Sculpted Golden Mane along arched neck crest (x=9..14, y=10..18)
    mane_pts = [
        (9, 10), (10, 10), (10, 11), (11, 11), (11, 12), (12, 12),
        (11, 13), (12, 13), (13, 13), (12, 14), (13, 14), (14, 15),
        (12, 15), (13, 16), (14, 16), (13, 17),
    ]
    for mx, my in mane_pts:
        c.px(mx, my, yel[5] if (mx + my) % 2 == 0 else org[4])

    # Golden Bridle, Reins & Crimson Breastplate Rosette
    c.line(5, 14, 9, 12, yel[4])              # golden bridle
    c.line(6, 15, 13, 17, red[3])             # festive crimson rein
    c.hline(9, 13, 20, red[4])                # breastplate strap
    c.px(9, 20, yel[5])                       # golden chest medallion!

    # Ornate Royal-Blue & Crimson Jeweled Saddle Blanket (x=13..20, y=17..23)
    c.box(13, 17, 20, 23, red[3], yel[4])
    c.rect(14, 18, 19, 21, blu[3])
    c.px(15, 19, yel[5]); c.px(16, 19, tel[5])  # emerald & gold saddle jewel!
    c.vline(15, 22, 24, org[3])                 # stirrup strap + gold stirrup
    c.px(15, 24, yel[5])

    # Near-side Prancing Foreleg (raised joyfully on left: x=5..10, y=21..30)
    c.line(9, 22, 6, 26, wht[6])
    c.line(10, 23, 7, 26, cwh[2])
    c.line(6, 26, 7, 30, wht[5])
    c.px(5, 26, cwh[0]); c.px(6, 30, cwh[0])
    c.rect(7, 30, 8, 31, yel[4])  # gleaming gold front hoof!

    # Near-side Prancing Hindleg (extended on right: x=20..26, y=23..33)
    c.line(21, 23, 24, 28, wht[5])
    c.line(22, 23, 25, 28, cwh[2])
    c.line(24, 28, 25, 32, wht[5])
    c.rect(25, 32, 26, 33, yel[4])  # gleaming gold hind hoof!

    return c.save("mo2k-c14-carousel-horse")


# ==============================================================================
# Build 4x Labeled QA Sheet (preview_4x.png)
# ==============================================================================
ITEMS = [
    ("mo2k-c14-ticket-booth-pk", "3x3 (48x48) [A]", gen_ticket_booth_pk),
    ("mo2k-c14-balloon-cart-pk", "2x3 (32x48) [C]", gen_balloon_cart_pk),
    ("mo2k-c14-photo-cutout-pk", "2x3 (32x48) [B]", gen_photo_cutout_pk),
    ("mo2k-c14-zoo-sign-fence", "3x2 (48x32) [C]", gen_zoo_sign_fence),
    ("mo2k-c14-souvenir-cart-pk", "3x3 (48x48) [A]", gen_souvenir_cart_pk),
    ("mo2k-c14-ringtoss-booth", "3x3 (48x48) [A]", gen_ringtoss_booth),
    ("mo2k-c14-stroller-wagon-p", "3x2 (48x32) [C]", gen_stroller_wagon_p),
    ("mo2k-c14-bench-character", "3x3 (48x48) [C]", gen_bench_character),
    ("mo2k-c14-penny-press-pk", "2x2 (32x32) [A]", gen_penny_press_pk),
    ("mo2k-c14-carousel-horse", "2x3 (32x48) [C]", gen_carousel_horse),
]


def build_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 250
    header_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        "Modern Objects 2000 - c14_b09 (Theme Park / Amusement / Zoo / Photo Spot 10) @ 4x QA",
        fill=(235, 240, 250, 255),
    )

    for idx, (item_id, meta, sp_path) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 43, 56, 255),
            outline=(72, 82, 104, 255),
        )
        short_id = item_id.replace("mo2k-c14-", "")
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {short_id}", fill=(240, 244, 252, 255))
        draw.text((x0 + 12, y0 + 25), meta, fill=(164, 180, 208, 255))

        # Checkerboard stage
        st_x0, st_y0 = x0 + 16, y0 + 42
        st_w, st_h = cell_w - 32, cell_h - 56
        for cy in range(st_y0, st_y0 + st_h, 16):
            for cx in range(st_x0, st_x0 + st_w, 16):
                chk = ((cx - st_x0) // 16 + (cy - st_y0) // 16) % 2 == 0
                draw.rectangle(
                    [cx, cy, min(cx + 15, st_x0 + st_w - 1), min(cy + 15, st_y0 + st_h - 1)],
                    fill=(50, 56, 70, 255) if chk else (44, 49, 62, 255),
                )

        im = Image.open(sp_path).convert("RGBA")
        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = st_x0 + (st_w - im4.width) // 2
        py = st_y0 + (st_h - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        p = fn()
        generated.append((item_id, meta, p))
    preview = build_preview_4x(generated)
    print(f"Generated {len(generated)} sprites into {PIECES_DIR}")
    print(f"Wrote 4x QA sheet: {preview}")


if __name__ == "__main__":
    main()
