#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c03_b08.

Category: c03_bedroom_study / c03_b08 (취미·음악·미술·크리에이터 침실 10종)
Locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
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
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c03-synth-keyboard-std (3x2 = 48x32, Class C)
# Slim black 88-key digital stage piano on sturdy X-frame stand with sustain pedal & glowing display
# ---------------------------------------------------------------------------
def gen_synth_keyboard_std() -> Path:
    cv = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    blue = R["blue"]
    glass = R["glass"]
    red = R["red"]
    green = R["green"]
    orange = R["orange"]
    dwood = R["darkwood"]
    ink = R["ink"]

    # Ground contact shadows (3/4 offset: rear feet at y=28, front feet & pedal at y=30)
    cv.hline(11, 16, 28, ink[0])
    cv.hline(31, 36, 28, ink[0])
    cv.hline(7, 15, 30, ink[0])
    cv.hline(32, 40, 30, ink[0])
    cv.hline(21, 26, 30, ink[0])

    # Rear X-stand bars (darker, ending 2px higher at y=27)
    cv.line(14, 17, 33, 27, kuro[1])
    cv.line(15, 17, 34, 27, kuro[0])
    cv.line(33, 17, 14, 27, kuro[1])
    cv.line(32, 17, 13, 27, kuro[0])
    cv.rect(11, 27, 15, 27, kuro[1])
    cv.px(12, 27, kuro[2])
    cv.rect(32, 27, 36, 27, kuro[1])
    cv.px(33, 27, kuro[2])

    # Sustain pedal wire & pedal on floor (center x=22..25, y=27..30)
    cv.line(20, 18, 20, 23, kuro[1])
    cv.line(20, 23, 22, 27, kuro[1])
    cv.rect(22, 27, 25, 29, kuro[0])
    cv.hline(23, 24, 27, kuro[2])
    cv.px(23, 29, steel[5])
    cv.px(24, 29, steel[4])
    cv.px(23, 30, white[6])
    cv.px(24, 30, steel[5])

    # Front X-stand bars (lit steel-charcoal, crossing at center hub, ending at y=29)
    for dy, col in [(-1, kuro[0]), (0, kuro[3]), (1, kuro[1])]:
        cv.line(11, 18 + dy, 35, 29 + min(0, dy), col)
        cv.line(36, 18 + dy, 12, 29 + min(0, dy), col)
    # Center circular locking clutch disc
    cv.rect(22, 22, 25, 24, kuro[0])
    cv.rect(23, 22, 24, 24, steel[3])
    cv.px(23, 23, steel[6])
    cv.px(24, 23, steel[4])

    # Front horizontal stabilizer feet with ribbed rubber end caps
    cv.rect(7, 29, 14, 29, kuro[0])
    cv.hline(8, 13, 28, kuro[3])
    cv.px(7, 28, kuro[1])
    cv.px(10, 28, steel[4])
    cv.rect(33, 29, 40, 29, kuro[0])
    cv.hline(34, 39, 28, kuro[3])
    cv.px(40, 28, kuro[1])
    cv.px(37, 28, steel[4])

    # Music rest & open arched sheet music book (x=16..31, y=1..7)
    cv.box(16, 2, 31, 7, kuro[1], kuro[0])
    # Open music book with center spine dip
    cv.rect(18, 1, 22, 6, white[6])
    cv.rect(25, 1, 29, 6, white[5])
    cv.vline(23, 2, 6, white[4])
    cv.vline(24, 2, 6, white[5])
    cv.hline(18, 22, 0, white[2])
    cv.hline(25, 29, 0, white[2])
    cv.hline(23, 24, 1, white[2])
    cv.vline(17, 1, 6, white[2])
    cv.vline(30, 1, 6, white[2])
    # Fine musical staff lines & varied note dots
    cv.hline(19, 22, 2, R["stone"][3])
    cv.hline(19, 22, 4, R["stone"][3])
    cv.hline(25, 28, 3, R["stone"][3])
    cv.hline(25, 28, 5, R["stone"][3])
    cv.px(19, 3, kuro[3])
    cv.px(21, 2, kuro[3])
    cv.px(26, 2, kuro[3])
    cv.px(28, 4, kuro[3])

    # Stage piano main chassis (x=2..45, y=7..17)
    cv.box(2, 7, 45, 17, kuro[2], kuro[0])
    # Warm dark-walnut side cheek blocks
    cv.rect(2, 7, 3, 17, dwood[0])
    cv.vline(2, 8, 16, dwood[3])
    cv.vline(3, 8, 15, dwood[5])
    cv.px(3, 7, dwood[5])
    cv.rect(44, 7, 45, 17, dwood[0])
    cv.vline(44, 8, 15, dwood[4])
    cv.vline(45, 8, 16, dwood[2])

    # Top 3/4 control deck (x=4..43, y=8..10)
    cv.hline(4, 43, 7, kuro[1])
    cv.hline(4, 16, 8, kuro[3])
    cv.hline(31, 43, 8, kuro[3])
    # Built-in monitor speaker grilles on far left & right of deck
    for gx in range(5, 9):
        for gy in (8, 9, 10):
            cv.px(gx, gy, kuro[1] if (gx + gy) % 2 == 0 else kuro[3])
    for gx in range(39, 43):
        for gy in (8, 9, 10):
            cv.px(gx, gy, kuro[1] if (gx + gy) % 2 == 0 else kuro[3])

    # Rotary knobs, sliders, and glowing OLED display on top deck
    cv.px(10, 9, steel[5])
    cv.px(12, 9, steel[5])
    cv.px(14, 9, red[4])
    cv.px(15, 10, white[5])
    # Glowing cyan/blue OLED patch screen (center x=20..27, y=8..10)
    cv.rect(20, 8, 27, 10, R["navy"][0])
    cv.rect(21, 9, 26, 9, blue[4])
    cv.px(22, 9, glass[6])
    cv.px(24, 9, glass[6])
    cv.px(25, 8, blue[5])
    # Illuminated preset buttons on right
    cv.px(29, 9, orange[4])
    cv.px(31, 9, green[4])
    cv.px(33, 9, white[4])
    cv.px(35, 9, white[4])
    cv.px(37, 9, red[3])

    # Pitch & modulation wheels on left cheek recess (x=4..5, y=11..15)
    cv.rect(4, 11, 5, 15, kuro[0])
    cv.px(4, 12, kuro[4])
    cv.px(4, 13, kuro[2])
    cv.px(5, 13, red[4])

    # 88-key ivory & ebony keybed (x=6..43, y=11..15)
    cv.hline(6, 43, 10, kuro[0])
    for kx in range(6, 44):
        is_seam = (kx - 6) % 2 == 1 and (kx % 7 != 0)
        cv.vline(kx, 11, 14, white[4] if is_seam else white[6])
        cv.px(kx, 15, white[2] if is_seam else white[4])

    # Authentic 2-3 octave black-key groupings across keybed
    black_x = [7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31, 33, 36, 38, 40, 42]
    for bx in black_x:
        cv.px(bx, 11, kuro[3])
        cv.px(bx, 12, kuro[0])
        cv.px(bx, 13, kuro[0])

    # Front chassis rail & underside shadow
    cv.hline(4, 43, 16, kuro[3])
    cv.px(7, 16, white[5])
    cv.px(8, 16, white[4])
    cv.hline(3, 44, 17, kuro[0])

    return cv.save("mo2k-c03-synth-keyboard-std")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-electric-guitar-r (2x2 = 32x32, Class C)
# Glossy sunburst electric guitar on floor stand beside compact pedalboard and practice amp
# ---------------------------------------------------------------------------
def gen_electric_guitar_r() -> Path:
    cv = Canvas(32, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cream = R["cream"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    maple = R["maple"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    blue = R["blue"]
    ibushi = R["ibushi"]
    ink = R["ink"]

    # Ground shadows
    cv.hline(16, 30, 23, ink[0])
    cv.hline(15, 29, 30, ink[0])
    cv.hline(2, 13, 30, ink[0])

    # --- Back-Right: Compact Practice Amp (x=16..30, y=8..22, 3/4 box) ---
    cv.box(16, 8, 30, 22, kuro[1], kuro[0])
    cv.rect(17, 9, 29, 12, kuro[2])
    cv.hline(17, 29, 9, kuro[3])
    # Top carry handle
    cv.hline(21, 25, 9, kuro[0])
    cv.px(20, 9, steel[5])
    cv.px(26, 9, steel[5])
    # Gold control strip & glowing red power jewel LED
    cv.hline(18, 28, 11, yellow[2])
    cv.px(18, 11, red[4])
    for kx in (20, 22, 24, 26, 28):
        cv.px(kx, 11, yellow[5])
    cv.hline(17, 29, 12, kuro[4])
    cv.hline(17, 29, 13, kuro[0])

    # Amp front speaker grille cloth (x=18..28, y=14..21)
    for gy in range(14, 22):
        for gx in range(18, 29):
            cv.px(gx, gy, ibushi[4] if (gx + gy) % 2 == 0 else ibushi[2])
    for cx, cy in [(16, 8), (30, 8), (16, 22), (30, 22)]:
        cv.px(cx, cy, steel[4])
    # Script white amp logo badge
    cv.hline(21, 25, 17, white[6])
    cv.px(22, 16, white[5])

    # --- Front-Right: Angled Pedalboard with 3 Colorful Stompboxes (x=15..29, y=24..29) ---
    cv.box(15, 24, 29, 29, kuro[1], kuro[0])
    cv.hline(15, 29, 26, kuro[2])
    pedals = [
        (16, green[1], green[3], green[5]),
        (21, blue[1], blue[3], blue[5]),
        (26, orange[1], orange[3], orange[5]),
    ]
    for px0, p_out, p_mid, p_hi in pedals:
        cv.box(px0, 24, px0 + 2, 29, p_mid, p_out)
        cv.px(px0, 25, p_hi)
        cv.px(px0 + 2, 25, white[5])
        cv.px(px0 + 1, 26, red[4])
        cv.px(px0 + 1, 28, steel[6])

    # Patch lead from pedalboard into amp & guitar cable from guitar jack
    cv.vline(29, 21, 24, kuro[1])
    cv.line(12, 24, 14, 28, kuro[1])
    cv.px(14, 29, kuro[2])

    # --- Left: Glossy 3-Tone Sunburst Electric Guitar on Stand (x=2..13, y=1..29) ---
    cv.vline(8, 25, 27, kuro[1])
    cv.px(8, 27, kuro[0])
    cv.line(5, 26, 2, 29, kuro[0])
    cv.px(3, 28, kuro[3])
    cv.line(10, 26, 13, 29, kuro[0])
    cv.px(12, 28, kuro[3])

    # Maple headstock + silver tuners
    cv.rect(7, 1, 9, 5, cedar[5])
    cv.vline(7, 1, 5, R["wood"][1])
    cv.vline(10, 2, 4, R["wood"][1])
    cv.px(8, 1, cedar[6])
    cv.px(9, 2, cedar[6])
    for ty in (1, 3, 5):
        cv.px(6, ty, steel[5])

    # Stand upper neck yoke at y=8
    cv.hline(6, 10, 8, kuro[1])

    # Rosewood fretboard neck (x=7..9, y=6..16)
    cv.vline(7, 6, 16, dwood[1])
    cv.vline(8, 6, 16, dwood[3])
    cv.vline(9, 6, 16, dwood[0])
    for fy in (7, 9, 11, 13, 15):
        cv.px(8, fy, steel[4])

    # Sculpted Double-Cutaway Strat Body (x=2..13, y=13..26)
    body_pixels: set[tuple[int, int]] = set()
    # Left taller horn
    for x, y in [(4, 13), (3, 14), (4, 14), (5, 14), (3, 15), (4, 15), (5, 15), (3, 16), (4, 16), (5, 16)]:
        body_pixels.add((x, y))
    # Right shorter cutaway horn
    for x, y in [(11, 15), (12, 15), (11, 16), (12, 16)]:
        body_pixels.add((x, y))
    # Neck pocket & waist (y=16..18)
    for x in range(6, 11):
        body_pixels.add((x, 16))
    for y, (x0, x1) in [
        (17, (4, 11)),
        (18, (4, 11)),
        (19, (3, 12)),
        (20, (2, 13)),
        (21, (2, 13)),
        (22, (2, 13)),
        (23, (2, 13)),
        (24, (3, 12)),
        (25, (4, 11)),
        (26, (5, 10)),
    ]:
        for x in range(x0, x1 + 1):
            body_pixels.add((x, y))

    for x, y in sorted(body_pixels):
        is_border = any((x + dx, y + dy) not in body_pixels for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_border:
            cv.px(x, y, maple[0])
        else:
            dist = abs(x - 6.6) * 1.05 + abs(y - 21.0) * 0.85
            if dist < 2.5:
                cv.px(x, y, yellow[5])
            elif dist < 3.9:
                cv.px(x, y, yellow[4])
            elif dist < 5.2:
                cv.px(x, y, orange[3])
            elif dist < 6.4:
                cv.px(x, y, red[2])
            else:
                cv.px(x, y, maple[2])

    # Compact cream-white pickguard shifted right so golden sunburst glows clearly on left!
    for px, py in [
        (8, 17), (9, 17), (10, 17),
        (8, 18), (9, 18), (10, 18),
        (8, 19), (9, 19), (10, 19),
        (8, 20), (9, 20), (10, 20), (11, 20),
        (8, 21), (9, 21), (10, 21), (11, 21),
        (9, 22), (10, 22),
    ]:
        cv.px(px, py, white[6] if (px + py) % 2 == 0 else cream[5])

    # Single-coil pickups, chrome tremolo bridge & glossy sunburst catchlight
    cv.hline(7, 9, 18, kuro[2])
    cv.hline(7, 9, 20, kuro[2])
    cv.rect(6, 22, 8, 23, steel[5])
    cv.px(7, 22, white[6])
    cv.px(10, 22, cream[4])
    cv.px(3, 20, white[6])
    cv.px(3, 21, yellow[5])
    cv.px(4, 15, orange[4])

    # Lower stand cradle hooks hugging bottom bout
    cv.px(4, 26, kuro[2])
    cv.px(5, 26, kuro[3])
    cv.px(10, 26, kuro[3])
    cv.px(11, 26, kuro[2])

    return cv.save("mo2k-c03-electric-guitar-r")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-easel-painting (2x3 = 32x48, Class C)
# Tall A-frame wooden artist easel displaying half-finished coastal landscape painting with palette
# ---------------------------------------------------------------------------
def gen_easel_painting() -> Path:
    cv = Canvas(32, 48)
    wood = R["wood"]
    cedar = R["cedar"]
    cream = R["cream"]
    white = R["white"]
    stone = R["stone"]
    blue = R["blue"]
    teal = R["teal"]
    glass = R["glass"]
    moss = R["moss"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    kinari = R["kinari"]
    steel = R["steel"]
    ink = R["ink"]

    # Ground shadows: rear leg higher at y=41, front legs & brush jar at y=46
    cv.hline(14, 17, 41, ink[0])
    cv.hline(3, 7, 46, ink[0])
    cv.hline(22, 29, 46, ink[0])

    # Rear support leg (3/4 depth cue: darker wood, ending at y=40)
    cv.vline(15, 31, 40, wood[2])
    cv.vline(16, 31, 40, wood[1])

    # Slim central vertical wooden mast (x=14..16, y=1..37)
    cv.rect(14, 1, 16, 37, cedar[4])
    cv.vline(14, 2, 7, cedar[5])
    cv.vline(16, 2, 7, wood[3])
    cv.vline(13, 2, 7, wood[1])
    cv.vline(17, 2, 7, wood[1])
    cv.hline(14, 16, 1, wood[1])

    # Lower horizontal H-frame crossbrace connecting front legs (y=36..37)
    cv.hline(7, 21, 35, wood[1])
    cv.hline(7, 21, 36, cedar[4])
    cv.hline(7, 21, 37, wood[2])

    # Front A-frame splayed legs
    for step in range(39):
        y = 7 + step
        lx = round(11 - step * (7.0 / 38.0))
        rx = round(18 + step * (6.0 / 38.0))
        cv.px(lx - 1, y, wood[1])
        cv.px(lx, y, cedar[5])
        cv.px(lx + 1, y, cedar[3])
        cv.px(lx + 2, y, wood[1])

        cv.px(rx - 1, y, wood[1])
        cv.px(rx, y, cedar[4])
        cv.px(rx + 1, y, wood[3])
        cv.px(rx + 2, y, wood[1])
    cv.hline(3, 6, 45, wood[1])
    cv.hline(23, 26, 45, wood[1])

    # --- Stretched Artist Canvas (x=5..25, y=8..28) ---
    cv.box(5, 8, 25, 28, cream[5], stone[1])
    cv.hline(6, 24, 8, white[6])
    cv.hline(6, 24, 9, cream[4])

    # Canvas front face — raw cream linen base
    cv.rect(6, 10, 24, 27, cream[6])

    # Half-finished Coastal Landscape
    for y in range(10, 16):
        end_x = 20 if y in (11, 12, 14) else (18 if y == 10 else 19)
        c = blue[5] if y >= 13 else blue[4]
        cv.hline(6, end_x, y, c)
    cv.rect(8, 11, 14, 12, white[6])
    cv.hline(10, 15, 13, kinari[4])
    cv.px(9, 10, white[6])
    cv.px(12, 10, white[6])

    # Distant mossy headland & tiny white lighthouse
    cv.rect(6, 15, 11, 17, moss[3])
    cv.hline(6, 9, 14, moss[4])
    cv.hline(6, 12, 17, wood[3])
    cv.vline(9, 12, 15, white[6])
    cv.vline(10, 13, 15, cream[4])
    cv.px(9, 11, red[3])
    cv.px(10, 12, yellow[5])

    # Turquoise coastal sea & white surf
    for y in range(16, 23):
        end_x = 21 if y in (18, 19, 20) else (19 if y == 16 else 20)
        sea_col = blue[3] if y == 16 else (teal[3] if y <= 18 else teal[4])
        start_x = 12 if y <= 17 else 6
        cv.hline(start_x, end_x, y, sea_col)
    cv.hline(7, 14, 19, glass[6])
    cv.hline(13, 19, 21, white[6])
    cv.hline(6, 15, 22, white[6])
    cv.px(17, 18, white[6])

    # Golden sandy beach foreground
    for y in range(23, 28):
        end_x = 19 - (y - 23) // 2
        cv.hline(6, end_x, y, cream[4] if y % 2 == 0 else orange[5])
    cv.hline(6, 12, 26, cream[3])

    # Charcoal sketch lines on unfinished right linen zone
    cv.hline(20, 23, 16, stone[3])
    cv.px(21, 12, stone[4])
    cv.px(22, 11, stone[4])
    cv.px(23, 12, stone[4])
    cv.px(21, 21, stone[3])
    cv.px(22, 22, stone[3])

    # Sleek wooden top canvas T-clamp overlapping top center (x=13..17, y=6..8)
    cv.box(13, 6, 17, 8, cedar[4], wood[1])
    cv.hline(14, 16, 7, cedar[6])
    cv.px(15, 7, yellow[4])

    # --- Deep 3/4 Wooden Canvas Tray / Ledge (x=3..27, y=28..32) ---
    cv.box(3, 28, 27, 31, cedar[4], wood[0])
    cv.hline(4, 26, 28, cedar[6])
    cv.hline(4, 26, 29, cedar[5])
    cv.hline(4, 26, 30, wood[3])
    cv.hline(4, 26, 32, wood[1])

    # Paint tubes on right of tray
    cv.hline(17, 19, 28, red[4])
    cv.px(20, 28, white[6])
    cv.hline(21, 23, 29, blue[4])
    cv.px(24, 29, white[6])

    # --- Artist's Wooden Kidney Palette on left of tray (x=3..13, y=26..32) ---
    for py, (px0, px1) in [
        (26, (5, 10)),
        (27, (4, 12)),
        (28, (3, 13)),
        (29, (3, 13)),
        (30, (3, 12)),
        (31, (4, 11)),
        (32, (6, 9)),
    ]:
        for px in range(px0, px1 + 1):
            is_rim = px in (px0, px1) or py in (26, 32)
            cv.px(px, py, wood[1] if is_rim else cedar[5])
    cv.px(5, 30, wood[1])
    cv.px(6, 27, red[4])
    cv.px(8, 27, yellow[5])
    cv.px(10, 28, blue[4])
    cv.px(11, 29, teal[4])
    cv.px(9, 30, white[6])

    # --- Floor Glass Brush Jar with Silver-Ferrule Paintbrushes (x=25..29, y=33..45) ---
    cv.vline(26, 36, 39, cedar[4])
    cv.px(26, 35, steel[5])
    cv.px(26, 34, red[4])
    cv.vline(27, 35, 39, wood[3])
    cv.px(27, 34, steel[5])
    cv.px(27, 33, blue[4])
    cv.vline(28, 37, 39, cedar[5])
    cv.px(28, 36, steel[5])
    cv.px(28, 35, yellow[5])
    cv.box(25, 39, 29, 45, glass[4], glass[1])
    cv.hline(26, 28, 39, glass[6])
    cv.rect(26, 41, 28, 44, blue[4])
    cv.vline(26, 40, 44, glass[6])

    return cv.save("mo2k-c03-easel-painting")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-sewing-desk (2x2 = 32x32, Class B)
# Compact oak craft table holding classic white sewing machine, colorful thread spools & folded fabric
# ---------------------------------------------------------------------------
def gen_sewing_desk() -> Path:
    cv = Canvas(32, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    white = R["white"]
    cwhite = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    red = R["red"]
    pink = R["pink"]
    blue = R["blue"]
    yellow = R["yellow"]
    teal = R["teal"]
    green = R["green"]
    ink = R["ink"]

    # Ground contact shadows
    cv.hline(5, 8, 27, ink[0])
    cv.hline(2, 5, 30, ink[0])
    cv.hline(9, 14, 30, ink[0])
    cv.hline(19, 30, 30, ink[0])

    # Rear-left oak leg (3/4 offset higher at y=27)
    cv.rect(6, 21, 7, 27, wood[2])
    cv.vline(5, 21, 27, wood[0])

    # Front-left oak leg (x=2..4, y=20..30)
    cv.box(2, 20, 4, 30, cedar[4], wood[0])
    cv.vline(3, 21, 29, cedar[5])

    # Right 2-drawer oak storage unit (x=19..29, y=20..30)
    cv.box(19, 20, 29, 29, cedar[3], wood[0])
    cv.rect(20, 22, 28, 24, cedar[4])
    cv.hline(20, 28, 25, wood[1])
    cv.rect(20, 26, 28, 28, cedar[4])
    cv.px(24, 23, white[6])
    cv.px(24, 27, white[6])
    cv.rect(19, 29, 21, 30, wood[1])
    cv.rect(27, 29, 29, 30, wood[1])

    # Sewing machine black foot pedal & cord on floor
    cv.line(15, 21, 14, 25, kuro[1])
    cv.line(14, 25, 12, 27, kuro[1])
    cv.box(9, 27, 13, 29, kuro[2], kuro[0])
    cv.hline(10, 12, 28, kuro[3])

    # --- Deep 3/4 Oak Craft Tabletop (x=1..30, y=10..20, 9px top + 2px front edge!) ---
    cv.box(1, 10, 30, 20, cedar[4], wood[0])
    cv.rect(2, 11, 29, 18, cedar[4])
    cv.hline(2, 29, 11, cedar[5])
    cv.hline(3, 18, 13, cedar[3])
    cv.hline(14, 28, 16, cedar[3])
    cv.hline(2, 12, 15, cedar[5])
    cv.hline(2, 29, 18, cedar[6])
    cv.hline(2, 29, 19, cedar[3])
    cv.hline(2, 29, 20, wood[0])
    cv.hline(5, 18, 21, wood[1])
    cv.hline(20, 28, 21, wood[1])

    # --- Folded Fabric Stack (back-left x=3..8, y=8..13) ---
    cv.box(3, 10, 8, 13, yellow[4], yellow[1])
    cv.hline(4, 7, 11, yellow[5])
    cv.box(3, 8, 8, 11, pink[3], pink[1])
    cv.hline(4, 7, 9, pink[5])

    # --- Flowing Sky-Blue Polka-Dot Cloth feeding under needle & draping over front edge ---
    for fy in range(13, 23):
        fx0 = 5 if fy <= 17 else 6
        fx1 = 12 if fy <= 16 else (11 if fy <= 19 else 10)
        for fx in range(fx0, fx1 + 1):
            is_edge = fx in (fx0, fx1) or fy == 22
            if is_edge:
                cv.px(fx, fy, blue[1])
            elif (fx + fy) % 4 == 0:
                cv.px(fx, fy, white[6])
            elif fx == fx0 + 1 or fy == 18:
                cv.px(fx, fy, blue[5])
            else:
                cv.px(fx, fy, blue[4])

    # --- Classic White Sewing Machine (x=10..22, y=2..16) ---
    cv.hline(11, 22, 17, wood[2])
    cv.box(10, 13, 21, 16, white[5], cwhite[0])
    cv.hline(11, 20, 14, white[6])
    cv.rect(11, 14, 13, 15, steel[4])
    cv.px(12, 14, steel[6])

    # Right vertical motor pillar (x=18..21, y=4..15)
    cv.box(18, 4, 21, 15, white[5], cwhite[0])
    cv.vline(19, 5, 14, white[6])
    cv.vline(22, 6, 9, cwhite[1])
    cv.px(22, 7, white[5])
    cv.px(22, 8, cwhite[3])
    cv.px(19, 10, pink[4])
    cv.px(20, 10, pink[3])
    cv.px(19, 12, cwhite[3])

    # Overhanging upper arm & needle head (x=10..21, y=4..8)
    cv.box(10, 4, 21, 8, white[5], cwhite[0])
    cv.hline(11, 20, 5, white[6])
    cv.hline(11, 17, 6, white[6])
    cv.vline(11, 5, 7, white[6])

    # True open C-arm throat: y=9 is transparent above desk back edge; y=10 is continuous desk back outline!
    cv.hline(14, 17, 9, CLEAR)
    cv.hline(14, 17, 10, wood[0])
    cv.hline(14, 17, 11, cedar[5])
    cv.hline(14, 17, 12, cedar[4])

    # Presser foot & needle descending onto blue fabric (x=11..12, y=9..13)
    cv.vline(11, 9, 12, steel[2])
    cv.vline(12, 9, 13, steel[5])
    cv.px(11, 13, steel[6])

    # Top spool pin with crimson thread spool (x=19, y=2..3)
    cv.px(19, 2, white[6])
    cv.px(19, 3, red[4])
    cv.px(16, 3, steel[4])

    # --- Colorful Thread Spools, Tomato Pincushion & Shears (x=23..29, y=8..17) ---
    spools = [(24, 8, teal[4]), (27, 8, yellow[4]), (24, 11, red[4]), (27, 11, blue[4])]
    for sx, sy, scol in spools:
        cv.rect(sx, sy, sx + 1, sy + 2, scol)
        cv.hline(sx, sx + 1, sy, white[6])
        cv.hline(sx, sx + 1, sy + 2, white[4])
    cv.rect(24, 15, 26, 16, red[3])
    cv.px(25, 15, green[4])
    cv.px(24, 15, red[4])
    cv.px(24, 14, white[6])
    cv.px(26, 14, yellow[5])
    cv.px(28, 14, yellow[4])
    cv.px(28, 15, steel[5])
    cv.px(28, 16, steel[6])

    return cv.save("mo2k-c03-sewing-desk")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-model-kit-desk (2x2 = 32x32, Class B)
# Hobbyist workbench with green cutting mat, miniature painted mecha figure, paint jars & magnifying lamp
# ---------------------------------------------------------------------------
def gen_model_kit_desk() -> Path:
    cv = Canvas(32, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cwhite = R["coolwhite"]
    green = R["green"]
    teal = R["teal"]
    blue = R["blue"]
    red = R["red"]
    yellow = R["yellow"]
    orange = R["orange"]
    glass = R["glass"]
    ink = R["ink"]

    # Ground shadows
    cv.hline(5, 7, 27, ink[0])
    cv.hline(24, 26, 27, ink[0])
    cv.hline(2, 4, 30, ink[0])
    cv.hline(27, 29, 30, ink[0])

    # Rear black steel legs (3/4 depth: end at y=27)
    cv.rect(5, 21, 6, 27, kuro[1])
    cv.rect(25, 21, 26, 27, kuro[1])

    # Lower metal storage shelf (x=4..27, y=25..27) + Gunpla model kit box & sprues
    cv.box(4, 25, 27, 27, kuro[2], kuro[0])
    cv.box(7, 22, 16, 26, white[5], blue[1])
    cv.rect(8, 23, 12, 25, blue[4])
    cv.rect(13, 23, 15, 24, red[4])
    cv.px(10, 24, yellow[5])
    cv.rect(18, 24, 21, 25, steel[3])
    cv.px(19, 24, kuro[1])
    cv.rect(23, 24, 24, 25, yellow[4])

    # Front sturdy matte-black steel legs
    cv.box(2, 20, 3, 30, kuro[2], kuro[0])
    cv.vline(2, 21, 29, kuro[3])
    cv.box(28, 20, 29, 30, kuro[2], kuro[0])
    cv.vline(28, 21, 29, kuro[3])

    # --- Deep 3/4 Butcher-Block Workbench Top (x=1..30, y=10..20, 9px top + 2px lip) ---
    cv.box(1, 10, 30, 20, wood[4], dwood[0])
    cv.rect(2, 11, 29, 18, wood[4])
    cv.hline(2, 29, 11, wood[5])
    cv.hline(3, 27, 14, wood[3])
    cv.hline(2, 29, 18, cedar[5])
    cv.hline(2, 29, 19, wood[2])
    cv.hline(2, 29, 20, dwood[0])
    cv.hline(4, 27, 21, dwood[1])

    # --- Green Self-Healing Cutting Mat (x=6..21, y=11..17) ---
    cv.box(6, 11, 21, 17, green[2], green[1])
    for gx in range(8, 21, 3):
        for gy in (12, 14, 16):
            cv.px(gx, gy, teal[4])
    cv.hline(7, 20, 12, green[3])

    # Hobby nippers & hobby knife
    cv.px(4, 15, blue[4])
    cv.px(5, 15, blue[4])
    cv.px(5, 14, steel[5])
    cv.hline(23, 25, 16, yellow[4])
    cv.px(22, 16, steel[6])

    # --- Tiered Hobby Paint Jars at back-right (x=22..29, y=7..14) ---
    cv.box(22, 10, 29, 14, wood[2], dwood[1])
    jars = [
        (23, 7, red[4]),
        (25, 7, blue[4]),
        (27, 7, yellow[4]),
        (23, 11, teal[4]),
        (25, 11, orange[4]),
        (27, 11, white[6]),
    ]
    for jx, jy, jcol in jars:
        cv.rect(jx, jy + 1, jx + 1, jy + 2, jcol)
        cv.hline(jx, jx + 1, jy, steel[5])

    # --- Miniature Painted Mecha Figure on Display Stand (x=10..19, y=3..15) ---
    cv.hline(11, 17, 15, kuro[1])
    cv.hline(12, 16, 14, kuro[3])
    cv.px(12, 14, red[4])
    cv.px(16, 14, red[4])
    cv.vline(12, 11, 13, white[6])
    cv.vline(13, 11, 13, cwhite[3])
    cv.vline(15, 11, 13, white[6])
    cv.vline(16, 11, 13, cwhite[3])
    cv.hline(12, 16, 10, red[3])
    cv.px(14, 10, yellow[5])
    cv.rect(12, 8, 16, 9, blue[3])
    cv.px(13, 8, blue[4])
    cv.px(13, 9, yellow[5])
    cv.px(15, 9, yellow[5])
    cv.rect(10, 7, 11, 8, white[6])
    cv.rect(17, 7, 18, 8, white[5])
    cv.rect(10, 9, 11, 12, red[4])
    cv.vline(10, 9, 12, white[6])
    cv.px(11, 10, yellow[5])
    cv.hline(17, 19, 10, kuro[1])
    cv.px(18, 9, R["pink"][4])
    cv.rect(13, 5, 15, 7, white[6])
    cv.px(13, 6, green[5])
    cv.px(15, 6, green[5])
    cv.px(14, 7, red[4])
    cv.px(14, 5, yellow[4])
    cv.px(13, 4, yellow[5])
    cv.px(15, 4, yellow[5])
    cv.px(11, 3, yellow[5])
    cv.px(12, 4, yellow[4])
    cv.px(16, 4, yellow[4])
    cv.px(17, 3, yellow[5])

    # --- Sleek Elliptical Magnifying LED Ring Lamp (x=2..10, y=1..11) ---
    cv.rect(2, 9, 3, 11, cwhite[1])
    cv.px(2, 9, cwhite[4])
    cv.vline(2, 4, 8, cwhite[4])
    cv.vline(3, 5, 8, cwhite[0])
    cv.px(2, 4, kuro[2])
    cv.px(3, 3, cwhite[4])
    # 7x5 3/4 oval magnifying halo head (x=4..10, y=1..5)
    cv.hline(5, 9, 1, cwhite[0])
    cv.hline(5, 9, 5, cwhite[1])
    cv.vline(4, 2, 4, cwhite[0])
    cv.vline(10, 2, 4, cwhite[0])
    cv.hline(5, 9, 2, white[6])
    cv.hline(5, 9, 4, white[6])
    cv.px(5, 3, white[6])
    cv.px(9, 3, white[6])
    # Magnifying glass center
    cv.hline(6, 8, 3, glass[5])
    cv.px(6, 3, glass[6])

    return cv.save("mo2k-c03-model-kit-desk")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-camera-dry-cab (2x2 = 32x32, Class A)
# Matte-black glass-door electronic camera dry cabinet with DSLR bodies, lenses & blue hygrometer LED
# ---------------------------------------------------------------------------
def gen_camera_dry_cab() -> Path:
    cv = Canvas(32, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    navy = R["navy"]
    blue = R["blue"]
    glass = R["glass"]
    teal = R["teal"]
    red = R["red"]
    yellow = R["yellow"]
    green = R["green"]
    pink = R["pink"]
    ink = R["ink"]

    # Ground shadow & rubber leveling feet
    cv.hline(4, 28, 30, ink[0])
    cv.hline(5, 27, 31, ink[0])
    cv.rect(5, 29, 7, 30, kuro[1])
    cv.rect(24, 29, 26, 30, kuro[1])

    # --- Strict Class A Rectangular Cabinet Body (x=4..27, y=3..29) ---
    cv.box(4, 3, 27, 29, kuro[1], kuro[0])

    # --- 6px Deep 3/4 Top Plane (x=4..27, y=3..8) ---
    cv.rect(5, 4, 26, 7, kuro[3])
    cv.hline(5, 26, 4, kuro[4])
    cv.vline(5, 4, 7, kuro[4])
    cv.hline(14, 26, 7, kuro[2])
    cv.hline(5, 26, 8, kuro[5])  # crisp 1px front top arris
    cv.hline(5, 26, 9, kuro[0])  # 1px eave recess shadow

    # --- Digital Control Header Bar (x=5..26, y=10..12) ---
    cv.rect(5, 10, 26, 12, kuro[1])
    cv.hline(6, 9, 11, steel[4])
    cv.px(6, 11, steel[6])
    cv.px(14, 11, green[4])
    cv.rect(17, 10, 25, 12, navy[0])
    cv.px(18, 11, glass[6])
    cv.px(19, 11, blue[5])
    cv.px(21, 11, glass[6])
    cv.px(22, 11, blue[4])
    cv.px(24, 11, teal[5])

    # --- Framed Tempered Glass Door (x=4..27, y=13..29) ---
    cv.hline(5, 26, 13, kuro[2])
    cv.hline(5, 26, 28, kuro[2])
    cv.vline(5, 13, 28, kuro[2])
    cv.vline(26, 13, 28, kuro[2])
    cv.vline(5, 19, 22, steel[5])
    cv.px(5, 19, white[6])
    cv.px(5, 17, steel[3])

    # Dark interior vault (x=6..25, y=14..27)
    cv.rect(6, 14, 25, 27, navy[0])
    cv.hline(6, 25, 14, glass[1])

    # Padded wave-foam shelves
    for fx in range(6, 26):
        cv.px(fx, 20, kuro[3] if fx % 2 == 0 else kuro[2])
        cv.px(fx, 27, kuro[2] if fx % 2 == 0 else kuro[1])

    # --- Upper Shelf: Two Camera Bodies (y=14..19) ---
    cv.rect(7, 16, 14, 19, kuro[2])
    cv.hline(7, 14, 16, kuro[3])
    cv.rect(9, 14, 12, 15, kuro[3])
    cv.hline(10, 11, 14, steel[5])
    cv.vline(8, 16, 18, red[4])
    cv.rect(9, 16, 13, 19, kuro[0])
    cv.rect(10, 17, 12, 18, glass[3])
    cv.px(10, 17, glass[6])
    cv.px(12, 18, teal[4])

    # Retro Silver Mirrorless Rangefinder
    cv.rect(16, 15, 24, 16, steel[5])
    cv.px(17, 15, white[6])
    cv.px(23, 15, kuro[1])
    cv.rect(16, 17, 24, 19, kuro[1])
    cv.rect(18, 16, 22, 19, steel[3])
    cv.rect(19, 17, 21, 18, glass[4])
    cv.px(19, 17, white[6])

    # --- Lower Shelf: Three Lenses (y=21..26) ---
    cv.rect(7, 21, 11, 26, white[5])
    cv.vline(7, 21, 26, white[6])
    cv.vline(11, 21, 26, white[3])
    cv.hline(7, 11, 22, red[4])
    cv.hline(7, 11, 24, kuro[2])
    cv.hline(8, 10, 21, kuro[1])

    cv.rect(13, 22, 17, 26, kuro[2])
    cv.hline(13, 17, 23, yellow[4])
    cv.rect(14, 24, 16, 26, glass[3])
    cv.px(14, 24, pink[4])
    cv.px(15, 25, glass[5])

    cv.rect(19, 21, 23, 26, kuro[2])
    cv.vline(19, 21, 26, kuro[4])
    cv.hline(19, 23, 22, steel[4])
    cv.rect(20, 24, 22, 26, glass[2])
    cv.px(20, 24, glass[5])

    # Diagonal glass door reflections kept strictly inside glass pane (x=6..25, y=14..27)
    cv.px(6, 16, glass[5])
    cv.px(7, 15, glass[5])
    cv.px(8, 14, glass[4])
    cv.line(22, 27, 25, 24, glass[4])
    cv.px(24, 25, glass[5])

    return cv.save("mo2k-c03-camera-dry-cab")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-vinyl-crate-floor (1x1 = 16x16, Class A)
# Slatted pine crate overflowing with colorful illustrated vinyl record sleeves
# ---------------------------------------------------------------------------
def gen_vinyl_crate_floor() -> Path:
    cv = Canvas(16, 16)
    wood = R["wood"]
    cedar = R["cedar"]
    cream = R["cream"]
    white = R["white"]
    kuro = R["kuro"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    teal = R["teal"]
    pink = R["pink"]
    ink = R["ink"]

    cv.hline(2, 14, 15, ink[0])

    # Stacked colorful LP record sleeve top edges (y=1..6, 6px deep 3/4 top volume!)
    cv.hline(3, 12, 1, wood[1])
    # Round black vinyl LP disc peeking out of top sleeve (x=6..12, y=0..2)
    cv.hline(8, 10, 0, kuro[0])
    cv.hline(7, 11, 1, kuro[1])
    cv.px(7, 1, kuro[3])
    cv.px(9, 1, orange[4])  # bright orange center label!
    cv.px(11, 1, kuro[0])

    cv.hline(3, 12, 2, red[4])
    cv.px(3, 2, red[5])
    cv.hline(8, 12, 2, teal[4])
    cv.hline(3, 12, 3, yellow[4])
    cv.hline(3, 7, 3, yellow[5])
    cv.hline(3, 12, 4, blue[4])
    cv.px(4, 4, white[6])
    cv.hline(9, 12, 4, pink[4])

    # Featured front-most LP jacket artwork peeking above front crate rail (y=5..6)
    cv.rect(3, 5, 12, 6, cream[6])
    cv.hline(5, 9, 5, orange[4])
    cv.hline(4, 10, 6, pink[4])
    cv.px(7, 5, yellow[5])
    cv.px(11, 5, blue[4])

    # Pine crate 3/4 side top rails (x=1..2 and x=13..14, y=2..7)
    cv.vline(1, 2, 14, wood[0])
    cv.vline(14, 2, 14, wood[0])
    cv.vline(2, 2, 6, cedar[5])
    cv.vline(13, 2, 6, cedar[4])
    cv.px(2, 2, cedar[6])
    cv.px(13, 2, cedar[5])

    # Slatted pine crate front face (x=1..14, y=7..14)
    cv.hline(2, 13, 7, cedar[6])
    cv.hline(2, 13, 8, cedar[4])
    cv.rect(2, 7, 3, 14, cedar[5])
    cv.rect(12, 7, 13, 14, cedar[3])
    cv.vline(3, 8, 13, cedar[4])
    # Open slat gap 1 (y=9) — colorful album cover peeking through
    cv.hline(4, 11, 9, wood[1])
    cv.hline(5, 7, 9, teal[3])
    cv.hline(8, 10, 9, orange[3])
    # Middle pine slat (y=10..11)
    cv.hline(2, 13, 10, cedar[5])
    cv.hline(2, 13, 11, cedar[3])
    # Open slat gap 2 (y=12) — album art peeking through
    cv.hline(4, 11, 12, wood[1])
    cv.hline(5, 8, 12, blue[3])
    cv.hline(9, 10, 12, cream[4])
    # Bottom pine slat (y=13..14)
    cv.hline(2, 13, 13, cedar[4])
    cv.hline(1, 14, 14, wood[0])
    for ny in (8, 10, 13):
        cv.px(2, ny, wood[1])
        cv.px(13, ny, wood[1])

    return cv.save("mo2k-c03-vinyl-crate-floor")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-telescope-tripod (2x3 = 32x48, Class C)
# Sleek white refractor astronomical telescope angled upward on sturdy aluminum tripod
# ---------------------------------------------------------------------------
def gen_telescope_tripod() -> Path:
    cv = Canvas(32, 48)
    white = R["white"]
    cwhite = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    blue = R["blue"]
    glass = R["glass"]
    ink = R["ink"]

    # Ground contact shadows: rear leg higher at y=41, front legs at y=46
    cv.hline(16, 19, 41, ink[0])
    cv.hline(3, 7, 46, ink[0])
    cv.hline(24, 28, 46, ink[0])

    # Rear Aluminum Tripod Leg (3/4 depth: shaded steel, ends at y=40)
    for step in range(17):
        y = 24 + step
        rx = 16 + (step // 9)
        cv.px(rx, y, steel[1])
        cv.px(rx + 1, y, steel[3])
        cv.px(rx + 2, y, steel[1])
    cv.rect(17, 39, 18, 40, kuro[0])

    # Central Triangular Accessory Tray (x=10..21, y=34..36)
    cv.hline(11, 20, 34, kuro[0])
    cv.hline(10, 21, 35, kuro[2])
    cv.hline(11, 20, 36, kuro[0])
    cv.px(14, 33, steel[6])
    cv.px(14, 34, kuro[1])
    cv.px(17, 33, steel[5])
    cv.px(17, 34, kuro[1])

    # Front-Left & Front-Right Brushed Aluminum Tripod Legs (y=24..45)
    for step in range(22):
        y = 24 + step
        lx = round(14 - step * (9.5 / 21.0))
        rx = round(17 + step * (8.5 / 21.0))
        cv.px(lx - 1, y, steel[1])
        cv.px(lx, y, steel[6] if step != 11 else kuro[1])
        cv.px(lx + 1, y, steel[4] if step != 11 else kuro[2])
        cv.px(lx + 2, y, steel[1])

        cv.px(rx - 1, y, steel[1])
        cv.px(rx, y, steel[5] if step != 11 else kuro[2])
        cv.px(rx + 1, y, steel[3] if step != 11 else kuro[1])
        cv.px(rx + 2, y, steel[1])

    cv.rect(4, 44, 5, 45, kuro[0])
    cv.rect(25, 44, 26, 45, kuro[0])

    # Tripod Hinge Crown & Equatorial Mount + Counterweight
    cv.box(13, 24, 19, 25, kuro[2], kuro[0])
    cv.line(17, 19, 21, 23, steel[4])
    cv.box(19, 21, 22, 24, kuro[2], kuro[0])
    cv.px(20, 22, kuro[4])
    cv.box(14, 17, 18, 24, kuro[2], kuro[0])
    cv.hline(15, 17, 18, steel[5])
    cv.px(13, 20, steel[5])
    cv.hline(14, 18, 23, steel[4])

    # Sleek White Refractor Optical Tube Assembly (clean 2:1 diagonal!)
    for x in range(7, 26):
        yc = round(19.0 - (x - 6) * 0.5)
        is_clamp = x in (14, 15, 16)
        is_stripe = x == 21
        top_r = 3 if x >= 22 else 2
        bot_r = 3 if x >= 23 else 2
        for dy in range(-top_r - 1, bot_r + 2):
            y = yc + dy
            if dy in (-top_r - 1, bot_r + 1):
                cv.px(x, y, kuro[0] if is_clamp else cwhite[0])
            elif is_clamp:
                cv.px(x, y, kuro[3] if dy < 0 else kuro[1])
            elif is_stripe:
                cv.px(x, y, blue[4] if dy <= 0 else blue[2])
            else:
                if dy == -top_r:
                    cv.px(x, y, white[6])
                elif dy < 0:
                    cv.px(x, y, white[5])
                elif dy == 0:
                    cv.px(x, y, white[5] if x < 22 else white[6])
                elif dy == bot_r:
                    cv.px(x, y, cwhite[2])
                else:
                    cv.px(x, y, cwhite[4])

    # Elliptical Front Dew Hood Aperture & Sapphire-Coated Objective Lens
    cv.box(25, 4, 29, 11, kuro[0], cwhite[0])
    cv.px(25, 4, CLEAR)
    cv.px(29, 4, CLEAR)
    cv.px(25, 11, CLEAR)
    cv.px(29, 11, CLEAR)
    cv.rect(26, 5, 28, 10, blue[2])
    cv.rect(26, 6, 28, 9, glass[3])
    cv.px(27, 6, glass[5])
    cv.px(26, 6, white[6])
    cv.px(27, 8, blue[4])

    # Parallel Mini Finder Scope
    cv.vline(12, 11, 13, kuro[1])
    cv.vline(15, 9, 12, kuro[1])
    for fx in range(10, 17):
        fyc = round(11.0 - (fx - 10) * 0.5)
        cv.px(fx, fyc - 1, cwhite[0])
        cv.px(fx, fyc, white[6] if fx < 16 else glass[5])
        cv.px(fx, fyc + 1, kuro[1])

    # Rear Chrome Focuser & 90-degree Star Diagonal Eyepiece
    cv.rect(5, 18, 7, 21, steel[4])
    cv.px(5, 19, white[6])
    cv.px(6, 22, kuro[0])
    cv.px(7, 22, kuro[2])
    cv.rect(3, 15, 5, 19, kuro[1])
    cv.px(4, 16, steel[5])
    cv.hline(3, 5, 15, kuro[0])
    cv.px(4, 15, glass[5])

    return cv.save("mo2k-c03-telescope-tripod")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-yoga-mat-corner (1x2 = 16x32, Class C)
# Woven basket holding rolled sage yoga mat, blue foam roller & two pastel hand dumbbells
# ---------------------------------------------------------------------------
def gen_yoga_mat_corner() -> Path:
    cv = Canvas(16, 32)
    midori = R["midori"]
    blue = R["blue"]
    white = R["white"]
    straw = R["straw"]
    cedar = R["cedar"]
    wood = R["wood"]
    pink = R["pink"]
    kuro = R["kuro"]
    steel = R["steel"]
    ink = R["ink"]

    cv.hline(2, 14, 30, ink[0])
    cv.hline(5, 14, 31, ink[0])

    # Standing Rolled Sage-Green Yoga Mat (x=3..8, y=2..17)
    cv.hline(4, 7, 2, midori[1])
    cv.rect(3, 3, 8, 5, midori[5])
    cv.px(3, 3, midori[1])
    cv.px(8, 3, midori[1])
    cv.hline(4, 7, 3, midori[6])
    cv.px(5, 4, midori[2])
    cv.px(6, 4, midori[2])
    cv.px(4, 5, midori[3])
    cv.px(7, 5, midori[3])

    for y in range(6, 18):
        cv.px(3, y, midori[1])
        cv.px(4, y, midori[6])
        cv.px(5, y, midori[5])
        cv.px(6, y, midori[4])
        cv.px(7, y, midori[3])
        cv.px(8, y, midori[1])
    cv.hline(3, 8, 11, kuro[0])
    cv.px(4, 11, kuro[3])
    cv.px(5, 11, kuro[2])

    # Standing Blue Textured EVA Foam Roller (x=8..13, y=6..17)
    cv.hline(9, 12, 6, blue[1])
    cv.rect(8, 7, 13, 9, blue[4])
    cv.px(8, 7, blue[1])
    cv.px(13, 7, blue[1])
    cv.hline(9, 12, 7, white[6])
    cv.hline(9, 12, 8, white[4])
    cv.px(10, 8, steel[1])
    cv.px(11, 8, steel[1])

    for y in range(10, 18):
        bump = y % 2 == 0
        cv.px(8, y, blue[0])
        cv.px(9, y, blue[5] if bump else blue[4])
        cv.px(10, y, blue[4] if bump else blue[3])
        cv.px(11, y, blue[3] if bump else blue[2])
        cv.px(12, y, blue[2] if bump else blue[1])
        cv.px(13, y, blue[0])

    # Woven Seagrass / Rattan Basket (x=2..13, y=16..29)
    cv.px(2, 16, straw[0])
    cv.px(13, 16, straw[0])
    cv.vline(1, 17, 19, straw[0])
    cv.px(2, 18, straw[4])
    cv.vline(14, 17, 19, straw[0])
    cv.px(13, 18, straw[2])

    cv.hline(3, 12, 17, straw[5])
    cv.hline(2, 13, 18, straw[3])
    cv.px(2, 17, straw[0])
    cv.px(13, 17, straw[0])

    for y in range(19, 29):
        x0 = 3 if y == 28 else 2
        x1 = 12 if y == 28 else 13
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, straw[0])
            else:
                weave = (x + y) % 2 == 0
                if x <= 6:
                    cv.px(x, y, straw[5] if weave else cedar[5])
                elif x <= 9:
                    cv.px(x, y, straw[4] if weave else straw[2])
                else:
                    cv.px(x, y, straw[2] if weave else wood[3])
    cv.hline(3, 12, 29, straw[0])

    # Two Crisp Pastel-Pink Neoprene Hand Dumbbells on Floor in Front-Right
    # Rear dumbbell (x=9..14, y=25..27)
    cv.box(9, 25, 10, 27, pink[3], pink[0])
    cv.px(9, 25, pink[5])
    cv.hline(11, 12, 26, pink[4])
    cv.hline(11, 12, 27, pink[0])
    cv.box(13, 25, 14, 27, pink[3], pink[0])
    cv.px(13, 25, pink[5])
    # Front dumbbell (x=5..11, y=28..30)
    cv.box(5, 28, 6, 30, pink[4], pink[0])
    cv.px(5, 28, pink[5])
    cv.hline(7, 9, 29, pink[4])
    cv.hline(7, 9, 30, pink[0])
    cv.box(10, 28, 11, 30, pink[3], pink[0])
    cv.px(10, 28, pink[5])

    return cv.save("mo2k-c03-yoga-mat-corner")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-display-shelf-fig (2x1 = 32x16, Class B)
# Stepped clear acrylic desktop display riser showcasing cute miniature collectible figurines
# ---------------------------------------------------------------------------
def gen_display_shelf_fig() -> Path:
    cv = Canvas(32, 16)
    white = R["white"]
    cwhite = R["coolwhite"]
    glass = R["glass"]
    tile = R["tile"]
    pink = R["pink"]
    kinari = R["kinari"]
    yellow = R["yellow"]
    green = R["green"]
    teal = R["teal"]
    blue = R["blue"]
    red = R["red"]
    orange = R["orange"]
    kuro = R["kuro"]
    cream = R["cream"]
    ink = R["ink"]

    # Translucent acrylic contact shadow
    cv.hline(2, 29, 15, tile[1])
    for sx in (1, 2, 15, 16, 29, 30):
        cv.px(sx, 15, ink[0])

    # --- 2-Tier Clear Icy-Cyan Acrylic Stepped Riser (x=1..30, y=6..14) ---
    # Side transparent acrylic panel legs
    cv.rect(1, 7, 2, 14, glass[4])
    cv.vline(1, 7, 14, tile[1])
    cv.vline(2, 7, 14, glass[6])
    cv.rect(29, 7, 30, 14, glass[4])
    cv.vline(29, 7, 14, glass[6])
    cv.vline(30, 7, 14, tile[1])
    cv.rect(15, 13, 16, 14, glass[4])

    # Upper back acrylic step (x=2..29, y=6..9) — frosty cyan deck + white polished edge!
    cv.hline(2, 29, 6, tile[2])
    cv.hline(2, 29, 7, glass[5])
    cv.hline(2, 29, 8, cwhite[4])
    cv.hline(2, 29, 9, white[6])       # razor-crisp polished acrylic front edge!

    # Lower front acrylic step (x=1..30, y=10..13)
    cv.hline(2, 29, 10, glass[3])      # translucent vertical step riser shadow
    cv.hline(2, 29, 11, glass[5])
    cv.hline(2, 29, 12, cwhite[4])
    cv.hline(1, 30, 13, white[6])      # razor-crisp polished front edge!
    cv.hline(3, 14, 14, tile[2])
    cv.hline(17, 28, 14, tile[2])

    # --- Back Row: 4 Cute Miniature Collectibles on Upper Step (y=1..8) ---
    # 1) Pastel-Pink Bunny Chibi (x=3..5, y=1..8)
    cv.vline(3, 1, 2, pink[4])
    cv.vline(5, 1, 2, pink[4])
    cv.px(3, 1, pink[5])
    cv.px(5, 1, pink[5])
    cv.rect(3, 3, 5, 4, kinari[5])
    cv.px(3, 4, ink[1])
    cv.px(5, 4, ink[1])
    cv.rect(3, 5, 5, 7, pink[3])
    cv.px(4, 5, white[6])
    cv.hline(3, 5, 8, cwhite[2])

    # 2) White-Gold Space Robot (x=10..13, y=2..8)
    cv.rect(10, 2, 13, 4, white[6])
    cv.hline(11, 12, 3, R["navy"][1])
    cv.px(11, 3, glass[5])
    cv.rect(10, 5, 13, 6, yellow[4])
    cv.px(11, 5, red[4])
    cv.px(10, 7, cwhite[3])
    cv.px(13, 7, cwhite[3])
    cv.hline(10, 13, 8, cwhite[2])

    # 3) Crowned Mint Frog / Dino Mascot (x=17..20, y=1..8)
    cv.px(18, 1, yellow[5])
    cv.px(19, 1, yellow[4])
    cv.rect(17, 2, 20, 4, green[4])
    cv.px(17, 3, ink[0])
    cv.px(20, 3, ink[0])
    cv.rect(17, 5, 20, 7, green[3])
    cv.rect(18, 5, 19, 6, cream[6])
    cv.hline(17, 20, 8, cwhite[2])

    # 4) Azure Wizard Hero (x=24..28, y=1..8)
    cv.px(26, 1, blue[4])
    cv.hline(25, 27, 2, blue[3])
    cv.hline(24, 28, 3, yellow[4])
    cv.rect(25, 4, 27, 4, kinari[5])
    cv.px(25, 4, ink[1])
    cv.px(27, 4, ink[1])
    cv.rect(25, 5, 28, 7, red[3])
    cv.px(26, 5, blue[4])
    cv.hline(25, 27, 8, cwhite[2])

    # --- Front Row: 3 Staggered Collectibles on Lower Step (y=5..12) ---
    # 5) Lucky Calico Cat (x=6..8, y=5..12)
    cv.px(6, 5, orange[4])
    cv.px(8, 5, kuro[2])
    cv.rect(6, 6, 8, 8, white[6])
    cv.px(6, 7, ink[0])
    cv.px(8, 7, ink[0])
    cv.hline(6, 8, 9, red[4])
    cv.px(7, 9, yellow[5])
    cv.rect(6, 10, 8, 11, white[6])
    cv.px(8, 10, orange[4])
    cv.hline(6, 8, 12, cwhite[2])

    # 6) Golden Twin-Tail Star Idol (x=13..17, y=5..12)
    cv.hline(14, 16, 5, yellow[5])
    cv.vline(13, 6, 9, yellow[4])
    cv.vline(17, 6, 9, yellow[4])
    cv.rect(14, 6, 16, 7, kinari[5])
    cv.px(14, 7, blue[2])
    cv.px(16, 7, blue[2])
    cv.rect(14, 8, 16, 10, teal[4])
    cv.px(15, 8, white[6])
    cv.px(14, 11, kinari[4])
    cv.px(16, 11, kinari[4])
    cv.hline(14, 16, 12, pink[4])

    # 7) Plump Tuxedo Penguin Mascot (x=21..24, y=6..12)
    cv.hline(22, 23, 6, kuro[2])
    cv.rect(21, 7, 24, 11, kuro[1])
    cv.px(21, 7, white[6])
    cv.px(24, 7, white[6])
    cv.hline(22, 23, 8, orange[4])
    cv.rect(22, 9, 23, 11, white[6])
    cv.px(21, 12, orange[4])
    cv.px(24, 12, orange[4])

    return cv.save("mo2k-c03-display-shelf-fig")


# ---------------------------------------------------------------------------
# 4x QA Preview Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x(paths: list[Path]) -> Path:
    cols = 5
    rows = 2
    cell_w = 224
    cell_h = 236
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(44, 50, 64, 255),
            outline=(76, 86, 108, 255),
        )
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        short = p.stem.replace("mo2k-c03-", "")
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {short} ({w}x{h})", fill=(235, 240, 250, 255))

        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 24 + ((cell_h - 30) - scaled.height) // 2

        for cy in range(0, scaled.height, 8):
            for cx in range(0, scaled.width, 8):
                bg = (56, 62, 78, 255) if ((cx // 8) + (cy // 8)) % 2 == 0 else (48, 54, 68, 255)
                draw.rectangle(
                    [px + cx, py + cy, min(px + scaled.width - 1, px + cx + 7), min(py + scaled.height - 1, py + cy + 7)],
                    fill=bg,
                )
        sheet.alpha_composite(scaled, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        gen_synth_keyboard_std(),
        gen_electric_guitar_r(),
        gen_easel_painting(),
        gen_sewing_desk(),
        gen_model_kit_desk(),
        gen_camera_dry_cab(),
        gen_vinyl_crate_floor(),
        gen_telescope_tripod(),
        gen_yoga_mat_corner(),
        gen_display_shelf_fig(),
    ]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x preview sheet: {preview}")


if __name__ == "__main__":
    main()
