#!/usr/bin/env python3
"""1-pass Carbon Medium generator for c16_cyberpunk_in1 (6 cyberpunk interior machines & booths).

Rules enforced:
- True 3/4 top-down perspective (30-40%+ visible top planes, rich gunmetal/slate/chrome/cedar/burgundy shading).
- Material-tinted outlines (ZERO #000000 pixels).
- 100% locked palette from harness/object-gen-v2/palettes/fable-city.json + strict binary alpha (0 or 255).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [CLEAR] * (w * h)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y * self.w + x] = c

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y * self.w + x][3] == 0:
            self.buf[y * self.w + x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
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

    def cast_ground_shadow(self, y_min: int, dx_max: int = 2, dy_max: int = 2) -> None:
        """Cast opaque 2-tone ground shadow (ink[0] core, asphalt[0] soft outer rim) below/right of base."""
        snap = list(self.buf)
        ink0 = P["ink"][0]
        asp0 = P["asphalt"][0]
        for y in range(y_min, self.h):
            for x in range(self.w):
                if snap[y * self.w + x][3] == 255:
                    for oy in range(0, dy_max + 1):
                        for ox in range(0, dx_max + 1):
                            if ox == 0 and oy == 0:
                                continue
                            col = ink0 if (ox <= 1 and oy <= 1) else asp0
                            self.px_under(x + ox, y + oy, col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        out = OUT_DIR / name
        im.save(out, format="PNG")
        return out


# ---------------------------------------------------------------------------
# 1. cp-ogv2-in-corp-reception-desk.png (64x32, 4x2)
# ---------------------------------------------------------------------------
def build_corp_reception_desk() -> Path:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    kawara = P["kawara"]
    glass = P["glass"]
    teal = P["teal"]
    white = P["white"]
    cool = P["coolwhite"]
    blue = P["blue"]
    green = P["green"]
    yellow = P["yellow"]
    cream = P["cream"]

    # Architectural chamfered desk countertop (y=6..16, 11px = 34.4% height)
    for y in range(6, 17):
        if y <= 9:
            inset = 10 - y  # 4, 3, 2, 1
        elif y == 16:
            inset = 2
        else:
            inset = 1
        x0 = 2 + inset
        x1 = 59 - inset
        for x in range(x0, x1 + 1):
            # Outline on outer perimeter
            if y == 6 or x == x0 or x == x1:
                c.px(x, y, steel[1] if (x < 14 or x > 47) else kuro[1])
                continue
            if y == 15:
                # Bright 3/4 front countertop bullnose highlight
                if x < 14 or x > 47:
                    c.px(x, y, steel[6] if x < 30 else steel[5])
                else:
                    c.px(x, y, kawara[6] if 18 <= x <= 43 else kawara[5])
                continue
            if y == 16:
                # Bullnose lower bevel
                c.px(x, y, steel[2] if (x < 14 or x > 47) else kuro[2])
                continue

            # Top plane material: brushed steel side wings + polished dark-slate center inlay
            if x < 13 or x > 48:
                # Brushed titanium/steel wing
                base_idx = 5 if (x < 13 and (x + y) % 4 != 0) else 4
                if x > 48:
                    base_idx = 4 if (x + y) % 3 != 0 else 3
                if y == 7:
                    base_idx = min(6, base_idx + 1)
                c.px(x, y, steel[base_idx])
            elif x == 13 or x == 48:
                # Chrome inlay divider seam
                c.px(x, y, steel[2] if x == 13 else steel[5])
            else:
                # Polished dark-slate inlay with diagonal specular sheen
                diag = x + y * 2
                if diag in (34, 35, 52, 53):
                    col = kawara[4]
                elif diag in (33, 36, 54):
                    col = kuro[4]
                elif y <= 8:
                    col = kuro[3]
                else:
                    col = kuro[2] if (x + y) % 5 == 0 else kuro[3]
                c.px(x, y, col)

    # Front fascia & curved brushed-steel corner pilasters (y=17..28)
    for y in range(17, 29):
        inset = 2 if y < 27 else 4
        x0 = 2 + inset
        x1 = 59 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                c.px(x, y, kuro[0])
                continue
            if y >= 27:
                # Recessed dark plinth toe-kick
                c.px(x, y, kuro[1] if (x % 6 == 0 and y == 27) else kuro[0])
                continue
            # Left brushed-steel curved pilaster (x=5..11)
            if x <= 11:
                cyl = [steel[2], steel[4], steel[6], steel[5], steel[4], steel[3], steel[1]][x - 5]
                if y == 17:
                    cyl = steel[1]
                c.px(x, y, cyl)
                continue
            # Right brushed-steel curved pilaster (x=50..56)
            if x >= 50:
                cyl = [steel[2], steel[4], steel[5], steel[4], steel[3], steel[2], steel[1]][x - 50]
                if y == 17:
                    cyl = steel[1]
                c.px(x, y, cyl)
                continue

            # Center recessed metallic fascia (x=12..49, y=17..26)
            if y == 17:
                c.px(x, y, kuro[0])  # Counter overhang shadow
            elif y == 18:
                c.px(x, y, kuro[1])
            elif y == 19:
                # Restrained architectural cyan strip
                dist_c = abs(x - 30.5)
                if dist_c < 4:
                    c.px(x, y, glass[6])
                elif dist_c < 12:
                    c.px(x, y, teal[4] if x % 2 == 0 else glass[5])
                else:
                    c.px(x, y, glass[4] if dist_c < 17 else glass[3])
            elif y == 20:
                c.px(x, y, kawara[2] if abs(x - 30.5) < 12 else kuro[1])
            else:
                # Ribbed vertical metallic fluting (y=21..26)
                if 27 <= x <= 34 and 21 <= y <= 25:
                    # Center corporate brushed-chrome emblem plate
                    if x in (27, 34) or y in (21, 25):
                        c.px(x, y, kuro[1])
                    else:
                        c.px(x, y, kuro[2])
                else:
                    rib = (x - 12) % 3
                    if rib == 0:
                        c.px(x, y, kuro[1])
                    elif rib == 1:
                        c.px(x, y, kawara[3] if y <= 23 else kuro[3])
                    else:
                        c.px(x, y, kuro[2])

    # Corporate chevron-diamond insignia on center plaque
    for dx, dy, col in [
        (30, 22, steel[6]), (31, 22, steel[5]),
        (29, 23, steel[6]), (30, 23, glass[5]), (31, 23, glass[4]), (32, 23, steel[4]),
        (30, 24, steel[4]), (31, 24, steel[3]),
    ]:
        c.px(dx, dy, col)

    # Twin curved cyan holo-monitors on sleek stands (left x=16..28, right x=33..45)
    for mx0 in (16, 33):
        mx1 = mx0 + 12
        mcx = mx0 + 6
        # Desk stand base + shadow & soft cyan screen bounce on polished slate
        c.hline(mcx - 2, mcx + 2, 12, kuro[1])
        c.hline(mcx - 1, mcx + 1, 11, steel[4])
        c.px(mcx, 11, steel[5])
        for gx in range(mx0 + 1, mx1):
            if c.get(gx, 13)[3] == 255:
                c.px(gx, 13, glass[3] if abs(gx - mcx) <= 3 else kawara[3])

        # Curved holo screen (y=2..10, outer wings drop 1px for curved 3/4 wrap)
        for x in range(mx0, mx1 + 1):
            curve = 1 if (x <= mx0 + 2 or x >= mx1 - 2) else 0
            yt = 2 + curve
            yb = 9 + curve
            for y in range(yt, yb + 1):
                if x == mx0 or x == mx1:
                    c.px(x, y, glass[4] if y < yb else glass[2])
                elif y == yt:
                    c.px(x, y, glass[6] if x < mcx + 2 else glass[5])
                elif y == yb:
                    c.px(x, y, glass[1])
                else:
                    # Translucent cyan holo glass interior + crisp UI telemetry lines
                    if y == yt + 2 and mx0 + 2 <= x <= mx1 - 3:
                        c.px(x, y, teal[5] if x % 2 == 0 else glass[5])
                    elif y == yt + 4 and mx0 + 2 <= x <= mx1 - 4:
                        c.px(x, y, yellow[4] if x == mx0 + 3 else glass[6])
                    elif (x + y) % 4 == 0:
                        c.px(x, y, glass[4])
                    else:
                        c.px(x, y, glass[2] if y >= yb - 2 else glass[3])
        # Rear titanium spine visible through center
        c.vline(mcx, 5, 11, steel[3])
        c.px(mcx - 1, 10, steel[5])

    # Keycard dock on left wing (x=7..12, y=8..14)
    c.rect(7, 11, 12, 13, kuro[1])
    c.hline(7, 11, 11, steel[3])
    c.px(8, 12, green[4])
    c.px(11, 12, teal[4])
    # Upright white/blue keycard inserted into slot
    c.rect(9, 8, 10, 11, white[6])
    c.px(10, 8, cool[4])
    c.hline(9, 10, 9, blue[3])
    c.px(12, 13, kuro[0])

    # Minimalist cantilever desk lamp on right wing (x=49..55, y=3..13)
    # Warm light pool on countertop first
    for lx, ly, lcol in [
        (50, 11, cream[4]), (51, 11, cream[4]), (49, 12, cream[3]),
        (50, 12, cream[5]), (51, 12, cream[4]), (52, 12, cream[3]),
    ]:
        c.px(lx, ly, lcol)
    # Weighted base & chrome cantilever arm
    c.rect(52, 11, 55, 13, steel[2])
    c.hline(52, 54, 11, steel[5])
    c.line(54, 10, 55, 4, steel[4])
    c.line(53, 10, 54, 4, steel[5])
    # Lamp head + warm LED underside
    c.hline(49, 55, 3, steel[6])
    c.hline(49, 54, 4, yellow[5])
    c.px(48, 3, steel[2])
    c.px(55, 4, steel[3])

    c.cast_ground_shadow(y_min=22, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-corp-reception-desk.png")


# ---------------------------------------------------------------------------
# 2. cp-ogv2-in-dj-turntable-booth.png (64x32, 4x2)
# ---------------------------------------------------------------------------
def build_dj_turntable_booth() -> Path:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    asp = P["asphalt"]
    glass = P["glass"]
    navy = P["navy"]
    teal = P["teal"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    green = P["green"]
    white = P["white"]
    cool = P["coolwhite"]

    # Raised rear stage glare-hood / monitor bridge (y=2..4, x=5..56)
    c.rect(5, 2, 56, 4, kuro[1])
    c.hline(6, 55, 2, steel[4])
    c.hline(6, 55, 3, kuro[2])
    c.px(5, 2, steel[1])
    c.px(56, 2, steel[1])
    # Small rear stage tally lights
    c.px(9, 3, orange[4])
    c.px(52, 3, teal[4])

    # Sloped 3/4 dark-metal DJ console top (y=4..16, x=3..58 — 13px visible top plane = 40.6%!)
    for y in range(4, 17):
        inset = 2 if y == 4 else (1 if y in (5, 16) else 0)
        x0 = 3 + inset
        x1 = 58 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, steel[1] if y < 15 else kuro[0])
            elif y == 15:
                # Front padded/brushed bullnose rail
                c.px(x, y, steel[5] if 6 <= x <= 55 else steel[4])
            elif y == 16:
                c.px(x, y, kuro[1])
            elif x <= x0 + 2:
                c.px(x, y, steel[5] if x == x0 + 1 else steel[3])
            elif x >= x1 - 2:
                c.px(x, y, steel[4] if x == x1 - 2 else steel[2])
            else:
                c.px(x, y, kuro[2] if (x + y) % 6 != 0 else asp[2])

    # Twin glowing vinyl/holo turntables (left cx=17.5, right cx=44.5, cy=10.0)
    for idx, cx in enumerate((17.5, 44.5)):
        cy = 10.0
        rx, ry = 6.6, 4.1
        # Platter recessed bezel + vinyl grooves + glowing holo-strobe ring
        for y in range(5, 15):
            for x in range(int(cx - 8), int(cx + 9)):
                nd = math.hypot((x - cx) / rx, (y - cy) / ry)
                if nd <= 1.08:
                    if nd > 0.90:
                        # Outer glowing holo-platter strobe ring
                        if (x + y) % 2 == 0:
                            c.px(x, y, glass[6] if y <= cy else glass[5])
                        else:
                            c.px(x, y, teal[4] if idx == 0 else glass[4])
                    elif nd > 0.76:
                        c.px(x, y, kuro[0])
                    elif nd > 0.34:
                        # Vinyl record with NW-SE diagonal sheen
                        sheen = abs((x - cx) - (y - cy) * 1.4) < 1.1
                        c.px(x, y, kuro[4] if sheen else (kuro[2] if nd > 0.55 else kuro[1]))
                    else:
                        # Glowing center vinyl cue label + spindle
                        if abs(x - cx) < 0.7 and abs(y - cy) < 0.7:
                            c.px(x, y, white[6])
                        else:
                            c.px(x, y, orange[4] if idx == 0 else teal[4])
        # Chrome S-tonearm & counterweight on right side of platter
        tx = int(cx + 7)
        c.rect(tx, 6, tx + 1, 7, steel[5])
        c.vline(tx, 8, 11, steel[6])
        c.px(tx - 1, 11, steel[5])
        c.px(tx - 2, 11, yellow[4])  # Stylus cartridge glint
        # Pitch slider & start/cue pads
        c.vline(tx + 1, 10, 13, kuro[0])
        c.px(tx + 1, 11 + idx, white[5])
        px0 = int(cx - 6)
        c.px(px0, 13, green[4])
        c.px(px0 + 1, 13, orange[4])

    # Center 4-channel club mixer (x=27..35, y=5..14)
    c.rect(27, 5, 35, 14, kuro[1])
    c.frame(27, 5, 35, 14, steel[2])
    # Rotary EQ knobs
    for kx in (28, 30, 32, 34):
        c.px(kx, 6, steel[5])
        c.px(kx, 7, steel[4])
    # Center stereo LED VU meter
    for vy, vcol in [(6, red[4]), (7, yellow[4]), (8, green[4]), (9, green[3])]:
        c.px(31, vy, vcol)
    # 4 vertical channel faders + horizontal crossfader
    for fx, fpos in [(28, 10), (30, 11), (32, 10), (34, 11)]:
        c.vline(fx, 9, 12, kuro[0])
        c.px(fx, fpos, cool[5])
    c.hline(29, 33, 13, kuro[0])
    c.px(31, 13, white[6])

    # Resting DJ headphones on left deck corner (x=5..10, y=9..14)
    c.hline(6, 9, 9, kuro[0])
    c.hline(6, 9, 10, steel[4])
    c.px(5, 10, kuro[0])
    c.px(10, 10, kuro[0])
    # Twin cushioned earcups
    c.rect(5, 11, 7, 13, kuro[1])
    c.px(6, 12, orange[3])
    c.rect(8, 12, 10, 14, kuro[1])
    c.px(9, 13, orange[3])
    # Coiled headphone cord
    c.px(8, 15, kuro[0])
    c.px(9, 15, kuro[1])

    # Front cabinet: flight-case armor + equalizer + twin subwoofer grilles (y=17..29, x=3..58)
    c.rect(3, 17, 58, 28, kuro[1])
    c.frame(3, 17, 58, 28, kuro[0])
    # Brushed-steel road-case corner brackets
    for bx in (3, 56):
        c.rect(bx, 17, bx + 2, 19, steel[4])
        c.px(bx + 1, 17, steel[6])
        c.rect(bx, 26, bx + 2, 28, steel[3])
        c.px(bx + 1, 27, steel[5])
    # Recessed dark kick-plinth (y=28..29)
    c.rect(5, 28, 56, 29, kuro[0])
    c.hline(6, 55, 28, kuro[1])

    # Left (x=7..18) & Right (x=43..54) subwoofer bays (y=18..27)
    for sx0 in (7, 43):
        sx1 = sx0 + 11
        scx, scy = sx0 + 5.5, 22.5
        c.rect(sx0, 18, sx1, 27, kuro[0])
        c.frame(sx0, 18, sx1, 27, steel[2])
        # Corner hex screws
        for hx, hy in [(sx0 + 1, 19), (sx1 - 1, 19), (sx0 + 1, 26), (sx1 - 1, 26)]:
            c.px(hx, hy, steel[4])
        # Circular woofer driver & cone inside mesh grille
        for y in range(19, 27):
            for x in range(sx0 + 1, sx1):
                r = math.hypot(x - scx, y - scy)
                if r <= 1.3:
                    c.px(x, y, steel[5] if (x <= scx and y <= scy) else steel[3])
                elif r <= 3.1:
                    c.px(x, y, kuro[2] if (x + y) % 2 == 0 else kuro[1])
                elif r <= 4.1:
                    c.px(x, y, steel[3] if y < scy else steel[2])
                elif (x + y) % 2 == 0 and (hx != x):
                    c.px(x, y, asp[1])

    # Center sound-wave equalizer panel (x=20..41, y=18..27)
    c.rect(20, 18, 41, 27, steel[2])
    c.hline(20, 41, 18, steel[4])
    c.rect(21, 19, 40, 26, navy[0])
    # 9 spectrum-analyzer bars (2px wide with 0px/1px dark separation)
    heights = [2, 4, 6, 5, 3, 7, 5, 4, 2]
    for bi, bh in enumerate(heights):
        bx = 22 + bi * 2
        for step in range(bh):
            by = 25 - step
            if step >= 5:
                bcol = red[4]
            elif step >= 3:
                bcol = orange[4] if step == 4 else yellow[4]
            elif step >= 1:
                bcol = glass[5] if step == 2 else teal[4]
            else:
                bcol = teal[3]
            c.px(bx, by, bcol)
        # Subtle dark scanline/grid between columns
        if bx + 1 <= 39:
            c.vline(bx + 1, 19, 25, glass[0])

    c.cast_ground_shadow(y_min=22, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-dj-turntable-booth.png")


# ---------------------------------------------------------------------------
# 3. cp-ogv2-in-cryo-med-pod.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_cryo_med_pod() -> Path:
    c = Canvas(32, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    teal = P["teal"]
    tile = P["tile"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    green = P["green"]

    # Side corrugated cooling hoses curving from top cap down into stepped base (x=2..5 & x=24..27)
    for y in range(6, 37):
        lx = 3 if 9 <= y <= 33 else 4
        rx = 26 if 9 <= y <= 33 else 25
        rib = y % 3
        lcol = tile[4] if rib == 0 else (kuro[2] if rib == 1 else kuro[1])
        rcol = tile[3] if rib == 0 else (kuro[1] if rib == 1 else kuro[0])
        c.px(lx - 1, y, kuro[0])
        c.px(lx, y, lcol)
        c.px(lx + 1, y, steel[2] if rib == 0 else kuro[0])
        c.px(rx - 1, y, kuro[0])
        c.px(rx, y, rcol)
        c.px(rx + 1, y, kuro[0])

    # Beveled metallic top cap in 3/4 view (y=1..14 — ~30% of pod height!)
    cx = 14.5
    # Upper 3/4 elliptical lid plane (y=1..10)
    for y in range(1, 11):
        for x in range(5, 25):
            nd = math.hypot((x - cx) / 9.6, (y - 5.6) / 4.6)
            if nd <= 1.04:
                if nd > 0.88:
                    c.px(x, y, steel[1] if y < 6 else kuro[1])
                elif nd > 0.72:
                    c.px(x, y, white[6] if (x < cx and y < 6) else steel[4])
                else:
                    # Top brushed medical titanium lid surface
                    if x + y < 18:
                        c.px(x, y, cool[5])
                    elif x + y < 23:
                        c.px(x, y, cool[4])
                    else:
                        c.px(x, y, cool[3] if x < 18 else steel[4])

    # Top lid details: exhaust louvers (left) + circular pressure gauge (right) + top hose couplings
    for ly in (4, 6):
        c.hline(9, 13, ly, steel[1])
        c.hline(9, 13, ly + 1, steel[3])
    # Top hose fittings
    c.rect(6, 4, 7, 6, steel[3])
    c.px(6, 4, steel[5])
    c.rect(22, 4, 23, 6, steel[2])
    # Circular pressure gauge (x=16..20, y=3..7)
    c.rect(16, 3, 20, 7, yellow[3])
    c.px(16, 3, CLEAR if c.get(16, 3) == CLEAR else steel[3])
    c.rect(17, 4, 19, 6, white[6])
    c.px(18, 5, red[3])
    c.px(19, 4, red[4])

    # Front stepped metallic collar band (y=10..13, x=5..24)
    cyl_collar = [
        steel[0], steel[2], steel[4], steel[5], cool[5], cool[5], steel[6], steel[5],
        steel[5], steel[4], steel[4], steel[3], steel[3], steel[2], steel[2], steel[1],
        steel[1], kuro[2], kuro[1], steel[0],
    ]
    for y in range(10, 14):
        for i, col in enumerate(cyl_collar):
            x = 5 + i
            if y == 13:
                c.px(x, y, kuro[1] if 0 < i < 19 else kuro[0])
            else:
                c.px(x, y, col)
    # Collar status LEDs
    c.px(9, 11, green[4])
    c.px(11, 11, teal[5])
    c.px(19, 11, yellow[4])

    # Curved transparent cyan glass cylinder + structural struts (y=14..34, x=5..24)
    for y in range(14, 35):
        # Left & right brushed-steel clamp struts
        c.px(5, y, steel[1])
        c.px(6, y, steel[5] if y % 5 != 0 else kuro[1])
        c.px(23, y, steel[2] if y % 5 != 0 else kuro[1])
        c.px(24, y, kuro[0])

        # Cyan glass cylinder (x=7..22)
        for x in range(7, 23):
            dx = (x - 14.5) / 8.0
            # Top 3/4 elliptical liquid meniscus (y=14..16)
            if y == 14:
                c.px(x, y, glass[5] if abs(dx) < 0.65 else glass[3])
                continue
            if y == 15 and abs(dx) < 0.75:
                c.px(x, y, teal[5] if abs(dx) < 0.4 else glass[6])
                continue

            # Cylindrical cyan stasis fluid depth
            adx = abs(dx)
            if adx > 0.82:
                col = glass[1]
            elif adx > 0.60:
                col = glass[2]
            elif adx > 0.35:
                col = glass[3] if y > 26 else teal[3]
            else:
                col = teal[4] if (y < 23 and (x + y) % 2 == 0) else glass[4]
            c.px(x, y, col)

    # Inner suspended human/cyborg silhouette inside stasis fluid (x=11..18, y=17..31)
    # Head & cryo-breather mask
    c.rect(13, 17, 16, 20, tile[2])
    c.hline(14, 15, 17, tile[3])
    c.hline(14, 15, 19, glass[6])  # Breather mask
    c.vline(15, 15, 18, glass[5])  # Breather tube
    # Shoulders, chest & torso
    c.rect(11, 21, 18, 25, tile[2])
    c.px(11, 21, glass[3])
    c.px(18, 21, glass[3])
    c.rect(12, 21, 14, 24, tile[3])
    c.px(14, 23, teal[5])  # Bio-monitor chest node
    # Waist & suspended legs
    c.rect(12, 26, 17, 28, tile[2])
    c.vline(13, 29, 31, tile[2])
    c.vline(16, 29, 31, tile[1])

    # Bubbly stasis fluid & curved front glass specular reflection
    for y in range(15, 34):
        c.px(8, y, white[6] if 17 <= y <= 25 else glass[6])
        if 16 <= y <= 31 and y % 2 == 0:
            c.px(9, y, glass[5])
        if 17 <= y <= 31:
            c.px(21, y, glass[3])
    for bx, by, bcol in [
        (10, 30, glass[6]), (11, 26, white[6]), (10, 21, teal[5]),
        (19, 31, glass[6]), (19, 27, teal[5]), (20, 23, white[6]),
        (18, 18, glass[6]), (12, 32, teal[5]),
    ]:
        c.px(bx, by, bcol)

    # Stepped medical base (y=35..45, x=4..25)
    # Upper containment seal catching cyan glow
    c.hline(6, 23, 34, glass[5])
    c.px(6, 34, glass[3])
    c.px(23, 34, glass[2])
    for y in range(35, 37):
        for i, col in enumerate(cyl_collar):
            c.px(5 + i, y, col)

    # Stepped clinical white/steel pedestal (y=37..42, x=4..25)
    for y in range(37, 43):
        for x in range(4, 26):
            if x in (4, 25):
                c.px(x, y, steel[0])
            elif y == 37:
                c.px(x, y, cool[5] if x < 17 else cool[3])
            else:
                if x < 9:
                    c.px(x, y, cool[4])
                elif x < 19:
                    c.px(x, y, cool[3])
                else:
                    c.px(x, y, steel[3] if x < 23 else steel[2])

    # Medical cross emblem (x=6..8, y=38..40)
    c.px(7, 38, red[3])
    c.hline(6, 8, 39, red[3])
    c.px(7, 40, red[3])
    c.px(7, 39, white[6])

    # Recessed diagnostic vitals panel (x=11..18, y=38..41)
    c.rect(11, 38, 18, 41, glass[0])
    c.hline(12, 17, 39, teal[4])
    c.px(14, 38, green[4])
    c.px(16, 40, orange[4])
    # Caution stripe on right base
    c.px(21, 39, yellow[4])
    c.px(22, 39, kuro[1])
    c.px(23, 39, yellow[4])

    # Heavy floor flange + anchor bolts (y=43..45, x=3..26)
    c.rect(3, 43, 26, 45, kuro[1])
    c.hline(4, 25, 43, steel[4])
    c.frame(3, 43, 26, 45, kuro[0])
    for bx in (6, 12, 17, 23):
        c.px(bx, 44, steel[5])

    c.cast_ground_shadow(y_min=38, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-cryo-med-pod.png")


# ---------------------------------------------------------------------------
# 4. cp-ogv2-in-netrunner-ice-bath.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_netrunner_ice_bath() -> Path:
    c = Canvas(32, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    ibushi = P["ibushi"]
    cool = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    blue = P["blue"]
    teal = P["teal"]
    tile = P["tile"]
    green = P["green"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]

    # Right-side pressurized chill-pipe coolant canister & hoses (x=23..29, y=3..41)
    c.rect(24, 5, 28, 15, steel[3])
    c.vline(24, 5, 15, steel[1])
    c.vline(25, 5, 15, steel[5])
    c.vline(28, 5, 15, kuro[1])
    c.hline(25, 27, 5, cool[4])
    # Frost band on chiller tank + brass top valve wheel
    c.hline(25, 27, 9, glass[5])
    c.hline(25, 27, 10, glass[4])
    c.hline(25, 27, 3, yellow[4])
    c.px(26, 4, yellow[2])
    # Twin corrugated chill-pipe hoses running down right side into tub couplings
    for y in range(16, 40):
        hx = 27 if 18 <= y <= 37 else 26
        c.px(hx - 1, y, tile[1])
        c.px(hx, y, tile[4] if y % 2 == 0 else glass[4])
        c.px(hx + 1, y, kuro[0])
    # Brass side intake couplings into tub wall
    c.rect(23, 21, 25, 22, yellow[3])
    c.px(24, 21, yellow[4])
    c.rect(23, 37, 25, 38, yellow[3])
    c.px(24, 37, yellow[4])

    # Recessed steel tub body & wide 3/4 rim (x=3..23, y=10..44)
    # First paint exterior corrugated galvanized steel skirt (y=32..44, x=3..23)
    skirt_shade = [
        steel[0], steel[2], steel[4], steel[5], cool[4], steel[5], steel[5],
        steel[4], steel[4], steel[4], steel[3], steel[3], steel[3], steel[2],
        steel[2], steel[2], steel[1], steel[1], kuro[2], kuro[1], steel[0],
    ]
    for y in range(31, 45):
        for i, col in enumerate(skirt_shade):
            x = 3 + i
            if y == 44:
                if x in (3, 23):
                    continue
                c.px(x, y, kuro[0])
            elif y in (36, 41) and 0 < i < 20:
                # Riveted steel reinforcement bands
                c.px(x, y, steel[5] if i % 4 == 2 else steel[2])
            else:
                c.px(x, y, col)
    # Brass drain valve & frost condensation drips on front skirt
    c.px(19, 42, yellow[4])
    c.px(19, 43, yellow[2])
    for fx, fy in [(7, 34), (12, 35), (13, 34), (18, 34)]:
        c.px(fx, fy, glass[5])

    # Wide rounded-stadium 3/4 brushed-steel tub rim & open ice-filled interior (y=10..33, x=3..23)
    for y in range(10, 34):
        if y in (10, 33):
            rx0, rx1 = 6, 20
        elif y in (11, 32):
            rx0, rx1 = 4, 22
        else:
            rx0, rx1 = 3, 23
        for x in range(rx0, rx1 + 1):
            # Outer 1px material outline
            if y == 10 or y == 33 or x == rx0 or x == rx1:
                c.px(x, y, steel[1] if (y <= 14 and x <= 14) else steel[0])
                continue
            # Inner tub basin aperture (x=6..20, y=13..30 — 15x18 px open top!)
            in_basin = (6 <= x <= 20) and (13 <= y <= 30) and not (
                y in (13, 30) and x in (6, 20)
            )
            if not in_basin:
                # 2-3px wide beveled stainless steel rim
                if y <= 12 or x <= 5:
                    c.px(x, y, cool[5] if (x + y) < 24 else steel[5])
                elif y >= 31:
                    c.px(x, y, steel[6] if x < 15 else steel[4])
                else:
                    c.px(x, y, steel[4] if y < 22 else steel[3])
            else:
                # Inside recessed tub: 3px visible vertical north steel wall (y=13..15) + frigid ice water (y=16..30)
                if y == 13:
                    c.px(x, y, steel[1])
                elif y in (14, 15):
                    c.px(x, y, steel[3] if x < 14 else steel[2])
                else:
                    # Cold deep cyan-blue water base
                    if x in (6, 20) or y == 16:
                        c.px(x, y, glass[1])
                    elif (x + y) % 3 == 0:
                        c.px(x, y, blue[2])
                    else:
                        c.px(x, y, glass[2] if y > 24 else glass[3])

    # Rubberized netrunner neck-rest & neural socket at north tub rim (x=10..16, y=10..14)
    c.rect(10, 10, 16, 13, kuro[1])
    c.hline(11, 15, 10, kuro[3])
    c.hline(11, 15, 11, kuro[2])
    c.px(13, 12, teal[5])  # Neural link port LED

    # Faceted pale-blue & white ice cubes floating densely in the bath (y=16..29, x=7..19)
    ice_cubes = [
        (7, 17), (11, 16), (15, 17), (18, 18),
        (8, 20), (13, 20), (16, 21),
        (7, 24), (10, 23), (14, 24), (18, 24),
        (8, 27), (12, 27), (16, 28),
    ]
    for ix, iy in ice_cubes:
        c.px(ix, iy, white[6])
        c.px(ix + 1, iy, cool[5])
        c.px(ix, iy + 1, glass[6])
        c.px(ix + 1, iy + 1, glass[5])

    # Side articulated cyberdeck monitor stand (upper-left x=1..11, y=1..11)
    # Mounting clamp & arm on left tub rim
    c.rect(4, 8, 6, 11, steel[2])
    c.vline(5, 8, 11, steel[5])
    # Rugged angled cyberdeck screen housing (x=1..11, y=1..8)
    c.rect(1, 1, 11, 8, kuro[1])
    c.frame(1, 1, 11, 8, kuro[0])
    c.hline(2, 10, 1, steel[5])
    # Glowing matrix/ICE readout screen (x=2..10, y=2..6)
    c.rect(2, 2, 10, 6, glass[0])
    c.hline(3, 8, 3, teal[5])
    c.hline(3, 6, 4, green[4])
    c.px(9, 4, orange[4])
    c.hline(3, 9, 5, teal[4])
    # Mini cyberdeck keybed lip (y=7..8)
    c.hline(2, 10, 7, steel[3])
    for kx in range(3, 10, 2):
        c.px(kx, 7, cool[4])

    # Neural link cables draping from cyberdeck & headrest over the tub rim onto floor!
    # Cable bundle A: from cyberdeck (x=7, y=8) into bath & over front-left steel rim (x=6..8, y=28..42)
    for ax, ay, acol in [
        (7, 9, kuro[0]), (8, 10, red[3]), (8, 11, red[4]), (9, 12, kuro[1]),
        (9, 13, red[3]), (9, 14, kuro[0]), (9, 15, red[2]),
        # Draping out over front-left rim
        (8, 29, kuro[0]), (7, 30, red[3]), (7, 31, red[4]), (6, 32, red[3]),
        (6, 33, kuro[0]), (6, 34, red[2]), (5, 35, kuro[0]), (5, 36, red[3]),
        (5, 37, kuro[1]), (4, 38, kuro[0]), (4, 39, red[2]), (3, 40, kuro[0]),
        (2, 41, kuro[1]), (2, 42, red[3]), (3, 43, kuro[0]),
    ]:
        c.px(ax, ay, acol)

    # Cable bundle B: heavy black + amber optic neural harness draping over front-center rim (x=14..16, y=29..45)
    for bx, by, bcol in [
        (14, 29, kuro[1]), (14, 30, yellow[4]), (15, 30, kuro[0]),
        (14, 31, yellow[4]), (15, 31, kuro[1]),
        (15, 32, orange[4]), (16, 32, kuro[0]),
        (15, 33, kuro[1]), (16, 33, yellow[3]),
        (15, 34, kuro[0]), (16, 35, kuro[1]), (16, 36, yellow[3]),
        (16, 37, kuro[0]), (15, 38, kuro[1]), (15, 39, orange[3]),
        (15, 40, kuro[0]), (14, 41, kuro[1]), (14, 42, yellow[3]),
        (13, 43, kuro[0]), (12, 44, kuro[1]), (11, 45, kuro[0]), (10, 45, yellow[3]),
    ]:
        c.px(bx, by, bcol)

    c.cast_ground_shadow(y_min=38, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-netrunner-ice-bath.png")


# ---------------------------------------------------------------------------
# 5. cp-ogv2-in-vip-curved-booth.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_vip_curved_booth() -> Path:
    c = Canvas(48, 32)
    maple = P["maple"]
    aka = P["aka"]
    cha = P["cha"]
    steel = P["steel"]
    kuro = P["kuro"]
    yellow = P["yellow"]
    orange = P["orange"]
    glass = P["glass"]

    # Curved U-shaped VIP lounge booth (x=2..44, y=2..28)
    # 1) Outer brushed-steel shell & curved top trim rail
    for y in range(2, 26):
        if y == 2:
            x0, x1 = 9, 37
        elif y == 3:
            x0, x1 = 6, 40
        elif y == 4:
            x0, x1 = 4, 42
        elif y == 5:
            x0, x1 = 3, 43
        else:
            x0, x1 = 2, 44

        for x in range(x0, x1 + 1):
            # Only fill the outer U-frame (full width for y<=15, left/right wings for y>15)
            in_u = (y <= 15) or (x <= 10) or (x >= 36)
            if not in_u:
                continue
            # Outer 1px steel outline
            if y == 2 or x == x0 or x == x1:
                c.px(x, y, steel[1] if (x + y < 28) else kuro[0])
            elif y == 3 or x == x0 + 1 or x == x1 - 1:
                c.px(x, y, steel[6] if (x < 22 and y < 12) else (steel[4] if x < 34 else steel[2]))

    # 2) Plush curved deep-burgundy top leather bolster roll (3/4 top surface clearly visible!)
    # Top arch bolster (y=4..8, x=5..41) + Left armrest top (x=4..10, y=6..21) + Right armrest top (x=36..42, y=6..21)
    for y in range(4, 22):
        for x in range(4, 43):
            in_top_arch = (4 <= y <= 8) and (5 <= x <= 41) and not (y == 4 and (x < 7 or x > 39))
            in_left_arm = (6 <= y <= 21) and (4 <= x <= 10) and not (y == 21 and x in (4, 10))
            in_right_arm = (6 <= y <= 21) and (36 <= x <= 42) and not (y == 21 and x in (36, 42))
            if not (in_top_arch or in_left_arm or in_right_arm):
                continue

            # Inner seam outline separating top bolster from backrest/seat
            if (y == 8 and 10 <= x <= 36) or (x == 10 and 8 <= y <= 21) or (x == 36 and 8 <= y <= 21) or y == 21:
                c.px(x, y, maple[1])
                continue

            # Rich burgundy/oxblood rounded bolster shading (NW warm leather sheen, ZERO magenta!)
            if (y in (5, 6) and 8 <= x <= 28) or (x in (5, 6) and 7 <= y <= 16):
                c.px(x, y, aka[5] if (x + y) % 3 != 0 else aka[4])
            elif y == 4 or x == 4 or (37 <= x <= 39 and y <= 14):
                c.px(x, y, aka[4] if x < 32 else maple[3])
            else:
                c.px(x, y, maple[3] if x < 34 else maple[2])

    # Inlaid brushed-steel drink coasters on front of left & right armrests
    for cx0 in (6, 38):
        c.rect(cx0, 17, cx0 + 2, 19, steel[2])
        c.px(cx0 + 1, 17, steel[5])
        c.px(cx0 + 1, 18, glass[5])  # Chilled lounge glass glint

    # 3) Diamond-tufted deep-burgundy inner backrest (y=9..15, x=11..35)
    for y in range(9, 16):
        for x in range(11, 36):
            if y == 15:
                c.px(x, y, maple[0])  # Deep backrest-to-seat crease
                continue
            # Tufting channels every 5px + diagonal diamond creases
            dx_mod = (x - 11) % 5
            if dx_mod == 0:
                c.px(x, y, maple[0] if y >= 11 else maple[1])
            elif y == 12 and dx_mod == 2:
                # Subtle antique-brass tuft button
                c.px(x, y, yellow[3])
            elif (dx_mod in (1, 4) and y in (10, 14)):
                c.px(x, y, maple[1])
            else:
                # Plump burgundy leather pillow tuft
                c.px(x, y, aka[3] if (y <= 11 and x < 30) else maple[3] if y <= 13 else maple[2])

    # 4) Broad curved plush burgundy seat cushions clearly visible from 3/4 above (y=16..23, x=11..35)
    for y in range(16, 24):
        for x in range(11, 36):
            # Cushion wedge seams at x=17, 23, 29
            if x in (17, 23, 29) and y < 23:
                c.px(x, y, maple[1] if y < 21 else maple[0])
                continue
            if y == 16:
                c.px(x, y, maple[1])
            elif y in (21, 22):
                # Plump front bullnose leather roll catching lounge light
                c.px(x, y, aka[4] if (y == 21 and x not in (11, 35)) else maple[3])
            elif y == 23:
                c.px(x, y, maple[0])
            else:
                c.px(x, y, aka[3] if (y in (18, 19) and (x + y) % 4 != 0) else maple[2])

    # 5) Front armrest drums (left x=3..10, right x=36..43, y=22..27)
    for ax0 in (3, 36):
        ax1 = ax0 + 7
        for y in range(22, 28):
            for x in range(ax0, ax1 + 1):
                if x in (ax0, ax1) or y == 27:
                    c.px(x, y, kuro[0])
                elif x in (ax0 + 1, ax1 - 1) or y == 22:
                    c.px(x, y, steel[4] if x <= ax0 + 3 else steel[2])
                else:
                    c.px(x, y, maple[2] if y <= 24 else maple[1])

    # 6) Recessed brushed-steel kickbase + subtle warm amber lounge underglow (y=24..28, x=11..35)
    for x in range(11, 36):
        c.px(x, 24, kuro[1])
        c.px(x, 25, steel[2] if x % 4 != 0 else steel[3])
        # Subtle warm amber underglow strip at y=26
        dist = abs(x - 23)
        if dist <= 4:
            c.px(x, 26, yellow[4] if x % 2 == 0 else orange[4])
        elif dist <= 9:
            c.px(x, 26, orange[3])
        else:
            c.px(x, 26, orange[2])
        # Soft muted warm bronze floor bounce at y=27 + dark base line at y=28
        c.px(x, 27, cha[3] if dist <= 6 else cha[2])
        c.px(x, 28, cha[0])

    c.cast_ground_shadow(y_min=23, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-vip-curved-booth.png")


# ---------------------------------------------------------------------------
# 6. cp-ogv2-in-alley-ramen-counter.png (64x32, 4x2)
# ---------------------------------------------------------------------------
def build_alley_ramen_counter() -> Path:
    c = Canvas(64, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    straw = P["straw"]
    white = P["white"]
    cool = P["coolwhite"]
    blue = P["blue"]
    red = P["red"]
    aka = P["aka"]
    orange = P["orange"]
    yellow = P["yellow"]
    foliage = P["foliage"]
    pink = P["pink"]
    brick = P["brick"]
    teal = P["teal"]
    glass = P["glass"]
    steel = P["steel"]
    kuro = P["kuro"]
    pave = P["pavement"]

    # 1) Weathered cedar countertop (y=6..16, x=2..59 — 11px = 34.4% height!)
    for y in range(6, 17):
        for x in range(2, 60):
            if y == 6 or x in (2, 59):
                c.px(x, y, wood[1] if y < 15 else dwood[0])
                continue
            if y == 15:
                # Sunlit weathered cedar front bullnose edge
                if x in (3, 58):
                    c.px(x, y, wood[4])  # End-grain corner
                else:
                    c.px(x, y, cedar[6] if (12 <= x <= 48 and x % 9 != 0) else cedar[5])
                continue
            if y == 16:
                c.px(x, y, wood[2] if x not in (3, 58) else wood[1])
                continue

            # 3 horizontal weathered cedar planks (seams at y=9 and y=12)
            if y in (9, 12):
                c.px(x, y, cedar[2] if (x + y) % 7 != 0 else wood[3])
            else:
                # Warm cedar wood grain + subtle worn lighter spots where diners eat
                grain = (x * 3 + y * 5) % 11
                in_eat_zone = (9 <= x <= 21) or (36 <= x <= 49)
                if grain == 0:
                    c.px(x, y, cedar[3])
                elif in_eat_zone and grain in (2, 3, 5):
                    c.px(x, y, cedar[5])
                else:
                    c.px(x, y, cedar[4] if y < 13 else cedar[5])

    # 2) Paneled lower wood counter + cyberpunk alley utility bay + foot rail (y=17..29, x=3..58)
    c.rect(3, 17, 58, 28, dwood[1])
    c.frame(3, 17, 58, 28, dwood[0])
    c.hline(4, 57, 17, dwood[0])  # Deep overhang shadow under cedar slab

    # Timber vertical stiles at x=4..5, 17..18, 30..31, 43..44, 56..57
    for sx in (4, 17, 30, 43, 56):
        c.vline(sx, 18, 27, wood[3])
        c.vline(sx + 1, 18, 27, wood[2])

    # 3 recessed slatted cedar bays (bays 1..3: x=6..16, 19..29, 32..42)
    for bx0 in (6, 19, 32):
        c.hline(bx0, bx0 + 10, 18, dwood[0])
        for y in range(19, 25):
            for x in range(bx0, bx0 + 11):
                slat = (x - bx0) % 3
                if slat == 0:
                    c.px(x, y, dwood[2])
                elif slat == 1:
                    c.px(x, y, cedar[2] if y <= 21 else wood[3])
                else:
                    c.px(x, y, wood[2])

    # Bay 4 (x=45..55, y=18..24): Cyberpunk back-alley weathered steel utility louver & amber pilot LED
    c.rect(45, 18, 55, 24, kuro[1])
    c.frame(45, 18, 55, 24, steel[1])
    for ly in (20, 22):
        c.hline(47, 52, ly, steel[3])
    c.px(54, 19, orange[4])  # Warm amber pilot LED
    c.px(54, 20, yellow[3])
    # Small brass conduit pipe at right base
    c.vline(55, 21, 24, yellow[2])

    # Weathered stone threshold sill at y=29 (x=3..58)
    for x in range(3, 59):
        c.px(x, 29, pave[0] if x in (3, 58) else (pave[2] if x % 8 != 0 else pave[1]))

    # Brushed steel/iron foot rail mounted on brackets (y=25..27, x=4..57)
    c.hline(4, 57, 27, dwood[0])  # Cast shadow from foot rail onto kickplate
    for brx in (8, 22, 38, 52):
        c.rect(brx, 24, brx + 1, 26, kuro[1])
    c.hline(4, 57, 25, steel[5])
    c.hline(4, 57, 26, steel[2])
    c.px(4, 25, steel[2])
    c.px(57, 25, steel[1])

    # 3) Countertop props: Two steaming ceramic ramen bowls, chopsticks, red napkin box & spice shakers!
    def draw_ramen_bowl(bx: int, by: int, rim_col: RGBA, steam_y0: int) -> None:
        # Contact shadow on cedar top
        c.hline(bx + 2, bx + 8, by + 6, wood[1])
        c.px(bx + 9, by + 5, wood[1])
        # Ceramic bowl outer body (10x6 px 3/4 ellipse)
        c.hline(bx + 2, bx + 7, by, white[5])
        c.hline(bx + 1, bx + 8, by + 1, white[6])
        c.hline(bx, bx + 9, by + 2, white[6])
        c.hline(bx, bx + 9, by + 3, white[4])
        c.hline(bx + 1, bx + 8, by + 4, rim_col)
        c.hline(bx + 2, bx + 7, by + 5, white[3])
        # Standing nori seaweed square at rear-right of bowl
        c.rect(bx + 6, by - 1, bx + 7, by + 1, foliage[0])
        c.px(bx + 6, by - 1, foliage[1])
        # Golden ramen broth interior (bx+1..bx+8, by+1..by+3)
        c.hline(bx + 2, bx + 7, by + 1, orange[3])
        c.hline(bx + 1, bx + 8, by + 2, orange[4])
        c.hline(bx + 2, bx + 7, by + 3, yellow[4])
        # Toppings: chashu pork, ajitama egg half, pink naruto swirl, chopped scallions
        c.hline(bx + 2, bx + 3, by + 2, brick[5])     # Chashu
        c.px(bx + 5, by + 1, white[6])                # Egg white
        c.px(bx + 6, by + 2, orange[4])               # Egg yolk
        c.px(bx + 4, by + 3, pink[4])                 # Naruto
        c.px(bx + 3, by + 1, foliage[5])              # Green scallions
        c.px(bx + 7, by + 2, foliage[5])
        # Delicate rising warm steam wisps
        c.px(bx + 3, steam_y0 + 2, white[6])
        c.px(bx + 2, steam_y0 + 1, cool[5])
        c.px(bx + 3, steam_y0, cool[4])
        c.px(bx + 6, steam_y0 + 2, white[6])
        c.px(bx + 7, steam_y0 + 1, cool[4])

    # Bowl 1 (left, indigo-blue rim) + chopsticks on jade rest
    draw_ramen_bowl(10, 7, blue[2], steam_y0=2)
    c.px(12, 14, teal[3])
    c.hline(11, 18, 14, straw[5])
    c.px(12, 13, teal[4])

    # Bowl 2 (right-center, crimson aka-e rim) + chopsticks on red lacquer rest
    draw_ramen_bowl(37, 8, red[2], steam_y0=3)
    c.px(48, 12, red[3])
    c.vline(48, 9, 13, straw[5])
    c.vline(49, 9, 13, straw[4])

    # Condiment tray & spice shakers (x=21..25, y=8..12)
    c.rect(21, 11, 25, 12, dwood[2])
    # Chili-oil shaker
    c.rect(22, 9, 23, 11, red[3])
    c.px(22, 9, glass[5])
    c.hline(22, 23, 8, steel[5])
    # White pepper/sesame shaker
    c.vline(24, 9, 11, white[5])
    c.px(24, 8, red[3])

    # Classic red metal napkin dispenser box (x=27..33, y=5..11) with white folded napkin peeking out
    c.rect(27, 6, 33, 11, red[2])
    c.hline(27, 32, 6, red[4])
    c.hline(27, 32, 7, red[3])
    c.vline(33, 6, 11, aka[1])
    c.hline(28, 33, 11, dwood[1])
    # White paper napkin triangle sticking out of top slot
    c.hline(29, 31, 5, white[6])
    c.hline(29, 30, 4, white[5])
    c.px(30, 3, cool[5])

    # Right end: dark-wood chopstick cylinder holder + soy-sauce bottle (x=52..57, y=4..12)
    # Bamboo chopstick tips sticking out
    for cx_s, cy_s, scol in [
        (52, 5, straw[4]), (53, 4, straw[5]), (54, 5, straw[5]), (55, 4, straw[3]),
        (52, 6, straw[3]), (53, 5, straw[4]), (54, 6, straw[4]), (55, 5, straw[4]),
    ]:
        c.px(cx_s, cy_s, scol)
    c.rect(52, 7, 55, 12, dwood[2])
    c.vline(52, 7, 12, wood[3])
    c.vline(55, 7, 12, dwood[0])
    c.hline(52, 54, 7, wood[4])
    # Ceramic soy-sauce cruet beside cylinder
    c.rect(56, 9, 57, 12, kuro[1])
    c.px(56, 9, kuro[3])
    c.px(56, 8, red[3])

    c.cast_ground_shadow(y_min=22, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-alley-ramen-counter.png")


def main() -> None:
    builders = [
        build_corp_reception_desk,
        build_dj_turntable_booth,
        build_cryo_med_pod,
        build_netrunner_ice_bath,
        build_vip_curved_booth,
        build_alley_ramen_counter,
    ]
    for fn in builders:
        out = fn()
        print(f"Generated {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
