#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for modern_city-b25 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (strictly locked, pv=0, av=0, pure_black=0).
Craft rule: Zero shared box34/framed_rect templates; bespoke 3/4 geometry & silhouettes per item.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b25_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            v = h.lstrip("#")
            r, g, b = int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return (0, 0, 0, 0)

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

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def disc(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. mc-in-r13-jumbo-office-boardroom (80x64, 5x4)
#    스모크 유리 가운데 판을 둔 레이스트랙 호두나무 상판, 회의용 스피커폰, 노트북·가죽 폴더·커피잔
# ---------------------------------------------------------------------------
def draw_office_boardroom() -> None:
    c = Canvas(80, 64)
    cha = P["cha"]
    dw = P["darkwood"]
    soil = P["soil"]
    gl = P["glass"]
    st = P["steel"]
    nv = P["navy"]
    kr = P["kuro"]
    wh = P["white"]
    mp = P["maple"]
    og = P["orange"]
    gr = P["green"]
    ink = P["ink"]

    # Ground contact shadow underneath pedestals and executive chairs
    c.disc(40, 52, 34, 7, ink[0])
    c.disc(9, 43, 6, 4, ink[0])
    c.disc(70, 43, 6, 4, ink[0])
    for cx in (22, 40, 58):
        c.disc(cx, 58, 7, 3, ink[0])

    # Back-row 3 executive high-back leather chairs peeking behind racetrack table
    for cx in (23, 40, 57):
        # Outer dark leather silhouette
        c.fill(cx - 5, 5, cx + 5, 16, nv[0])
        c.hline(cx - 4, cx + 4, 4, nv[0])
        # Padded leather headrest & upper backrest
        c.fill(cx - 4, 5, cx + 4, 14, nv[2])
        c.hline(cx - 4, cx + 4, 5, nv[4])
        c.hline(cx - 3, cx + 3, 6, nv[3])
        # Chrome top accent bar
        c.hline(cx - 3, cx + 3, 4, st[5])
        # Cushion seam
        c.hline(cx - 4, cx + 4, 9, nv[1])
        c.hline(cx - 3, cx + 3, 10, nv[3])
        # Armrests peeking at sides
        c.fill(cx - 6, 12, cx - 5, 15, kr[2])
        c.set(cx - 6, 12, st[4])
        c.fill(cx + 5, 12, cx + 6, 15, kr[1])
        c.set(cx + 6, 12, st[3])

    # Left head-of-table executive chair (facing right, 3/4 view)
    c.fill(3, 21, 7, 36, nv[0])
    c.fill(4, 20, 6, 35, nv[2])
    c.vline(4, 21, 33, nv[4])
    c.vline(5, 21, 34, nv[3])
    c.fill(6, 29, 11, 35, nv[1])
    c.hline(6, 10, 29, nv[3])
    c.hline(5, 10, 32, kr[3])  # armrest
    c.vline(6, 36, 42, st[3])  # gas lift column
    c.hline(3, 9, 42, st[4])   # 5-star caster legs
    c.set(3, 43, kr[1])
    c.set(6, 43, kr[1])
    c.set(9, 43, kr[1])

    # Right head-of-table executive chair (facing left, 3/4 view)
    c.fill(72, 21, 76, 36, nv[0])
    c.fill(73, 20, 75, 35, nv[2])
    c.vline(74, 21, 33, nv[3])
    c.vline(75, 21, 34, nv[1])
    c.fill(68, 29, 73, 35, nv[1])
    c.hline(69, 73, 29, nv[3])
    c.hline(69, 74, 32, kr[2])
    c.vline(73, 36, 42, st[3])
    c.hline(70, 76, 42, st[4])
    c.set(70, 43, kr[1])
    c.set(73, 43, kr[1])
    c.set(76, 43, kr[1])

    # Architectural twin pedestal legs under table (visible before front chairs)
    for lx in (25, 54):
        # Brushed steel foot base plate (3/4 oval/plinth)
        c.fill(lx - 6, 51, lx + 6, 53, st[2])
        c.hline(lx - 5, lx + 5, 50, st[4])
        c.hline(lx - 6, lx + 6, 53, st[0])
        # Fluted walnut + steel column
        c.fill(lx - 4, 43, lx + 4, 51, dw[2])
        c.vline(lx - 3, 44, 50, cha[3])
        c.vline(lx - 2, 44, 50, cha[4])
        c.vline(lx, 44, 50, st[3])
        c.vline(lx + 3, 44, 50, dw[1])

    # Racetrack stadium walnut table helper: stadium half-width at y
    # Top plane: y = 14..41 (28px deep 3/4 top!), center cy = 27.5, ry = 14
    def stadium_span(y_val: float, shrink: float = 0.0) -> tuple[int, int] | None:
        ry = 13.8 - shrink
        dy = abs(y_val - 27.5)
        if dy > ry:
            return None
        cap = math.sqrt(max(0.0, ry * ry - dy * dy)) * 1.08
        x_left = int(round(23.0 - cap + shrink))
        x_right = int(round(56.0 + cap - shrink))
        return (x_left, x_right)

    # Front apron / table thickness (4px thick walnut bullnose + brass inlay strip)
    for y in range(26, 42):
        sp = stadium_span(y)
        if not sp:
            continue
        c.hline(sp[0], sp[1], y + 4, dw[0])
        c.hline(sp[0], sp[1], y + 3, dw[2])
        c.hline(sp[0] + 1, sp[1] - 1, y + 2, og[3])
        c.hline(sp[0], sp[1], y + 1, cha[2])

    # Racetrack top walnut surface (y = 14..41)
    for y in range(14, 42):
        sp = stadium_span(y)
        if not sp:
            continue
        x0, x1 = sp
        c.hline(x0, x1, y, dw[1])  # crisp continuous dark walnut outer contour
        if x1 - x0 >= 2:
            base = cha[5] if y < 22 else (cha[4] if y < 34 else cha[3])
            c.hline(x0 + 1, x1 - 1, y, base)

    # Wood grain planks & smooth inner bevel highlights on walnut top
    for y in range(15, 41):
        sp = stadium_span(y)
        if not sp:
            continue
        x0, x1 = sp
        if y == 15:
            c.hline(x0 + 2, x1 - 2, y, cha[6])
        if y == 40:
            c.hline(x0 + 2, x1 - 2, y, cha[5])  # crisp 1px front top-edge highlight
        if y % 3 == 0:
            for gx in range(x0 + 4, x1 - 4, 7):
                c.hline(gx, min(gx + 3, x1 - 3), y, cha[5] if y < 28 else cha[4])
        elif y % 4 == 1:
            for gx in range(x0 + 6, x1 - 5, 9):
                c.hline(gx, min(gx + 2, x1 - 3), y, soil[2])
        c.set(x0 + 1, y, cha[6] if y < 31 else cha[4])
        c.set(x1 - 1, y, dw[3])

    # Inset Racetrack Smoked-Glass Center Panel (x ~ 22..57, y = 23..32)
    for y in range(23, 33):
        dy = abs(y - 27.5)
        cap = int(round(math.sqrt(max(0.0, 5.0 * 5.0 - dy * dy)) * 1.1))
        gx0, gx1 = 26 - cap, 53 + cap
        # Brushed steel & dark walnut inlay bezel
        c.hline(gx0 - 1, gx1 + 1, y, st[2] if y > 27 else dw[1])
        gcol = gl[1] if y < 27 else (gl[2] if y < 30 else gl[0])
        c.hline(gx0, gx1, y, gcol)
        if y == 23:
            c.hline(gx0, gx1, y, st[1])
        if y == 32:
            c.hline(gx0, gx1, y, st[4])

    # Diagonal specular glass reflections across the smoked-glass insert
    for k in range(8):
        c.set(27 + k, 24 + (k // 2), gl[4])
        c.set(28 + k, 24 + (k // 2), gl[5])
        c.set(45 + k, 25 + (k // 2), gl[3])
        c.set(46 + k, 25 + (k // 2), gl[4])

    # Brushed steel AV connectivity box + conference speakerphone in center
    c.fill(31, 26, 34, 29, st[2])
    c.hline(31, 34, 26, st[4])
    # Star-shaped Polycom conference speakerphone (x=37..44, y=25..30)
    c.fill(38, 26, 43, 29, kr[1])
    c.hline(39, 42, 25, kr[3])
    c.hline(39, 42, 30, kr[0])
    c.set(37, 27, kr[2])
    c.set(44, 27, kr[2])
    c.fill(39, 27, 42, 28, st[4])  # speaker grille & LCD
    c.set(40, 26, gr[4])            # active green call LED
    c.set(49, 27, kr[2])            # satellite tabletop mic pod
    c.set(49, 28, gr[4])

    # Tabletop Props — Upper-left: open silver ultrabook + coffee mug
    # Laptop (x=19..26, y=16..21)
    c.fill(19, 16, 25, 19, kr[1])
    c.fill(20, 17, 24, 18, gl[5])   # glowing screen
    c.set(21, 17, wh[6])
    c.set(23, 18, og[4])            # slide chart accent
    c.fill(19, 20, 26, 21, st[5])   # aluminum keyboard deck
    c.hline(20, 25, 20, kr[2])
    # Coffee cup + saucer near upper-left
    c.fill(28, 18, 30, 20, wh[4])
    c.set(29, 18, dw[1])            # dark espresso
    c.set(29, 19, wh[6])

    # Upper-center & upper-right: burgundy leather folders + documents + pen
    c.fill(37, 16, 43, 20, mp[2])
    c.hline(37, 43, 16, mp[4])
    c.fill(38, 17, 41, 19, wh[5])   # white report sheet
    c.hline(39, 40, 18, st[3])
    c.vline(42, 17, 19, og[5])      # gold fountain pen

    c.fill(53, 17, 59, 21, mp[1])
    c.fill(54, 17, 58, 20, mp[3])
    c.fill(55, 18, 57, 19, wh[6])
    c.fill(61, 19, 63, 21, wh[5])   # second porcelain coffee cup
    c.set(62, 19, dw[1])

    # Lower-left: leather folder + briefing sheet + water glass
    c.fill(20, 34, 26, 38, mp[2])
    c.fill(21, 35, 25, 37, wh[5])
    c.hline(22, 24, 36, st[3])
    c.fill(28, 35, 29, 37, gl[5])   # glass tumbler
    c.set(28, 35, wh[6])

    # Lower-center: executive leather blotter + tablet
    c.fill(36, 34, 44, 38, dw[1])
    c.fill(37, 35, 43, 37, kr[2])
    c.fill(38, 35, 41, 37, gl[4])
    c.set(39, 36, wh[6])

    # Lower-right: sleek angled laptop + coffee cup
    c.fill(51, 34, 57, 38, st[4])
    c.fill(52, 35, 56, 37, st[5])
    c.hline(52, 56, 34, st[6])
    c.set(54, 36, wh[6])            # lid logo dot
    c.fill(47, 35, 49, 37, wh[5])   # coffee cup
    c.set(48, 35, dw[1])

    # Front-row 3 executive chairs (3/4 back view, tucked slightly over front apron)
    for cx in (22, 40, 58):
        # Seat cushion peeking under backrest
        c.fill(cx - 6, 46, cx + 6, 51, nv[1])
        # Backrest outer silhouette
        c.fill(cx - 5, 39, cx + 5, 52, nv[0])
        c.hline(cx - 4, cx + 4, 38, st[5])  # chrome top grab bar
        # Quilted navy leather back
        c.fill(cx - 4, 39, cx + 4, 51, nv[2])
        c.vline(cx - 4, 39, 50, nv[3])
        c.hline(cx - 4, cx + 4, 43, nv[1])
        c.hline(cx - 3, cx + 3, 44, nv[3])
        c.hline(cx - 4, cx + 4, 48, nv[1])
        # Chrome rear spine & pedestal base + 5 casters
        c.vline(cx, 44, 56, st[4])
        c.vline(cx + 1, 45, 56, st[2])
        c.hline(cx - 5, cx + 5, 56, st[4])
        c.hline(cx - 3, cx + 3, 55, st[3])
        for wx in (cx - 5, cx, cx + 5):
            c.fill(wx, 57, wx + 1, 58, kr[1])

    c.save("mc-in-r13-jumbo-office-boardroom")


# ---------------------------------------------------------------------------
# 2. mc-in-r13-jumbo-park-box-truck-e (80x64, 5x4)
#    파란 띠와 로고 흰 화물칸, 뒤 셔터, 짙은 앞유리 운전석, 복륜 뒷바퀴 (동향)
# ---------------------------------------------------------------------------
def draw_park_box_truck_e() -> None:
    c = Canvas(80, 64)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    bl = P["blue"]
    gl = P["glass"]
    kr = P["kuro"]
    og = P["orange"]
    rd = P["red"]
    ink = P["ink"]
    asp = P["asphalt"]

    # Ground asphalt shadow under full wheelbase
    c.fill(5, 55, 76, 60, ink[0])
    c.hline(7, 75, 54, asp[0])
    c.hline(8, 74, 61, ink[0])
    c.set(4, 57, ink[0])
    c.set(77, 57, ink[0])

    # ---- High-Cube Insulated Parcel Cargo Box (x=4..54, y=10..50) ----
    # Outer structural silhouette
    c.fill(4, 11, 54, 50, st[1])
    c.hline(5, 53, 10, st[2])

    # 3/4 Roof top plane (y=11..22, 12px deep!)
    c.fill(5, 11, 53, 21, wh[5])
    c.hline(5, 53, 11, wh[6])
    c.hline(5, 53, 20, cw[3])
    c.hline(5, 53, 21, st[4])  # aluminum upper roof rail
    c.hline(5, 54, 22, st[2])  # eave shadow line under roof rail
    # Transverse aluminum roof stiffening ribs
    for rx in range(9, 52, 6):
        c.vline(rx, 12, 20, cw[4])
        c.vline(rx + 1, 12, 20, wh[6])
    # Corner clearance marker lamps on roof rail
    c.fill(5, 11, 6, 12, rd[4])
    c.fill(52, 11, 53, 12, og[4])
    c.fill(5, 21, 6, 22, rd[4])
    c.fill(52, 21, 53, 22, og[5])

    # Aerodynamic Luton wind deflector nose cone above cab (x=54..63, y=12..22)
    c.hline(54, 58, 12, st[1])
    for dy in range(10):
        y = 13 + dy
        x_end = 58 + (dy * 5) // 9
        col = wh[6] if dy < 3 else (wh[5] if dy < 7 else bl[3])
        c.hline(54, x_end, y, col)
        c.set(x_end + 1, y, st[1])
    c.hline(54, 63, 22, st[2])

    # Left rear roll-up shutter recessed frame & hardware (x=3..7, y=22..50)
    c.fill(4, 23, 7, 49, cw[2])
    c.vline(4, 22, 49, st[1])
    for sy in range(25, 47, 3):
        c.hline(5, 7, sy, st[3])     # roll-up shutter slat ends
        c.hline(5, 7, sy + 1, cw[4])
    # Rear shutter pull handle, latch bar, dock bumpers & tail lights
    c.fill(3, 38, 4, 40, st[4])      # latch handle
    c.fill(4, 44, 5, 46, rd[4])      # red brake lamp
    c.set(4, 43, og[4])              # amber turn signal
    c.set(4, 47, wh[6])              # reverse light
    c.fill(2, 49, 5, 51, kr[1])      # heavy rubber dock bumper + rear step
    c.hline(3, 6, 52, st[3])

    # Main Cargo Box Side Wall (x=8..53, y=23..49)
    for y in range(23, 50):
        base = wh[6] if y < 29 else (wh[5] if y < 42 else cw[3])
        c.hline(8, 53, y, base)
    # Vertical composite panel seams
    for sx in (15, 23, 31, 39, 47):
        c.vline(sx, 23, 48, cw[3])

    # Express Parcel Blue Livery Stripe & Wing/Chevron Logo (y=31..39)
    c.fill(8, 32, 53, 37, bl[3])
    c.hline(8, 53, 31, bl[4])
    c.hline(8, 53, 38, bl[1])
    c.hline(8, 53, 39, gl[5])        # cyan-silver accent pinstripe
    # Crisp Stylized Winged Parcel Emblem + Asymmetric Express Lettering (`EX` + wing bars)
    for k in range(4):
        c.set(11 + k, 33 + k, og[5])
        c.set(12 + k, 33 + k, og[4])
        c.set(14 + k, 36 - k, og[5])
    # Asymmetric pixel logotype "EX-POST" style glyphs (not uniform OOOO!)
    logo_rows = [
        "###.#.#.###.###",
        "#....#..#.#.#..",
        "##...#..###.###",
        "###.#.#.#.....#",
    ]
    for ry, row in enumerate(logo_rows):
        for rx, ch in enumerate(row):
            if ch == "#":
                c.set(20 + rx, 33 + ry, wh[6])

    # Side curb-access cargo door (x=41..49, y=26..47) with stainless latch
    c.hline(41, 49, 26, st[3])
    c.hline(41, 49, 47, st[3])
    c.vline(41, 26, 47, st[3])
    c.vline(49, 26, 47, st[3])
    c.fill(43, 39, 44, 41, st[4])    # recessed paddle latch
    c.set(43, 40, kr[1])

    # Bottom extruded aluminum rub-rail + orange side marker LEDs
    c.fill(5, 48, 54, 50, st[4])
    c.hline(5, 54, 50, st[1])
    for mx in (9, 29, 51):
        c.set(mx, 49, og[4])

    # ---- East-Facing Forward-Control Cab (x=55..76, y=22..52) ----
    # Gap seam between box and tilting cab
    c.vline(54, 22, 51, kr[0])

    # Cab silhouette & 3/4 roof (y=22..28)
    c.fill(55, 23, 68, 28, wh[5])
    c.hline(56, 67, 22, wh[6])
    c.vline(55, 23, 51, st[2])
    # Sloped front windshield + A-pillar (y=24..37, x=67..75)
    for dy in range(14):
        y = 24 + dy
        x_front = 68 + (dy * 7) // 13
        c.hline(55, x_front, y, wh[5] if dy < 4 else wh[4])
        # Dark tinted laminated windshield band on right front slope
        if dy >= 2:
            wx0 = max(67, x_front - 4)
            c.hline(wx0, x_front, y, gl[1] if dy % 3 else gl[3])
            c.set(x_front, y, kr[1])
            if 4 <= dy <= 10:
                c.set(x_front - 1, y, gl[5])  # crisp windshield sky reflection!

    # Lower cab nose & doors (y=38..51, x=55..76)
    c.fill(55, 38, 75, 50, wh[5])
    c.fill(55, 44, 75, 50, cw[3])
    c.vline(76, 39, 48, kr[1])

    # Side Driver Door Window (x=58..67, y=28..37, stepped lower front sill!)
    c.fill(58, 28, 67, 36, kr[1])
    c.fill(63, 35, 68, 38, kr[1])
    c.fill(59, 29, 66, 35, gl[1])
    c.fill(64, 35, 67, 37, gl[1])
    # Diagonal specular glass sheen on driver window
    for k in range(5):
        c.set(60 + k, 34 - k, gl[4])
        c.set(61 + k, 34 - k, gl[5])
        c.set(63 + min(k, 3), 35 - min(k, 3), gl[3])

    # Protruding west-coast side mirror arm & mirror housing
    c.hline(68, 71, 29, kr[1])
    c.fill(70, 30, 72, 35, kr[1])
    c.vline(71, 31, 34, kr[3])
    c.vline(69, 36, 37, kr[1])

    # Cab blue stripe continuation, door seam, grab handle, turn lamp & headlight
    c.fill(56, 39, 73, 41, bl[3])
    c.hline(56, 73, 39, bl[4])
    c.vline(57, 27, 49, cw[2])
    c.vline(68, 38, 49, cw[2])
    c.hline(59, 61, 42, kr[1])       # door handle
    c.fill(69, 43, 71, 44, og[4])    # side repeater turn signal
    # Stacked vertical LED/halogen headlamp on east nose
    c.fill(74, 41, 75, 46, wh[6])
    c.fill(74, 42, 75, 44, gl[6])
    c.set(74, 46, og[5])
    # Heavy front dark bumper & step pocket
    c.fill(71, 48, 77, 52, kr[1])
    c.hline(72, 76, 48, kr[3])
    c.fill(58, 49, 61, 51, kr[1])    # cab entry step

    # ---- Undercarriage: Chassis, Side Guard Bars, Fuel Tank & Wheels ----
    c.fill(8, 51, 14, 53, kr[1])     # rear mudflap & tail underrun bar
    c.fill(30, 51, 53, 54, kr[1])
    # Aluminum side underrun cyclist-guard rails + diesel tank
    c.hline(31, 43, 51, st[4])
    c.hline(31, 43, 53, st[3])
    c.fill(45, 51, 52, 54, kr[3])    # fuel tank cylinder
    c.hline(45, 52, 51, st[4])

    # Rear Dual-Wheel Axle (`복륜 뒷바퀴`, cx=22, cy=53, rx=6.5, ry=6)
    c.disc(22, 53, 7.2, 6.5, ink[0])     # wheelhouse arch cutout
    c.disc(22, 53.5, 6.0, 5.6, kr[1])    # heavy rubber tire
    c.disc(22, 53.5, 4.8, 4.5, kr[2])    # tire sidewall highlight
    c.disc(22, 53.5, 3.6, 3.4, st[2])    # deep-dish dual-wheel steel drum
    c.disc(22, 53.5, 2.7, 2.5, st[5])    # dual-wheel ventilation ring
    # Lug nut ring & protruding dual-axle hub center
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        c.set(22 + dx, 53 + dy, kr[1])
    c.fill(21, 53, 23, 54, st[3])
    c.set(22, 53, st[6])

    # Front Steer Wheel (cx=65, cy=53.5)
    c.disc(65, 53, 6.8, 6.3, ink[0])
    c.disc(65, 53.5, 5.6, 5.4, kr[1])
    c.disc(65, 53.5, 4.5, 4.3, kr[2])
    c.disc(65, 53.5, 3.3, 3.1, st[4])
    c.disc(65, 53.5, 2.1, 2.0, st[6])
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        c.set(65 + dx, 53 + dy, st[2])
    c.set(65, 53, kr[2])

    c.save("mc-in-r13-jumbo-park-box-truck-e")


# ---------------------------------------------------------------------------
# 3. mc-in-r13-jumbo-station-ticket-office (80x80, 5x5)
#    녹색 지붕과 매표소 간판, 역무원 셋이 앉은 매표 창구 셋, 요금표, 양 끝 터치스크린 발매기
# ---------------------------------------------------------------------------
def draw_station_ticket_office() -> None:
    c = Canvas(80, 80)
    gr = P["green"]
    fo = P["foliage"]
    st = P["steel"]
    co = P["concrete"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    nv = P["navy"]
    kr = P["kuro"]
    og = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    aka = P["aka"]
    cha = P["cha"]
    ink = P["ink"]

    # Ground contact shadow across booth + stepped side ticket kiosks
    c.fill(2, 74, 77, 77, ink[0])
    c.fill(13, 72, 66, 75, ink[0])

    # ---- Center Ticket Booth Upper Canopy & 3/4 Green Roof (x=11..68, y=5..28) ----
    c.fill(11, 6, 68, 28, gr[0])
    c.hline(12, 67, 5, gr[0])
    # 3/4 Emerald Standing-Seam Canopy Roof Deck (y=6..16, 11px deep!)
    for y in range(6, 17):
        col = gr[3] if y < 9 else (gr[2] if y < 14 else fo[3])
        c.hline(12, 67, y, col)
    c.hline(12, 67, 6, gr[4])
    # Standing-seam roof ribs
    for rx in range(16, 65, 6):
        c.vline(rx, 7, 15, fo[2])
        c.vline(rx + 1, 7, 15, gr[4])
    # Low-profile roof HVAC unit & conduit on top deck
    c.fill(34, 8, 45, 13, st[2])
    c.fill(35, 8, 44, 11, st[4])
    c.hline(35, 44, 8, st[5])
    for vx in range(36, 44, 2):
        c.vline(vx, 9, 10, st[1])
    # Roof front bullnose trim
    c.hline(11, 68, 17, st[5])
    c.hline(11, 68, 18, gr[0])

    # ---- Illuminated Fascia Signboard (`매표소` + Ticket Emblem, y=19..29) ----
    c.fill(12, 19, 67, 29, gr[1])
    c.fill(14, 20, 65, 28, gr[2])
    c.hline(14, 65, 20, gr[4])
    c.hline(14, 65, 28, fo[1])
    # Left railway ticket/seat pictogram badge (x=16..24, y=21..27)
    c.fill(16, 21, 24, 27, wh[6])
    c.set(16, 24, gr[2])  # ticket punch notch left
    c.set(24, 24, gr[2])  # ticket punch notch right
    c.fill(18, 22, 22, 26, gr[3])
    c.hline(19, 21, 23, wh[6])
    c.hline(19, 21, 25, og[5])

    # Crisp 7px-tall Hangul sign `매 표 소` centered (x=29..52, y=21..27)
    def glyph_px(ox: int, oy: int, rows: list[str], fg: tuple[int, int, int, int], sh: tuple[int, int, int, int]) -> None:
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "#":
                    c.set(ox + rx + 1, oy + ry + 1, sh)
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "#":
                    c.set(ox + rx, oy + ry, fg)

    # '매' (7x7)
    glyph_px(28, 21, [
        "###.#.#",
        "#.#.#.#",
        "#.#.###",
        "###.#.#",
        "....#.#",
        "....#.#",
        "....#.#",
    ], wh[6], gr[0])
    # '표' (7x7)
    glyph_px(37, 21, [
        ".#####.",
        "..#.#..",
        "..#.#..",
        ".#####.",
        "..#.#..",
        "#######",
        ".......",
    ], wh[6], gr[0])
    # '소' (7x7)
    glyph_px(46, 21, [
        "...#...",
        "..#.#..",
        ".#...#.",
        "#.....#",
        "...#...",
        "#######",
        ".......",
    ], wh[6], gr[0])

    # Right English/LED sub-indicator ("TICKETS" bar + green open dot)
    c.fill(55, 22, 63, 26, fo[1])
    c.hline(56, 61, 23, gr[5])
    c.hline(56, 60, 25, og[4])
    c.set(62, 24, gr[5])

    # ---- Booth Main Wall & Illuminated Route/Fare Map (`요금표`, y=30..37) ----
    c.fill(14, 30, 65, 54, st[2])
    c.fill(16, 31, 63, 37, kr[1])
    c.fill(17, 32, 62, 36, wh[5])  # backlit route & fare chart
    # Colored metro/rail network lines & fare columns on board
    c.hline(19, 44, 33, gr[3])
    c.hline(22, 46, 35, bl[3])
    c.vline(28, 32, 36, og[4])
    c.vline(37, 32, 36, rd[3])
    for sx in (22, 28, 34, 41):
        c.set(sx, 33, wh[6])
        c.set(sx + 2, 35, wh[6])
    # Right side of overhead board: tabular fare matrix (`요금표`)
    c.fill(48, 32, 61, 36, cw[4])
    c.hline(48, 61, 32, bl[2])
    for fx in range(50, 61, 3):
        c.vline(fx, 33, 36, st[4])
    c.hline(49, 60, 34, st[3])

    # ---- Three Teller Windows with Three Seated Station Attendants (y=38..54) ----
    window_xs = [(17, 30), (33, 46), (49, 62)]
    for idx, (wx0, wx1) in enumerate(window_xs):
        # Aluminum mullion frame
        c.fill(wx0 - 1, 38, wx1 + 1, 54, st[4])
        c.vline(wx0 - 1, 38, 54, st[5])
        # LED window number badge above window
        c.fill(wx0 + 5, 38, wx0 + 8, 40, kr[0])
        c.set(wx0 + 6 + (idx % 2), 39, og[5])

        # Warm interior office backdrop behind glass
        c.fill(wx0, 41, wx1, 53, gl[1])
        c.hline(wx0, wx1, 41, gl[0])
        # Back office shelving/board hint
        c.hline(wx0 + 1, wx1 - 1, 43, gl[2])

        # Station attendant seated inside (cap + face + uniform + monitor)
        ax = (wx0 + wx1) // 2 + (0 if idx != 1 else -1)
        # Railway peaked cap (navy + gold stripe)
        c.hline(ax - 2, ax + 2, 43, nv[2])
        c.hline(ax - 2, ax + 2, 44, nv[1])
        c.hline(ax - 2, ax + 2, 45, og[4])  # gold cap ribbon
        # Warm pixel face
        c.fill(ax - 1, 46, ax + 1, 48, aka[6])
        c.set(ax + 1, 47, aka[5])
        # Navy railway uniform shoulders + crisp white shirt V-collar & red/green tie
        c.fill(ax - 3, 49, ax + 3, 52, nv[2])
        c.vline(ax, 49, 51, wh[6])
        c.set(ax, 51, gr[4] if idx == 1 else rd[3])
        # POS desktop monitor edge inside booth
        if idx != 2:
            c.fill(wx1 - 3, 49, wx1 - 1, 52, kr[2])
        else:
            c.fill(wx0 + 1, 49, wx0 + 3, 52, kr[2])

        # Circular glass talk-grille & curved cash/ticket pass-through slot
        c.set(wx0 + 2, 46, st[5])
        c.set(wx0 + 2, 47, st[3])
        c.hline(wx0 + 4, wx1 - 4, 53, kr[0])
        # Diagonal glass reflection streak
        c.set(wx1 - 3, 43, gl[5])
        c.set(wx1 - 2, 42, gl[5])
        c.set(wx1 - 4, 44, gl[4])

    # ---- Protruding 3/4 Counter Shelf & Booth Front Apron (y=54..73) ----
    # 5px deep polished stone service counter top (y=54..58)
    c.fill(13, 54, 66, 58, cw[4])
    c.hline(13, 66, 54, wh[6])
    c.hline(13, 66, 58, wh[6])  # crisp front counter edge
    c.hline(13, 66, 59, st[2])  # counter lip thickness
    c.hline(14, 65, 60, ink[0]) # under-counter overhang shadow
    # Green cash mats on counter in front of each window
    for wx0, wx1 in window_xs:
        c.fill(wx0 + 3, 55, wx1 - 3, 57, gr[3])
        c.hline(wx0 + 3, wx1 - 3, 55, gr[4])

    # Booth paneled lower front wall (y=61..73)
    c.fill(14, 61, 65, 71, co[4])
    c.fill(14, 65, 65, 67, gr[2])  # JR emerald stripe along counter apron
    c.hline(14, 65, 65, gr[3])
    for px in (14, 31, 48, 65):
        c.vline(px, 61, 71, st[2])
    # Recessed dark stainless kickplate
    c.fill(15, 72, 64, 73, kr[1])

    # ---- Flanking Touchscreen Ticket Vending Machines (`양 끝 터치스크린 발매기`) ----
    # Left kiosk: x=2..13, Right kiosk: x=66..77, y=26..74 (stepped forward!)
    for kx0, kx1 in ((2, 13), (66, 77)):
        # Outer steel kiosk cabinet
        c.fill(kx0, 27, kx1, 74, st[1])
        c.hline(kx0 + 1, kx1 - 1, 26, st[2])
        # 3/4 Kiosk top cap (y=27..33, 7px deep!)
        c.fill(kx0 + 1, 27, kx1 - 1, 32, st[4])
        c.hline(kx0 + 1, kx1 - 1, 27, st[6])
        c.hline(kx0 + 1, kx1 - 1, 33, gr[3])  # illuminated green kiosk header
        c.hline(kx0 + 1, kx1 - 1, 34, gr[4])

        # Recessed hood & glowing angled touchscreen (y=36..47)
        c.fill(kx0 + 1, 35, kx1 - 1, 56, st[3])
        c.fill(kx0 + 2, 36, kx1 - 2, 46, kr[0])
        c.fill(kx0 + 3, 37, kx1 - 3, 45, gl[4])
        c.hline(kx0 + 3, kx1 - 3, 37, gl[6])
        # Touchscreen UI buttons
        c.fill(kx0 + 3, 39, kx0 + 5, 41, wh[6])
        c.fill(kx0 + 6, 39, kx0 + 8, 41, og[4])
        c.fill(kx0 + 3, 43, kx0 + 8, 44, gr[4])

        # IC card reader pad, coin/bill slots & ticket dispenser mouth (y=48..55)
        c.fill(kx0 + 2, 48, kx0 + 5, 50, gr[4])  # glowing green IC tap pad
        c.fill(kx0 + 7, 48, kx0 + 9, 49, kr[1])  # bill acceptor
        c.set(kx0 + 8, 51, og[4])                # coin slot
        c.hline(kx0 + 3, kx1 - 3, 53, kr[0])     # ticket dispense tray
        c.set(kx0 + 5, 53, wh[6])                # dispensed ticket stub!

        # Lower locked vault door & stainless base (y=57..74)
        c.fill(kx0 + 1, 57, kx1 - 1, 72, st[2])
        c.vline(kx0 + 1, 35, 72, st[4])
        c.fill(kx0 + 3, 59, kx1 - 3, 70, st[3])
        c.set(kx1 - 3, 64, st[5])                # key lock cylinder
        c.fill(kx0 + 1, 73, kx1 - 1, 74, kr[1])

    c.save("mc-in-r13-jumbo-station-ticket-office")


# ---------------------------------------------------------------------------
# 4. mc-in-r13-jumbo-sento-mural (96x32, 6x2)
#    타일 줄눈 위에 그린 후지산, 소나무 해안, 말려 오르는 파도와 붉은 해
# ---------------------------------------------------------------------------
def draw_sento_mural() -> None:
    c = Canvas(96, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    ti = P["tile"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    mp = P["maple"]
    rd = P["red"]
    aka = P["aka"]
    pk = P["pink"]
    fo = P["foliage"]
    gr = P["green"]
    cha = P["cha"]
    st = P["stone"]
    ink = P["ink"]

    # Architectural bathhouse ceramic frame: 3/4 top coping & bottom wash-wall dado ledge
    c.fill(2, 2, 93, 30, ti[1])
    # 3/4 Ceramic crown coping (y=2..5, 4px top plane + highlight edge)
    c.fill(3, 2, 92, 4, cw[4])
    c.hline(3, 92, 2, wh[6])
    c.hline(3, 92, 4, wh[5])
    c.hline(2, 93, 5, ti[3])
    for tx in range(10, 90, 8):
        c.vline(tx, 2, 4, cw[2])

    # Side ceramic border pilasters (x=2..4 and x=91..93)
    c.fill(2, 5, 4, 26, cw[3])
    c.vline(3, 5, 26, cw[4])
    c.fill(91, 5, 93, 26, cw[2])
    c.vline(92, 5, 26, cw[3])

    # ---- Mural Canvas (x=5..90, y=6..25) ----
    # Serene bathhouse ceramic sky-blue glaze so Mt. Fuji's white snowcap pops with high contrast!
    for y in range(6, 19):
        sky = gl[5] if y < 10 else (gl[6] if y < 15 else cw[4])
        c.hline(5, 90, y, sky)
    # Calm bay horizon base (y=19..25)
    for y in range(19, 26):
        wcol = gl[4] if y < 21 else (bl[3] if y < 24 else bl[2])
        c.hline(5, 90, y, wcol)

    # Crimson sun (`붉은 해`, cx=72, cy=11) with warm pink-coral ceramic aura
    c.disc(72, 11, 5.5, 5.0, pk[5])
    c.disc(72, 11, 4.1, 3.9, mp[4])
    c.disc(71.5, 10.5, 2.8, 2.6, rd[3])
    c.disc(71, 10, 1.4, 1.4, mp[5])
    # Shimmering red-coral sun reflection path on bay water (x=69..75, y=19..24)
    for y in range(19, 25):
        w_half = max(1, 3 - (y - 19) // 2)
        c.hline(72 - w_half, 72 + w_half, y, pk[4] if y % 2 == 0 else rd[4])

    # Distant mist clouds flanking Mt. Fuji
    for cx0, cx1, cy in ((11, 24, 9), (26, 36, 11), (80, 89, 9)):
        c.hline(cx0, cx1, cy, wh[6])
        c.hline(cx0 + 2, cx1 - 2, cy - 1, wh[5])

    # ---- Subtle Glazed Ceramic Tile Grout Grid (`타일 줄눈 위에 그린`) on background sky/water ----
    sky_grout_map = {
        gl[5]: gl[4],
        gl[6]: cw[3],
        cw[4]: cw[3],
        gl[4]: gl[3],
        bl[3]: bl[2],
    }
    for gx in range(11, 90, 8):
        for y in range(6, 26):
            cur = c.get(gx, y)
            if cur in sky_grout_map:
                c.set(gx, y, sky_grout_map[cur])
    for gy in (12, 18):
        for x in range(5, 91):
            cur = c.get(x, gy)
            if cur in sky_grout_map:
                c.set(x, gy, sky_grout_map[cur])

    # ---- Majestic Mt. Fuji (`후지산`, unobstructed center-right cone x=29..71, y=7..20) ----
    for y in range(7, 21):
        dy = y - 7
        spread_l = int(round(2.5 + dy * 1.05 + (dy * dy) * 0.04))
        spread_r = int(round(2.5 + dy * 1.05 + (dy * dy) * 0.038))
        x0 = max(26, 49 - spread_l)
        x1 = min(72, 50 + spread_r)
        for x in range(x0, x1 + 1):
            # Crisp 3-prong jagged snowcap down to y=12..14
            prong = 2 if abs(x - 49) <= 2 or abs(x - 44) <= 1 or abs(x - 55) <= 1 else 0
            snow_limit = 11 + prong
            if y <= snow_limit:
                col = wh[6] if x <= 50 else cw[4]
                if y == 7 or x == x0:
                    col = wh[6]
            else:
                if x < 47:
                    col = bl[4] if (x + y) % 6 == 0 else bl[3]
                elif x < 53:
                    col = bl[2]
                else:
                    col = nv[2] if y > 15 else bl[2]
            c.set(x, y, col)
        # Subtle dark ridge contour on mountain silhouette so snowcap pops against sky
        c.set(x0, y, bl[3] if y <= 11 else bl[2])
        c.set(x1, y, nv[2])
    # Foothill mist band at Fuji's base (y=20)
    c.hline(31, 68, 20, cw[4])

    # ---- Dynamic Curling Hokusai Waves (`말려 오르는 파도`, framing foreground & left of Fuji!) ----
    # Great curling wave rising on left-center (x=17..39, crest y=13..25) — claws curl toward Fuji!
    for x in range(17, 39):
        t = (x - 17) / 21.0
        crest_y = int(round(23 - 9.0 * math.sin(t * math.pi * 0.82)))
        for y in range(crest_y, 26):
            col = bl[1] if y > crest_y + 4 else (bl[2] if y > crest_y + 2 else gl[3])
            if (x + y) % 3 == 0 and y > crest_y + 2:
                col = tl[2]
            c.set(x, y, col)
        c.set(x, crest_y, wh[6])
        c.set(x, crest_y + 1, gl[6] if x % 2 else wh[5])
    # Iconic curling white foam claws arcing right toward Mt. Fuji (x=32..41, y=13..17)
    for px_x, px_y, col in (
        (33, 13, wh[6]), (34, 13, wh[6]), (35, 13, wh[6]), (36, 14, wh[6]),
        (37, 14, wh[5]), (38, 15, wh[6]), (39, 16, gl[6]), (36, 16, wh[6]),
        (40, 14, wh[6]), (41, 15, wh[5]), (37, 17, wh[6]),
    ):
        c.set(px_x, px_y, col)

    # Low foreground rolling wave crests across bay (y=21..25, keeping Fuji's cone 100% clear!)
    for x in range(36, 67):
        t = (x - 36) / 30.0
        cy = int(round(24 - 2.4 * abs(math.sin(t * math.pi * 2.0))))
        for y in range(cy, 26):
            c.set(x, y, bl[2] if y < 25 else bl[1])
        c.set(x, cy, wh[6])

    # ---- Pine Coastline Headlands (`소나무 해안`, Left x=5..22 & Right x=76..90) ----
    # Left rocky pine headland
    c.fill(5, 21, 20, 25, st[2])
    c.fill(5, 20, 16, 22, aka[6])  # sandy/rocky shore shelf
    c.hline(15, 22, 24, wh[6])     # surf foam breaking against rocks
    # Gnarled Japanese coastal black pines on left shore
    c.vline(10, 14, 21, cha[2])
    c.vline(11, 15, 21, cha[4])
    c.set(12, 16, cha[3])
    c.vline(16, 17, 21, cha[2])
    for cx, cy, rx, ry, c_dark, c_mid, c_hi in (
        (10, 12, 4.5, 2.5, fo[1], fo[3], gr[4]),
        (14, 14, 4.0, 2.2, fo[1], fo[4], gr[4]),
        (7, 15, 2.8, 2.0, fo[0], fo[2], fo[4]),
        (17, 16, 3.2, 1.8, fo[1], fo[3], gr[3]),
    ):
        c.disc(cx, cy, rx, ry, c_dark)
        c.disc(cx - 0.5, cy - 0.5, rx - 0.8, ry - 0.5, c_mid)
        c.hline(int(cx - rx + 1), int(cx), int(cy - 1), c_hi)

    # Right pine peninsula framing the red sun & bay
    c.fill(78, 21, 90, 25, st[2])
    c.fill(80, 20, 90, 22, st[4])
    c.hline(75, 81, 24, wh[6])
    c.vline(84, 15, 21, cha[2])
    c.vline(85, 16, 21, cha[4])
    c.set(83, 17, cha[3])
    for cx, cy, rx, ry, c_dark, c_mid, c_hi in (
        (84, 13, 4.5, 2.4, fo[1], fo[3], gr[4]),
        (80, 16, 3.4, 2.0, fo[1], fo[3], gr[3]),
        (88, 15, 2.8, 2.0, fo[0], fo[2], fo[4]),
    ):
        c.disc(cx, cy, rx, ry, c_dark)
        c.disc(cx - 0.5, cy - 0.4, rx - 0.8, ry - 0.5, c_mid)
        c.hline(int(cx - rx + 1), int(cx), int(cy - 1), c_hi)

    # Remove duplicate post-pass grout lines (already drawn subtly onto sky/water behind Fuji & pines!)
    # ---- Bottom 3/4 Protruding Tile Dado Ledge & Wall Shadow (y=26..30) ----
    c.hline(2, 93, 26, wh[6])      # top bevel of tiled soap/wash rail
    c.hline(2, 93, 27, cw[4])      # 3/4 shelf top
    c.hline(2, 93, 28, ti[4])      # front tile face
    c.hline(2, 93, 29, ti[2])
    for tx in range(8, 92, 6):
        c.vline(tx, 27, 29, ti[3])
    c.hline(3, 92, 30, ink[0])     # crisp contact shadow under wall mural ledge

    c.save("mc-in-r13-jumbo-sento-mural")


# ---------------------------------------------------------------------------
# 5. mc-in-r13-jumbo-school-stage-board (96x64, 6x4)
#    참나무 틀 3폭 녹색 칠판(도식·필기), 분필 홈, 앞 단 코와 가운데 교탁을 둔 참나무 강단
# ---------------------------------------------------------------------------
def draw_school_stage_board() -> None:
    c = Canvas(96, 64)
    cha = P["cha"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    md = P["midori"]
    fo = P["foliage"]
    st = P["steel"]
    wh = P["white"]
    og = P["orange"]
    pk = P["pink"]
    gl = P["glass"]
    bl = P["blue"]
    kr = P["kuro"]
    aka = P["aka"]
    ink = P["ink"]

    # Ground contact shadow underneath stepped dais & side steps
    c.fill(4, 58, 91, 60, ink[0])
    c.hline(11, 84, 61, ink[0])

    # ---- Panoramic 3-Panel Oak-Framed Green Chalkboard (x=6..89, y=3..31) ----
    # Outer oak cabinet frame with 3/4 top rim thickness (y=3..5)
    c.fill(6, 4, 89, 30, dw[1])
    c.hline(7, 88, 3, cha[6])   # 3/4 top oak molding plane
    c.hline(6, 89, 4, cha[5])
    c.hline(6, 89, 5, cha[3])   # overhang shadow above slate
    c.fill(6, 5, 7, 29, cha[4])
    c.fill(88, 5, 89, 29, cha[3])

    # Three dark slate-green board panels divided by oak mullions at x=33..34 and x=61..62
    panels = [(8, 32), (35, 60), (63, 87)]
    for px0, px1 in panels:
        for y in range(6, 29):
            col = md[2] if y < 14 else (md[1] if y > 22 else fo[1])
            c.hline(px0, px1, y, col)
        # Soft erased chalk dust patches
        c.fill(px0 + 4, 9, px0 + 11, 13, md[2])
        c.fill(px0 + 12, 16, px1 - 4, 20, md[2])
        # Inner bevel shadow under oak top frame
        c.hline(px0, px1, 6, md[0])
    # Vertical oak dividers
    for mx in (33, 61):
        c.vline(mx, 5, 29, cha[4])
        c.vline(mx + 1, 5, 29, dw[2])

    # Left panel chalk geometric diagram (triangle + circle + equations)
    # Right triangle (x=11..19, y=9..17)
    c.vline(11, 9, 17, wh[5])
    c.hline(11, 19, 17, wh[5])
    for k in range(9):
        c.set(11 + k, 9 + k, og[5])  # yellow hypotenuse
    # Inscribed/adjacent chalk circle & formula lines
    c.disc(25, 13, 3.2, 3.2, pk[4])
    c.disc(25, 13, 2.0, 2.0, md[2])
    c.hline(11, 22, 20, wh[5])
    c.hline(11, 28, 22, wh[4])
    c.hline(14, 25, 24, gl[6])

    # Center panel chalk title & bullet notes (visible around lectern top!)
    c.hline(38, 57, 9, wh[6])
    c.hline(38, 57, 11, og[5])       # yellow chalk underline
    c.hline(38, 46, 14, wh[5])
    c.hline(49, 57, 14, wh[5])
    c.hline(38, 44, 17, gl[6])
    c.hline(51, 58, 17, wh[4])
    c.hline(37, 40, 20, pk[4])
    c.hline(55, 58, 20, wh[4])

    # Right panel coordinate graph & curve + bullet lines
    c.vline(66, 9, 21, wh[5])        # Y axis
    c.hline(66, 84, 21, wh[5])       # X axis
    for dx in range(1, 17):
        gy = 19 - int(round(8 * math.sin(dx / 16.0 * math.pi * 0.9)))
        c.set(66 + dx, gy, gl[6])    # blue chalk sine/parabola curve
        if dx % 4 == 0:
            c.set(66 + dx, gy, og[5])
    c.hline(68, 83, 24, wh[4])
    c.hline(68, 79, 26, wh[5])

    # Protruding Chalk Tray / Ledge (`분필 홈`, x=5..90, y=29..31) + Wall Wainscoting Base (y=32..34)
    c.hline(5, 90, 29, st[5])        # aluminum/oak chalk lip
    c.hline(5, 90, 30, cha[5])
    c.hline(5, 90, 31, dw[2])
    # Solid oak wall wainscoting connecting chalkboard down to the raised stage (no transparent gap!)
    c.fill(7, 32, 88, 34, dw[1])
    c.hline(8, 87, 33, cha[2])
    # Chalk sticks & blue felt chalkboard erasers resting in tray
    c.hline(15, 17, 28, wh[6])
    c.hline(20, 21, 28, og[5])
    c.fill(26, 27, 29, 28, bl[3])    # chalkboard eraser
    c.hline(26, 29, 28, wh[5])
    c.hline(68, 70, 28, pk[4])
    c.fill(74, 27, 77, 28, bl[3])
    c.hline(74, 77, 28, wh[5])

    # ---- Raised 3/4 Oak Lecture Dais / Stage (`참나무 강단`, y=34..59) ----
    # Flanking 2-step side stairs (Left x=4..12, Right x=83..91) -> non-boxy stepped silhouette!
    # Left steps
    c.fill(4, 42, 12, 58, dw[1])
    c.fill(5, 38, 12, 43, cha[4])    # upper side step top
    c.hline(5, 12, 38, cha[6])
    c.hline(5, 12, 43, cha[7])       # step nosing
    c.fill(5, 44, 12, 47, cha[2])    # riser
    c.fill(4, 48, 12, 52, cha[4])    # lower side step top
    c.hline(4, 12, 52, cha[7])       # lower step nosing
    c.fill(4, 53, 12, 57, cha[2])

    # Right steps
    c.fill(83, 42, 91, 58, dw[1])
    c.fill(83, 38, 90, 43, cha[4])
    c.hline(83, 90, 38, cha[6])
    c.hline(83, 90, 43, cha[7])
    c.fill(83, 44, 90, 47, cha[2])
    c.fill(83, 48, 91, 52, cha[4])
    c.hline(83, 91, 52, cha[7])
    c.fill(83, 53, 91, 57, cha[2])

    # Main Center Stage Platform (x=12..83, top plane y=34..49 = 16px deep 3/4 oak floor!)
    c.fill(12, 34, 83, 59, dw[0])
    for y in range(34, 50):
        plank_tone = cha[5] if (y // 3) % 2 == 0 else fw[4]
        if y < 37:
            plank_tone = cha[4]
        c.hline(13, 82, y, plank_tone)
        if y % 3 == 0:
            c.hline(13, 82, y, cha[3])  # horizontal tongue-and-groove plank seams
    # Staggered vertical oak floorboard joints
    for row_idx, y0 in enumerate(range(35, 49, 3)):
        offset = (row_idx * 11) % 17
        for jx in range(16 + offset, 81, 17):
            c.vline(jx, y0, min(y0 + 1, 49), cha[3])

    # Prominent Front Stair/Stage Bullnose (`앞 단 코`, y=50..51) + Overhang Shadow + Paneled Riser
    c.hline(12, 83, 50, cha[7])      # bright lit oak bullnose edge!
    c.hline(12, 83, 51, cha[5])
    c.hline(12, 83, 52, dw[1])       # 1px under-nosing overhang shadow
    c.fill(13, 53, 82, 58, cha[2])   # vertical front oak apron
    for rx0, rx1 in ((15, 34), (38, 57), (61, 80)):
        c.fill(rx0, 54, rx1, 57, cha[3])
        c.hline(rx0, rx1, 54, dw[2])
        c.hline(rx0, rx1, 57, cha[4])

    # ---- Center Oak Lectern / Podium (`가운데 교탁`, x=40..55, y=22..48) ----
    # Ground shadow cast by podium onto oak stage deck
    c.fill(40, 46, 57, 48, cha[2])
    c.fill(41, 47, 56, 48, dw[2])

    # Podium 3/4 sloped reading top (x=40..55, y=23..32) — matching view34-pairs RIGHT lectern!
    c.fill(40, 23, 55, 33, dw[1])
    c.fill(41, 24, 54, 31, cha[5])
    c.hline(41, 54, 23, cha[6])
    # Open lecture binder / pages on sloped top
    c.fill(43, 25, 47, 29, wh[6])
    c.fill(48, 25, 52, 29, wh[5])
    c.vline(48, 25, 29, st[3])       # binder spine
    c.hline(44, 46, 26, st[3])
    c.hline(44, 46, 28, st[3])
    c.hline(49, 51, 26, st[3])
    c.hline(49, 51, 28, og[4])
    # Gooseneck podium microphone rising on right corner of lectern
    c.vline(53, 20, 24, kr[1])
    c.set(52, 19, kr[2])
    c.set(51, 19, kr[3])             # mic capsule
    # Thick book-stop lip & front upper fascia of lectern (y=31..34)
    c.hline(40, 55, 31, cha[7])
    c.hline(40, 55, 32, cha[4])
    c.hline(41, 54, 33, dw[1])

    # Recessed oak pedestal body of lectern (x=42..53, y=34..45)
    c.fill(42, 34, 53, 45, dw[1])
    c.fill(43, 34, 52, 44, cha[3])
    c.vline(43, 34, 44, cha[5])
    # Recessed decorative front crest panel on podium
    c.fill(45, 36, 50, 42, cha[4])
    c.hline(45, 50, 36, dw[2])
    c.fill(47, 38, 48, 39, og[4])    # small brass school emblem

    # Stepped lectern plinth base resting on the oak stage (x=41..54, y=45..47)
    c.fill(41, 45, 54, 47, dw[1])
    c.hline(41, 54, 45, cha[6])
    c.hline(42, 53, 46, cha[4])

    c.save("mc-in-r13-jumbo-school-stage-board")


# ---------------------------------------------------------------------------
# 6. mc-in-r13-jumbo-sento-grand-bath (96x80, 6x5)
#    히노키 테두리와 판자 앞면, 파란 모자이크 타일 바닥, 물속 계단 자리, 나무 물꼭지, 칸막이 너머 열탕, 피어오르는 김
# ---------------------------------------------------------------------------
def draw_sento_grand_bath() -> None:
    c = Canvas(96, 80)
    cha = P["cha"]
    aka = P["aka"]
    dw = P["darkwood"]
    soil = P["soil"]
    ti = P["tile"]
    gl = P["glass"]
    bl = P["blue"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["stone"]
    rd = P["red"]
    og = P["orange"]
    ink = P["ink"]

    # Ground contact shadow & wet stone drainage apron at base
    c.fill(4, 75, 91, 78, ink[0])
    c.fill(5, 72, 90, 75, st[1])
    c.hline(5, 90, 73, st[2])
    for gx in range(8, 89, 4):
        c.set(gx, 74, ink[0])        # drainage grate slots

    # ---- Main Hinoki Cypress Bath Structure (x=4..91, y=10..72) ----
    # Stepped silhouette: raised wooden spout tower at back-left (x=25..36, y=3..18)
    # and slightly stepped hot-bath wing on right (x=61..91, y=8..72) for dynamic form!
    c.fill(4, 11, 61, 72, dw[1])
    c.fill(61, 9, 91, 72, dw[1])

    # ---- 3/4 Hinoki Cypress Outer Coping Rim (`히노키 테두리`) ----
    # Back coping rim: main warm bath y=11..17 (7px deep), right hot bath y=9..16 (8px deep)
    c.fill(5, 11, 61, 17, cha[6])
    c.hline(5, 61, 11, cha[7])
    c.hline(5, 61, 14, cha[5])       # timber joinery line
    c.hline(12, 58, 17, cha[4])      # wet inner rim bevel

    c.fill(61, 9, 90, 16, cha[6])
    c.hline(61, 90, 9, cha[7])
    c.hline(61, 90, 13, cha[5])
    c.hline(64, 83, 16, cha[4])

    # Left outer hinoki rim (x=5..11, y=11..58)
    c.fill(5, 11, 11, 58, cha[6])
    c.vline(5, 11, 58, cha[7])
    c.vline(8, 13, 56, cha[5])
    c.vline(11, 17, 51, cha[4])
    # Mitered corner diagonal joinery lines
    for k in range(6):
        c.set(5 + k, 11 + k, cha[4])
        c.set(5 + k, 58 - k, cha[4])

    # Right outer hinoki rim (x=84..90, y=9..58)
    c.fill(84, 9, 90, 58, cha[6])
    c.vline(84, 16, 51, cha[4])
    c.vline(87, 11, 56, cha[5])
    c.vline(90, 9, 58, cha[4])
    for k in range(6):
        c.set(90 - k, 9 + k, cha[4])
        c.set(90 - k, 58 - k, cha[4])

    # Center Interior Partition Wall (`칸막이`, x=58..63, y=11..52) separating Warm & Hot baths
    c.fill(58, 11, 63, 52, cha[6])
    c.vline(58, 17, 51, cha[4])
    c.vline(60, 12, 51, cha[7])
    c.vline(63, 16, 51, cha[4])
    # Red "熱湯" (Hot Bath) temperature badge mounted on back coping of right compartment
    c.fill(74, 10, 79, 14, rd[2])
    c.fill(75, 11, 78, 13, rd[4])
    c.set(76, 12, wh[6])
    c.set(77, 12, og[5])

    # Small stacked hinoki wash bucket / folded white bath towel on wide left corner coping
    c.disc(8, 36, 3.2, 2.5, cha[3])
    c.disc(8, 34.5, 3.0, 2.2, cha[7])
    c.hline(6, 10, 35, og[3])        # copper hoop on hinoki oke bucket
    c.disc(8, 34, 2.0, 1.2, cha[4])

    # ---- Left Main Warm Bath (`온탕`, x=12..57, y=18..51) ----
    # 3/4 North inner tiled wall above & at waterline (y=18..23)
    c.fill(12, 18, 57, 21, ti[4])
    c.hline(12, 57, 18, ti[2])       # shadow under hinoki inner lip
    for tx in range(14, 57, 4):
        c.vline(tx, 19, 21, ti[3])
    c.hline(12, 57, 22, wh[5])       # shimmering waterline meniscus

    # Blue Mosaic Tile Floor (`파란 모자이크 타일 바닥`, x=12..57, y=23..51)
    for y in range(23, 52):
        for x in range(12, 58):
            # 2x2 pixel ceramic mosaic tiles seen through clear turquoise bathwater
            mx = (x // 2) % 2
            my = (y // 2) % 2
            if y < 27:
                col = gl[3] if (mx ^ my) else bl[3]
            else:
                col = gl[4] if (mx ^ my) else tl[3]
            # Subtle water depth shading near right partition & north wall
            if x > 53 or y < 25:
                col = bl[3] if (mx ^ my) else gl[3]
            c.set(x, y, col)

    # Submerged 2-Step Tile Bench / Stair (`물속 계단 자리`, along left/back x=12..24, y=23..47)
    # Upper shallow step (x=12..18, y=23..47)
    for y in range(23, 48):
        for x in range(12, 18):
            col = gl[6] if ((x // 2) ^ (y // 2)) % 2 == 0 else tl[4]
            c.set(x, y, col)
        c.set(18, y, wh[5])          # bright submerged step nosing highlight
        c.set(19, y, bl[3])          # step drop riser shadow
    # Second deeper submerged step (x=20..24, y=23..45)
    for y in range(23, 46):
        for x in range(20, 24):
            col = gl[5] if ((x // 2) ^ (y // 2)) % 2 == 0 else tl[4]
            c.set(x, y, col)
        c.set(24, y, gl[6])
        c.set(25, y, bl[3])
    c.hline(12, 24, 46, bl[3])

    # ---- Raised Hinoki Wooden Water Spout (`나무 물꼭지`, x=27..37, y=4..26) ----
    # Square hinoki pillar box rising behind back coping
    c.fill(27, 4, 37, 15, dw[1])
    c.fill(28, 4, 36, 8, cha[7])     # 3/4 top lid of wooden spout tower
    c.fill(29, 5, 35, 7, cha[5])
    c.fill(28, 9, 36, 14, cha[5])    # front timber face
    c.vline(28, 9, 14, cha[6])
    # Protruding open timber trough chute (`y=13..19`, `x=30..34`)
    c.fill(29, 13, 35, 19, dw[2])
    c.vline(29, 13, 18, cha[6])
    c.vline(35, 13, 18, cha[4])
    c.fill(30, 14, 34, 19, gl[5])    # water rushing inside chute
    c.vline(31, 14, 19, wh[6])
    # Foaming waterfall plunging into main bath (y=19..27) + concentric ripple rings!
    c.fill(30, 19, 34, 25, gl[6])
    c.vline(31, 19, 25, wh[6])
    c.vline(33, 20, 24, wh[6])
    c.hline(28, 36, 25, wh[6])       # splash foam crown
    c.hline(29, 35, 26, wh[5])
    c.hline(26, 38, 28, gl[6])       # outer ripple ring 1
    c.hline(24, 40, 31, gl[5])       # outer ripple ring 2
    c.hline(35, 48, 37, gl[6])       # gentle water surface shimmer
    c.hline(28, 41, 44, gl[6])

    # ---- Right Compartment: Hot Bath (`칸막이 너머 열탕`, x=64..83, y=17..51) ----
    # North inner tiled wall (y=17..21)
    c.fill(64, 17, 83, 20, ti[3])
    c.hline(64, 83, 17, ti[1])
    for tx in range(66, 83, 4):
        c.vline(tx, 18, 20, ti[2])
    c.hline(64, 83, 21, wh[6])       # hot steaming waterline

    # Deeper cobalt-sapphire hot mosaic water + bubbling hydro-jets
    for y in range(22, 52):
        for x in range(64, 84):
            mx = (x // 2) % 2
            my = (y // 2) % 2
            col = bl[4] if (mx ^ my) else gl[4]
            if y < 26 or x < 66:
                col = bl[3] if (mx ^ my) else bl[2]
            c.set(x, y, col)
    # Vigorous hot-bath bubble clusters & surface ripples
    for bx, by in ((70, 27), (76, 31), (72, 38), (78, 43), (69, 45)):
        c.fill(bx, by, bx + 2, by + 1, gl[6])
        c.set(bx + 1, by, wh[6])
        c.set(bx - 1, by + 1, wh[5])

    # ---- Front 3/4 Hinoki Coping Bench (`y=52..58`) & Plank Front Apron (`판자 앞면`, `y=59..72`) ----
    c.fill(5, 52, 90, 58, cha[6])
    c.hline(11, 84, 52, cha[5])      # inner wet edge
    c.hline(5, 90, 55, cha[5])       # timber plank joint along wide front rim
    c.hline(5, 90, 58, cha[7])       # crisp 1px front rim highlight!
    for jx in (24, 43, 61, 76):
        c.vline(jx, 52, 58, cha[4])

    # 2px dark eave shadow under overhanging hinoki rim (y=59..60)
    c.hline(5, 90, 59, dw[1])
    c.hline(6, 89, 60, cha[2])

    # Vertical & framed hinoki plank front apron (`판자 앞면`, y=61..72)
    for x in range(6, 90):
        plank_idx = (x - 6) // 5
        if (x - 6) % 5 == 0:
            c.vline(x, 61, 71, cha[2])  # vertical cedar/hinoki board groove
        else:
            pcol = cha[5] if plank_idx % 2 == 0 else cha[4]
            c.vline(x, 61, 70, pcol)
            c.set(x, 61, cha[3])
            c.set(x, 71, soil[2])    # damp lower timber tone near wet stone floor
    # Horizontal timber tie-rail across front apron
    c.hline(6, 89, 66, cha[3])
    c.hline(6, 89, 67, cha[6])

    # ---- Crisp Opaque Pixel Steam Plumes (`피어오르는 김`, alpha=255 ONLY!) ----
    # Plump, organic 2-3px pixel steam cloudlets rising from hot & warm baths (like pilot-8-jp stockpot!)
    steam_puffs = [
        # Vigorous hot-bath steam plumes (right compartment)
        (69, 25, 2), (68, 22, 2), (70, 19, 1), (69, 16, 1),
        (78, 34, 2), (77, 31, 2), (79, 28, 1),
        (75, 22, 2), (76, 19, 2), (75, 16, 1),
        # Gentle warm-bath & waterfall spout steam wisps (left compartment)
        (33, 22, 2), (32, 19, 1),
        (44, 32, 2), (43, 29, 1), (45, 26, 1),
        (22, 37, 2), (21, 34, 1),
    ]
    for sx, sy, sz in steam_puffs:
        if sz == 2:
            c.hline(sx - 1, sx + 1, sy, cw[4])
            c.hline(sx - 1, sx, sy - 1, wh[6])
            c.set(sx + 1, sy - 1, cw[4])
            c.set(sx, sy - 2, wh[6])
        else:
            c.set(sx, sy, cw[4])
            c.set(sx, sy - 1, wh[6])
            c.set(sx + 1, sy - 1, cw[4])

    c.save("mc-in-r13-jumbo-sento-grand-bath")


# ---------------------------------------------------------------------------
# Helper for clustered foliage mounds (used differently with bespoke layouts
# for azaleas, autumn ginkgo, and zelkova — zero lollipop smooth spheres!)
# ---------------------------------------------------------------------------
def paint_leaf_cluster(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ramp7: list[tuple[int, int, int, int]],
    seed: int,
) -> None:
    """Sculpt an irregular serrated foliage lobe using 7 value steps & 2-3px leaf tufts."""
    x0, x1 = int(cx - rx - 2), int(cx + rx + 2)
    y0, y1 = int(cy - ry - 2), int(cy + ry + 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - cy) / max(ry, 0.5)
            # Serrated organic leaf-tuft edge perturbation
            ang_hash = ((x * 13 + y * 29 + seed * 17) % 11) - 5
            dist2 = dx * dx + dy * dy + ang_hash * 0.032
            if dist2 > 1.02:
                continue
            # Outermost bottom/right silhouette border gets darkest leaf shade
            if dist2 > 0.80 and (dx + dy > 0.15):
                c.set(x, y, ramp7[0])
                continue
            # Directional upper-left sunlight (-dx - dy) + 2px clustered leaf texture
            tuft = (((x // 2) * 7 + (y // 2) * 13 + seed) % 5) - 2
            light = (-dx * 0.62 - dy * 0.72) + tuft * 0.11
            if light > 0.52:
                idx = 6
            elif light > 0.26:
                idx = 5
            elif light > 0.02:
                idx = 4
            elif light > -0.24:
                idx = 3
            elif light > -0.52:
                idx = 2
            else:
                idx = 1
            c.set(x, y, ramp7[idx])


# ---------------------------------------------------------------------------
# 7. mc-prop-azalea-a (32x32, 2x2)
#    철쭉 덤불(꽃) — 잎 덩이 수관(좌상 빛, 명암 7단)·짧은 줄기·땅 그림자
# ---------------------------------------------------------------------------
def draw_azalea_a() -> None:
    c = Canvas(32, 32)
    fo = P["foliage"]
    gr = P["green"]
    pk = P["pink"]
    rd = P["red"]
    cha = P["cha"]
    dw = P["darkwood"]
    ink = P["ink"]
    kr = P["kuro"]

    # Jagged 2-tone opaque ground contact shadow (y=24..30)
    c.disc(16, 27, 12.0, 3.2, ink[0])
    c.disc(16, 26.5, 9.5, 2.3, kr[1])
    for sx in range(5, 28, 2):
        c.set(sx, 29 if sx % 4 == 1 else 28, ink[0])

    # Short gnarled woody azalea stems peeking beneath dense foliage skirt (y=22..27)
    for sx, dx in ((11, -1), (15, 0), (16, 0), (20, 1)):
        c.vline(sx, 22, 27, dw[1])
        c.vline(sx + dx, 23, 27, cha[3] if sx <= 15 else cha[2])

    # 7-step deep azalea green ramp
    leaf_ramp = [fo[0], fo[1], fo[2], fo[3], gr[3], fo[5], gr[5]]

    # Multi-lobed low spreading garden shrub silhouette (back/lower mounds -> upper/front mounds)
    lobes = [
        (9.5, 19.0, 6.8, 5.8, 1),
        (22.5, 19.5, 6.8, 5.8, 2),
        (16.0, 20.5, 7.8, 5.6, 3),
        (8.5, 13.5, 6.2, 5.5, 4),
        (22.0, 13.8, 6.2, 5.5, 5),
        (15.5, 11.0, 7.2, 6.2, 6),
        (13.5, 15.5, 6.5, 5.4, 7),
    ]
    for cx, cy, rx, ry, sd in lobes:
        paint_leaf_cluster(c, cx, cy, rx, ry, leaf_ramp, sd)

    # Deep inter-lobe crevices so individual leaf cushions read distinctly
    for px_x, px_y in ((13, 18), (14, 19), (19, 17), (20, 18), (11, 14), (18, 12), (17, 13)):
        c.set(px_x, px_y, fo[1])
        c.set(px_x + 1, px_y + 1, fo[0])

    # Natural clustered Azalea Blossom Bouquets (organic 2-3 flower clusters + buds, zero grid polka-dots!)
    blossoms = [
        # Upper-left sunlit crown bouquets
        (8, 10, True), (10, 9, True), (14, 7, True), (16, 8, True),
        (6, 15, True), (8, 16, True), (13, 12, True), (15, 13, True),
        (19, 10, True), (11, 19, True),
        # Mid & lower-right shaded crimson-magenta clusters
        (21, 13, False), (23, 15, False), (17, 17, True), (19, 18, False),
        (13, 21, False), (23, 20, False), (25, 19, False),
    ]
    for bx, by, sunlit in blossoms:
        if sunlit:
            c.set(bx, by, rd[1])          # deep flower throat stamen
            c.set(bx - 1, by, pk[5])      # sunlit upper-left petals
            c.set(bx, by - 1, pk[5])
            c.set(bx - 1, by - 1, pk[4])
            c.set(bx + 1, by, pk[3])
            c.set(bx, by + 1, rd[4])
        else:
            c.set(bx, by, rd[0])
            c.set(bx - 1, by, pk[3])
            c.set(bx, by - 1, rd[4])
            c.set(bx + 1, by, rd[2])
            c.set(bx, by + 1, pk[1])
    # Tiny unopened pink flower buds near leaf tips
    for ux, uy in ((11, 6), (5, 12), (18, 7), (25, 12), (9, 22), (17, 22)):
        c.set(ux, uy, pk[4] if ux < 18 else rd[3])

    c.save("mc-prop-azalea-a")


# ---------------------------------------------------------------------------
# 8. mc-prop-azalea-b (32x32, 2x2)
#    철쭉 덤불(잎) — 잎 덩이 수관(좌상 빛, 명암 7단)·짧은 줄기·땅 그림자
# ---------------------------------------------------------------------------
def draw_azalea_b() -> None:
    c = Canvas(32, 32)
    fo = P["foliage"]
    gr = P["green"]
    lw = P["lawn"]
    cha = P["cha"]
    dw = P["darkwood"]
    ink = P["ink"]
    kr = P["kuro"]

    # Distinct asymmetric double-dome garden shrub silhouette (different from azalea-a!)
    c.disc(15.5, 27, 12.2, 3.1, ink[0])
    c.disc(15.5, 26.5, 9.6, 2.2, kr[1])
    for sx in range(4, 28, 3):
        c.set(sx, 29, ink[0])

    # Branched woody stems visible under lower skirt (y=22..27)
    for sx, lean in ((10, 1), (14, 0), (18, 0), (21, -1)):
        c.vline(sx, 23, 27, dw[1])
        c.set(sx + lean, 24, cha[3])
        c.set(sx + lean, 25, cha[2])

    # 7-step lush evergreen azalea foliage ramp
    leaf_ramp = [fo[0], fo[1], fo[2], lw[2], fo[4], gr[4], gr[5]]

    # Asymmetric multi-cushion evergreen azalea mounds (taller left-center dome + lower right wing)
    lobes = [
        (22.5, 19.5, 6.8, 5.5, 11),
        (9.0, 19.5, 6.6, 5.5, 12),
        (15.5, 20.8, 7.5, 5.2, 13),
        (21.5, 14.2, 6.0, 5.4, 14),
        (8.8, 13.0, 6.2, 5.8, 15),
        (14.0, 10.2, 6.8, 6.0, 16),
        (16.8, 15.2, 6.4, 5.4, 17),
    ]
    for cx, cy, rx, ry, sd in lobes:
        paint_leaf_cluster(c, cx, cy, rx, ry, leaf_ramp, sd)

    # Sculpt crisp leaf-pocket valleys & sun-kissed young spring leaf tips (fo[6] / gr[5])
    valleys = [(12, 16), (13, 17), (18, 18), (19, 19), (17, 12), (18, 13), (10, 20)]
    for vx, vy in valleys:
        c.set(vx, vy, fo[1])
        c.set(vx + 1, vy + 1, fo[0])
        c.set(vx - 1, vy - 1, lw[4])

    # Crisp 2-3px young leaf highlights on upper-left crowns
    for hx, hy in ((10, 7), (11, 7), (13, 6), (7, 10), (8, 10), (14, 12), (15, 12), (19, 10)):
        c.set(hx, hy, fo[6])
        c.set(hx + 1, hy, gr[5])

    c.save("mc-prop-azalea-b")


# ---------------------------------------------------------------------------
# 9. mc-prop-ginkgo-big-a (48x64, 3x4)
#    은행나무 가로수(가을, 큰 수관) — 잎 덩이 수관(좌상 빛, 명암 7단)·짧은 줄기·땅 그림자
# ---------------------------------------------------------------------------
def draw_ginkgo_big_a() -> None:
    c = Canvas(48, 64)
    og = P["orange"]
    cha = P["cha"]
    aka = P["aka"]
    dw = P["darkwood"]
    soil = P["soil"]
    ink = P["ink"]
    kr = P["kuro"]

    # Crisp 2-tone jagged ground shadow centered in bottom row (matching mc-c-city-tree-keyaki!)
    c.disc(24, 57.5, 13.5, 4.2, ink[0])
    c.disc(24, 57.2, 11.2, 3.1, kr[1])
    for sx in range(11, 38, 2):
        c.set(sx, 61 if sx % 4 == 1 else 60, ink[0])
        c.set(sx, 53 if sx % 4 == 3 else 54, ink[0])
    # Scattered tiny fallen golden ginkgo leaves on shadow!
    for lx, ly, lcol in ((15, 58, og[4]), (19, 60, og[5]), (29, 59, og[4]), (32, 57, cha[6]), (17, 56, og[3])):
        c.set(lx, ly, lcol)

    # Sturdy Ginkgo Trunk centered in bottom-middle tile (x=20..27, y=38..59)
    # Flared root buttress (y=52..59)
    for y in range(38, 60):
        flare = max(0, (y - 51) // 2)
        x0, x1 = 21 - flare, 26 + flare
        c.hline(x0, x1, y, dw[1])
        c.hline(x0 + 1, x1 - 1, y, soil[2])
        # Upper-left lit furrowed ginkgo bark
        c.set(x0 + 1, y, cha[5] if y % 3 else soil[4])
        c.set(x0 + 2, y, soil[3] if y % 4 else cha[4])
        if y % 4 == 2:
            c.set(24, y, dw[2])  # vertical bark fissure
    # Upward main scaffold branches disappearing into golden boughs
    for k in range(7):
        c.fill(20 - k, 40 - k, 21 - k, 41 - k, dw[1])
        c.set(20 - k, 40 - k, soil[3])
        c.fill(26 + k, 41 - k, 27 + k, 42 - k, dw[1])

    # 7-step Luminous Autumn Golden Ginkgo Ramp (zero gray! Pure rich gold->amber->umber->deep bark)
    ginkgo_ramp = [
        dw[1],   # 0: darkest silhouette outline (#1e161e)
        og[0],   # 1: deep under-bough crevice (#4a2028)
        og[1],   # 2: shaded russet-gold (#783420)
        og[2],   # 3: rich amber-ochre (#a85420)
        og[3],   # 4: golden ginkgo mid-tone (#d07a2c)
        og[4],   # 5: bright sunlit gold (#e8a448)
        og[5],   # 6: blazing top-left yellow-gold (#f6cc7c)
    ]

    # Iconic Ginkgo Flame / Tiered Fan-Bough Crown Architecture (distinct from broom-shaped keyaki!)
    # Back/lower spreading boughs first, then mid-tier ascending fan lobes, then spire crown
    boughs = [
        # Lower skirt boughs (y ~ 31..39)
        (11.5, 33.5, 8.2, 6.2, 21),
        (36.5, 34.0, 8.2, 6.2, 22),
        (24.0, 36.0, 9.0, 6.4, 23),
        # Broad mid-lower fan tiers (y ~ 23..31)
        (9.5, 24.5, 7.8, 6.5, 24),
        (38.0, 25.0, 7.8, 6.5, 25),
        (18.0, 27.0, 8.5, 6.8, 26),
        (30.5, 27.5, 8.5, 6.8, 27),
        # Upper-mid ascending ginkgo boughs (y ~ 15..22)
        (13.5, 16.5, 7.5, 6.4, 28),
        (34.0, 17.5, 7.4, 6.3, 29),
        (24.0, 19.5, 8.6, 6.8, 30),
        # Tall conical/flame apex crown (y ~ 4..14)
        (23.5, 9.5, 7.8, 7.2, 31),
        (18.5, 12.5, 6.2, 5.5, 32),
    ]
    for cx, cy, rx, ry, sd in boughs:
        paint_leaf_cluster(c, cx, cy, rx, ry, ginkgo_ramp, sd)

    # Carve characteristic deep V-shadow branch pockets & peeking dark twigs inside the golden crown
    pockets = [
        (17, 22), (18, 23), (19, 24),
        (29, 21), (30, 22), (28, 23),
        (21, 31), (22, 32), (27, 32), (28, 33),
        (14, 29), (15, 30), (33, 29), (34, 30),
        (24, 14), (25, 15),
    ]
    for px_x, px_y in pockets:
        c.set(px_x, px_y, og[1])
        c.set(px_x + 1, px_y + 1, og[0])
        c.set(px_x - 1, px_y - 1, og[4])

    # Extra pale cream-gold (`cha[7]`) fan-leaf highlights along top-left sunward ridges
    for hx, hy in (
        (19, 4), (20, 4), (22, 3), (15, 9), (16, 9),
        (10, 13), (11, 13), (6, 21), (7, 21), (15, 17),
        (21, 16), (22, 16), (8, 29), (18, 24),
    ):
        c.set(hx, hy, cha[7])
        c.set(hx + 1, hy, og[5])

    c.save("mc-prop-ginkgo-big-a")


# ---------------------------------------------------------------------------
# 10. mc-prop-keyaki-a (48x64, 3x4)
#     느티나무 가로수(큰 수관) — 잎 덩이 수관(좌상 빛, 명암 7단)·짧은 줄기·땅 그림자
# ---------------------------------------------------------------------------
def draw_keyaki_a() -> None:
    c = Canvas(48, 64)
    fo = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    lw = P["lawn"]
    cha = P["cha"]
    soil = P["soil"]
    dw = P["darkwood"]
    ink = P["ink"]
    kr = P["kuro"]

    # Crisp 2-tone pixelated ground shadow matching mc-c-city-tree-keyaki.png
    c.disc(24, 57.5, 14.2, 4.3, ink[0])
    c.disc(24, 57.2, 11.8, 3.2, kr[1])
    for sx in range(10, 39, 2):
        c.set(sx, 61 if sx % 4 == 0 else 60, ink[0])
        c.set(sx, 53 if sx % 4 == 2 else 54, ink[0])

    # Signature Zelkova (`느티나무`) Trunk with Smooth Mottled Bark & Broom-Forked Crown Base
    for y in range(39, 60):
        flare = max(0, (y - 51) // 2)
        x0, x1 = 21 - flare, 26 + flare
        c.hline(x0, x1, y, dw[1])
        c.hline(x0 + 1, x1 - 1, y, soil[2])
        c.set(x0 + 1, y, cha[5])
        c.set(x0 + 2, y, soil[3])
        # Horizontal lenticel bark speckles characteristic of Japanese zelkova (keyaki)
        if y % 5 == 1:
            c.set(23, y, dw[2])
            c.set(24, y + 2, cha[4])

    # Radiating broom-like scaffold limbs (`빗자루형 수관 분지`)
    for k in range(8):
        c.fill(21 - k, 40 - k, 22 - k, 41 - k, dw[1])
        c.set(21 - k, 40 - k, soil[3])
        c.fill(25 + k, 40 - k, 26 + k, 41 - k, dw[1])

    # 7-step Lush Zelkova Emerald Canopy Ramp
    keyaki_ramp = [
        fo[0],   # 0: deep dark outline (#0c2027)
        fo[1],   # 1: deep interior valley (#0c3431)
        gr[1],   # 2: shaded underside foliage (#164838)
        fo[3],   # 3: rich emerald leaf mass (#0c6b52)
        lw[3],   # 4: mid-lit zelkova green (#278e67)
        gr[4],   # 5: sunlit leaf cluster (#68bc74)
        gr[5],   # 6: bright sun-crest highlight (#a0dca0)
    ]

    # Broad vase/umbrella-spreading multi-crown zelkova canopy (x=2..45, y=2..43)
    crowns = [
        # Wide lower billowing peripheral crowns
        (9.5, 31.5, 8.2, 6.8, 41),
        (38.0, 32.0, 8.2, 6.8, 42),
        (23.5, 35.5, 8.6, 6.2, 43),
        # Broad spreading mid-canopy crowns (widest span of the vase!)
        (8.8, 21.0, 8.0, 7.2, 44),
        (38.5, 21.5, 8.0, 7.0, 45),
        (17.5, 25.5, 8.8, 7.0, 46),
        (30.5, 26.0, 8.6, 7.0, 47),
        # Upper-left, upper-right, and high central crown dome (like mc-c-city-tree-keyaki.png!)
        (13.5, 13.5, 8.2, 6.8, 48),
        (34.5, 14.5, 8.2, 6.8, 49),
        (24.0, 8.8, 7.6, 6.8, 50),
        (23.5, 18.5, 8.4, 6.6, 51),
    ]
    for cx, cy, rx, ry, sd in crowns:
        paint_leaf_cluster(c, cx, cy, rx, ry, keyaki_ramp, sd)

    # Deep V-shaped inter-crown branch valleys (matching mc-c-city-tree-keyaki's crisp lobe separation!)
    valleys = [
        (18, 13), (19, 14), (20, 15),
        (28, 13), (29, 14), (27, 15),
        (14, 23), (15, 24), (16, 25),
        (32, 23), (33, 24), (31, 25),
        (21, 29), (22, 30), (26, 30), (27, 31),
    ]
    for vx, vy in valleys:
        c.set(vx, vy, fo[1])
        c.set(vx + 1, vy + 1, fo[0])
        c.set(vx + 1, vy, fo[1])
        c.set(vx - 1, vy - 1, lw[4])

    # Crisp serrated leaf tufts along outer silhouette & bright upper-left crowns
    for hx, hy in (
        (20, 3), (21, 3), (23, 2), (10, 8), (11, 8),
        (5, 16), (6, 16), (13, 18), (14, 18), (20, 16),
        (31, 9), (32, 9), (4, 28), (5, 28),
    ):
        c.set(hx, hy, md[6])
        c.set(hx + 1, hy, gr[5])

    c.save("mc-prop-keyaki-a")


def main() -> None:
    draw_office_boardroom()
    draw_park_box_truck_e()
    draw_station_ticket_office()
    draw_sento_mural()
    draw_school_stage_board()
    draw_sento_grand_bath()
    draw_azalea_a()
    draw_azalea_b()
    draw_ginkgo_big_a()
    draw_keyaki_a()
    print(f"Generated 10 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
