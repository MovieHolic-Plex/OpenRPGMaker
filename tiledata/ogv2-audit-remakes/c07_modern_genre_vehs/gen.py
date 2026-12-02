#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c07_modern_genre_vehs.

Generates 6 Gold-standard 3/4 top-down RPG vehicles across:
  - hunter_gate:
      1. hg-ogv2-veh-gate-scanner-truck.png (80x32, 5x2)
      2. hg-ogv2-veh-guild-suv-black.png    (64x32, 4x2)
  - occult_zombie:
      3. oz-ogv2-veh-police-barricade-car.png (64x32, 4x2)
      4. oz-ogv2-veh-quarantine-ambulance.png (80x32, 5x2)
  - wasteland_ruins:
      5. wl-ogv2-car-rust-h.png (64x48, 4x3)
      6. wl-ogv2-van-rust.png   (80x48, 5x3)

Strictly locked to harness/object-gen-v2/palettes/fable-city.json, binary alpha (0/255),
and zero #000000 pixels.
"""
from __future__ import annotations

import json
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
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Strict integer-grid pixel canvas with locked palette & binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return CLEAR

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

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        out = OUT_DIR / filename
        im.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared 3/4 vehicle sub-assemblies (wheel arches with thickness, glass sheen,
# ground shadow) tuned to mc-prop-kr-porter-blue-r.png craftsmanship.
# ---------------------------------------------------------------------------

def draw_ground_shadow(c: Canvas, x0: int, x1: int, y_base: int, core: RGBA, rim: RGBA) -> None:
    """Opaque bottom-right 3/4 drop shadow (zero semi-transparency)."""
    c.hline(x0 + 2, x1 - 1, y_base - 2, rim)
    c.hline(x0 + 1, x1, y_base - 1, core)
    c.hline(x0 + 2, x1 + 1, y_base, core)
    c.hline(x0 + 4, x1 - 1, y_base + 1, rim)


def draw_wheel_34(
    c: Canvas,
    cx: int,
    cy: int,
    radius: int = 4,
    *,
    hub_style: str = "alloy",
    flat: bool = False,
    dusty: bool = False,
) -> None:
    """3/4 wheel well with recessed dark arch thickness + shaded tire + metallic rim."""
    arch_dark = R["kuro"][0]
    arch_lip = R["kuro"][2] if not dusty else R["soil"][1]
    tire_dark = R["kuro"][0]
    tire_mid = R["kuro"][1] if not dusty else R["stone"][0]
    tire_lit = R["asphalt"][2] if not dusty else R["soil"][2]

    # Wheel well cutout arch (1-2px recessed thickness above tire)
    aw = radius + 2
    ah = radius + (0 if flat else 1)
    for dy in range(-ah - 1, 2):
        for dx in range(-aw, aw + 1):
            d2 = (dx * dx) / float(aw * aw) + (dy * dy) / float((ah + 1) * (ah + 1))
            if d2 <= 1.0:
                c.px(cx + dx, cy + dy, arch_dark)
            elif d2 <= 1.28 and dy <= -1:
                # Upper fender lip highlight/edge
                if dy <= -ah + 1:
                    c.px(cx + dx, cy + dy, arch_lip)

    # Tire body (slightly squashed at bottom if flat)
    ry_bot = radius - 1 if flat else radius
    for dy in range(-radius, ry_bot + 1):
        for dx in range(-radius, radius + 1):
            if flat and dy == ry_bot:
                # Bulging flat sidewall at ground contact
                if abs(dx) <= radius + 1:
                    c.px(cx + dx, cy + dy, tire_mid if dx < 0 else tire_dark)
                continue
            dist2 = dx * dx + dy * dy
            if dist2 <= radius * radius + 1:
                if dx + dy <= -radius + 1:
                    col = tire_lit
                elif dx > 1 or dy > 1:
                    col = tire_dark
                else:
                    col = tire_mid
                c.px(cx + dx, cy + dy, col)
    if flat:
        c.px(cx - radius - 1, cy + ry_bot, tire_mid)
        c.px(cx + radius + 1, cy + ry_bot, tire_dark)

    # Hubcap / alloy spokes
    if hub_style == "alloy":
        c.rect(cx - 2, cy - 2, cx + 2, cy + 1, R["steel"][2])
        c.px(cx - 2, cy - 1, R["steel"][5])
        c.px(cx - 1, cy - 2, R["steel"][5])
        c.px(cx + 1, cy - 2, R["steel"][4])
        c.px(cx - 1, cy, R["steel"][4])
        c.px(cx + 1, cy + 1, R["steel"][3])
        c.px(cx, cy - 1, R["kuro"][1])  # center lug recess
    elif hub_style == "heavy":
        c.rect(cx - 2, cy - 2, cx + 2, cy + 2, R["steel"][3])
        c.px(cx - 2, cy - 2, R["steel"][1])
        c.px(cx + 2, cy - 2, R["steel"][1])
        c.px(cx - 2, cy + 2, R["steel"][1])
        c.px(cx + 2, cy + 2, R["steel"][1])
        c.px(cx - 1, cy - 1, R["steel"][5])
        c.px(cx, cy - 1, R["steel"][4])
        c.px(cx, cy, R["kuro"][1])
        c.px(cx + 1, cy + 1, R["steel"][2])
    elif hub_style == "police":
        c.rect(cx - 2, cy - 2, cx + 2, cy + 1, R["kuro"][2])
        c.px(cx - 1, cy - 1, R["steel"][5])
        c.px(cx, cy - 1, R["steel"][4])
        c.px(cx - 1, cy, R["steel"][3])
        c.px(cx + 1, cy, R["kuro"][1])
    elif hub_style == "rust":
        c.rect(cx - 2, cy - 2, cx + 2, cy + 1, R["cha"][2])
        c.px(cx - 1, cy - 1, R["steel"][3])
        c.px(cx, cy - 1, R["orange"][2])
        c.px(cx, cy, R["kuro"][0])
        c.px(cx + 1, cy, R["cha"][1])


def draw_slanted_windshield_right(
    c: Canvas,
    x_top: int,
    y_top: int,
    height: int,
    width_top: int,
    slope_num: int = 3,
    slope_den: int = 4,
    *,
    frame_col: RGBA | None = None,
    cracked: bool = False,
) -> None:
    """3/4 right-facing slanted windshield with dark interior & diagonal specular streaks."""
    fcol = frame_col or R["glass"][0]
    g0, g1, g2, g4, g5, g6 = (
        R["glass"][0],
        R["glass"][1],
        R["glass"][2],
        R["glass"][4],
        R["glass"][5],
        R["glass"][6],
    )
    for dy in range(height):
        shift = (dy * slope_num) // slope_den
        xl = x_top + max(0, shift - 2)
        xr = x_top + width_top + shift
        c.px(xl - 1, y_top + dy, fcol)
        c.px(xr + 1, y_top + dy, fcol)
        for x in range(xl, xr + 1):
            rel = (x - xl) + dy
            if dy == 0 or dy == height - 1:
                col = g0
            elif rel in (3, 4):
                col = g6 if dy < height - 2 else g5
            elif rel == 7:
                col = g5
            elif x >= xr - 1:
                col = g4
            elif dy < height // 2:
                col = g2
            else:
                col = g1
            c.px(x, y_top + dy, col)

    if cracked:
        cx = x_top + width_top // 2 + 2
        cy = y_top + height // 2
        c.px(cx, cy, R["coolwhite"][5])
        c.line(cx, cy, cx - 2, cy - 2, R["coolwhite"][4])
        c.line(cx, cy, cx + 2, cy - 1, R["glass"][6])
        c.line(cx, cy, cx - 1, cy + 2, R["coolwhite"][3])
        c.px(cx + 1, cy + 1, R["coolwhite"][4])


# ===========================================================================
# 1. hg-ogv2-veh-gate-scanner-truck.png (80x32, 5x2)
# ===========================================================================
def build_hg_gate_scanner_truck() -> Path:
    c = Canvas(80, 32)
    kw = R["kawara"]
    nv = R["navy"]
    st = R["steel"]
    kr = R["kuro"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]

    # Ground shadow (bottom-right biased, opaque)
    draw_ground_shadow(c, 5, 77, 29, R["ink"][0], kr[0])

    # --- Rear Armored Scanner Box (x=4..51) ---
    # Top outline & 3/4 sunlit roof deck (y=4..13 -> 10px roof top = 36% of body!)
    c.hline(6, 50, 4, kw[1])
    c.px(5, 5, kw[1])
    c.px(51, 5, kw[1])
    for y in range(5, 13):
        tone = kw[5] if y <= 6 else (kw[4] if y <= 10 else kw[3])
        c.hline(5, 50, y, tone)
        c.px(4, y, kw[1])
        c.px(51, y, kw[1])
    # Top-left sunlit roof bevel + structural ribs
    c.hline(6, 49, 5, kw[6])
    for rx in (12, 20, 28, 36, 44):
        c.vline(rx, 6, 11, kw[3])
        c.vline(rx + 1, 6, 11, kw[5])
    # Roof-to-wall front edge cornice (y=13)
    c.hline(4, 51, 13, kw[2])
    c.hline(5, 50, 12, kw[5])

    # Rotating Parabolic Radar Dish on left-roof (x=10..23, y=1..11)
    # Pedestal mount
    c.rect(15, 8, 19, 11, st[1])
    c.rect(16, 8, 18, 10, st[3])
    # Tilted concave dish ellipse
    dish_pts = [
        (13, 1, st[2]), (14, 1, st[3]), (15, 1, st[4]), (16, 1, st[4]), (17, 1, st[3]),
        (11, 2, st[2]), (12, 2, st[5]), (13, 2, st[6]), (14, 2, st[6]), (15, 2, st[5]), (16, 2, st[4]), (17, 2, st[3]), (18, 2, st[2]),
        (10, 3, st[1]), (11, 3, st[5]), (12, 3, st[6]), (13, 3, st[5]), (14, 3, st[4]), (15, 3, st[3]), (16, 3, st[3]), (17, 3, st[4]), (18, 3, st[5]), (19, 3, st[2]),
        (10, 4, st[1]), (11, 4, st[4]), (12, 4, st[5]), (13, 4, st[4]), (14, 4, st[3]), (15, 4, st[2]), (16, 4, st[3]), (17, 4, st[4]), (18, 4, st[5]), (19, 4, st[2]),
        (11, 5, st[1]), (12, 5, st[3]), (13, 5, st[4]), (14, 5, st[3]), (15, 5, st[3]), (16, 5, st[4]), (17, 5, st[4]), (18, 5, st[2]),
        (12, 6, st[1]), (13, 6, st[2]), (14, 6, st[3]), (15, 6, st[3]), (16, 6, st[3]), (17, 6, st[1]),
    ]
    for px_x, px_y, col in dish_pts:
        c.px(px_x, px_y, col)
    # Radar feed horn pointing up-right with cyan sensor tip
    c.line(15, 4, 20, 2, st[4])
    c.px(21, 2, tl[5])
    c.px(20, 1, gl[6])

    # Glowing Cyan Mana-Sensor Array on right-roof (x=28..47, y=3..11)
    c.rect(28, 5, 47, 10, kr[1])
    c.frame(28, 5, 47, 10, st[2])
    c.hline(29, 46, 5, st[4])
    # Three glowing mana crystal emitter bars
    for bx in (30, 36, 42):
        c.rect(bx, 4, bx + 3, 9, tl[1])
        c.rect(bx, 5, bx + 3, 8, tl[3])
        c.hline(bx + 1, bx + 2, 5, gl[6])
        c.hline(bx, bx + 3, 6, tl[5])
        c.px(bx + 1, 4, tl[4])
        c.px(bx + 2, 4, gl[5])
    # Armored conduit cable from array to cab
    c.hline(47, 51, 8, st[2])
    c.hline(47, 51, 9, kr[1])

    # Vertical side wall of scanner box (y=14..24)
    c.rect(4, 14, 51, 24, kw[2])
    c.vline(4, 13, 24, kw[0])
    c.vline(51, 13, 24, kw[0])
    c.hline(5, 50, 14, kw[3])  # upper bevel under roof overhang
    # Vertical armor panel seams
    for sx in (15, 38):
        c.vline(sx, 14, 21, kw[1])
        c.vline(sx + 1, 14, 21, kw[3])

    # Left louver generator vents (x=6..13, y=15..20)
    c.rect(6, 15, 13, 20, kr[1])
    for vy in (16, 18, 20):
        c.hline(7, 12, vy, st[3])

    # Central Mana-Wave Telemetry Screen & Emitter Pod (x=18..35, y=15..20)
    c.rect(18, 15, 35, 20, kr[0])
    c.frame(18, 15, 35, 20, st[3])
    c.rect(19, 16, 34, 19, tl[0])
    # Glowing mana waveform across display
    wave = [18, 17, 16, 18, 19, 17, 16, 17, 19, 18, 16, 17, 18, 17, 18, 18]
    for i, wy in enumerate(wave):
        c.px(19 + i, wy, tl[4] if i % 3 else gl[6])
        if wy + 1 <= 19:
            c.px(19 + i, wy + 1, tl[2])

    # Equipment locker door on right box section (x=40..49, y=15..20)
    c.frame(40, 15, 49, 20, kw[1])
    c.hline(41, 48, 15, kw[3])
    c.px(42, 18, st[5])
    c.px(43, 18, st[3])

    # Amber/Dark Diagonal Hazard Warning Stripe Skirt (y=22..23)
    for x in range(5, 51):
        stripe_on = ((x + 1) // 2) % 2 == 0
        c.px(x, 22, yl[4] if stripe_on else kr[1])
        c.px(x, 23, og[3] if stripe_on else kr[0])
    c.hline(4, 51, 24, kr[0])
    # Rear red tail lamp on left edge
    c.vline(4, 21, 23, R["red"][3])
    c.px(4, 21, og[4])

    # --- Armored Tactical Cab (x=52..76) ---
    # Cab roof top (y=6..12 -> 7px sunlit roof top!)
    c.hline(53, 65, 5, kw[1])
    for y in range(6, 13):
        xr = 65 + (y - 6) // 2
        c.hline(53, xr, y, kw[4] if y >= 8 else kw[5])
        c.px(52, y, kw[1])
    c.hline(54, 64, 6, kw[6])
    # Cab tactical amber/cyan beacon bar (x=57..63, y=4..6)
    c.rect(57, 4, 63, 5, kr[1])
    c.px(58, 4, og[4])
    c.px(59, 4, yl[5])
    c.px(61, 4, tl[4])
    c.px(62, 4, gl[6])

    # Slanted armored windshield (x=64..73, y=7..15)
    draw_slanted_windshield_right(c, 64, 7, 9, 4, slope_num=3, slope_den=4, frame_col=kw[0])

    # Short armored nose / hood top bevel (x=69..75, y=15..17)
    c.hline(69, 75, 15, kw[5])
    c.hline(69, 76, 16, kw[4])
    c.hline(70, 76, 17, kw[3])
    c.px(76, 15, kw[1])

    # Cab side door & window (x=52..76, y=13..24)
    c.rect(52, 13, 75, 24, kw[2])
    c.vline(52, 12, 24, kw[0])
    # Side cab window (x=55..65, y=12..16)
    c.rect(55, 12, 65, 16, gl[1])
    c.frame(54, 11, 66, 17, kw[0])
    c.line(56, 15, 59, 12, gl[5])
    c.line(59, 16, 63, 12, gl[4])
    # Side wing mirror
    c.rect(65, 13, 67, 16, kr[0])
    c.px(66, 14, st[3])

    # Beltline highlight + Hunter Guild cyan/gold emblem on cab door
    c.hline(53, 74, 18, kw[4])
    c.px(57, 19, st[5])  # door handle
    c.px(58, 19, kr[0])
    c.rect(61, 19, 63, 21, nv[3])
    c.px(62, 20, tl[5])  # mana crest

    # 3/4 Front Nose Wraparound: Grille, Cyan/White Headlight & Heavy Bumper (x=72..77, y=17..25)
    c.vline(76, 16, 25, kw[0])
    c.rect(73, 18, 75, 21, R["coolwhite"][5])  # LED headlight
    c.px(73, 18, og[4])  # turn indicator top
    c.px(74, 20, tl[4])  # mana-tint beam
    c.rect(72, 22, 77, 25, kr[1])  # heavy armored front bumper
    c.hline(72, 76, 22, st[3])
    c.px(75, 24, yl[4])  # fog lamp

    # Undercarriage mana-battery & chassis between wheels (x=30..53, y=24..26)
    c.rect(31, 24, 51, 26, kr[1])
    c.rect(34, 24, 43, 26, st[2])
    c.hline(35, 42, 25, tl[3])  # undercarriage stabilizer glow

    # Heavy Wheels in 3/4 Wheel Wells
    draw_wheel_34(c, 16, 25, radius=4, hub_style="heavy")
    draw_wheel_34(c, 26, 25, radius=4, hub_style="heavy")  # tandem rear axle!
    draw_wheel_34(c, 63, 25, radius=4, hub_style="heavy")

    return c.save("hg-ogv2-veh-gate-scanner-truck.png")


# ===========================================================================
# 2. hg-ogv2-veh-guild-suv-black.png (64x32, 4x2)
# ===========================================================================
def build_hg_guild_suv_black() -> Path:
    c = Canvas(64, 32)
    kr = R["kuro"]
    kw = R["kawara"]
    nv = R["navy"]
    st = R["steel"]
    gl = R["glass"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]

    # Opaque ground shadow
    draw_ground_shadow(c, 4, 60, 29, R["ink"][0], kr[0])

    # --- Broad Sunlit Roof Top (x=9..39, y=4..12 -> 9px tall roof top!) ---
    c.hline(10, 38, 4, kr[1])
    for y in range(5, 13):
        xl = 9 - (1 if y >= 9 else 0)
        xr = 39 + (y - 5) // 3
        tone = kr[4] if y <= 7 else (kr[3] if y <= 10 else kw[2])
        c.hline(xl, xr, y, tone)
        c.px(xl - 1, y, kr[0])
    # Sunlit top-left roof highlight
    c.hline(11, 37, 5, kr[5])
    # Metallic Roof Rack Rails & Crossbars
    c.hline(11, 36, 5, st[4])
    c.hline(11, 36, 11, st[3])
    for rx in (13, 21, 29):
        c.vline(rx, 5, 11, st[2])
        c.px(rx, 5, st[5])
        c.px(rx, 11, st[4])
    # Tactical Low-Profile Beacon Bar (x=31..37, y=3..5)
    c.rect(31, 3, 37, 5, kr[1])
    c.px(32, 3, tl[4])
    c.px(33, 3, gl[6])
    c.px(35, 3, og[4])
    c.px(36, 3, yl[5])

    # --- Tinted Angled Front Windshield (x=38..47, y=6..14) ---
    draw_slanted_windshield_right(c, 38, 6, 9, 4, slope_num=3, slope_den=4, frame_col=kr[0])

    # --- Broad Sculpted Armored Hood Top (x=45..58, y=11..17 -> 7px hood top!) ---
    for y in range(11, 18):
        xl = 44 + (y - 11) // 2
        xr = 56 + (1 if y >= 13 else 0) + (1 if y >= 15 else 0)
        tone = kr[4] if y <= 13 else (kw[2] if y <= 15 else kr[2])
        c.hline(xl, xr, y, tone)
        c.px(xr + 1, y, kr[0])
    # Power-dome hood highlight crease
    c.hline(46, 55, 12, kr[5])
    c.hline(47, 56, 14, kw[3])

    # --- SUV Side Greenhouse & Armored Charcoal-Navy Body (x=4..59, y=10..25) ---
    # Rear D-pillar slope (x=5..10, y=8..17)
    for y in range(8, 18):
        xl = 8 - (y - 8) // 2
        c.hline(xl, 11, y, kr[2])
        c.px(xl - 1, y, kr[0])
    # Side Tinted Windows (rear cargo + passenger + driver: x=10..40, y=11..16)
    c.rect(10, 11, 40, 16, gl[0])
    c.rect(11, 12, 18, 16, gl[1])  # rear quarter glass
    c.rect(20, 12, 28, 16, gl[1])  # rear door glass
    c.rect(30, 12, 39, 16, gl[1])  # front door glass
    # Diagonal specular glints across tinted windows
    c.line(12, 15, 15, 12, gl[4])
    c.line(22, 15, 25, 12, gl[5])
    c.line(32, 16, 36, 12, gl[5])
    c.px(34, 15, gl[4])
    # Chrome upper window trim & B/C pillars
    c.hline(10, 39, 11, st[4])
    c.vline(19, 11, 17, kr[1])
    c.vline(29, 11, 17, kr[1])
    # Side mirror
    c.rect(39, 14, 41, 16, kr[0])
    c.px(40, 15, st[4])

    # Lower Armored Body Shell (x=4..59, y=17..25)
    c.rect(4, 17, 58, 24, kr[1])
    c.vline(4, 16, 24, kr[0])
    # Metallic chrome beltline trim + sculpted shoulder highlight
    c.hline(5, 44, 17, st[4])
    c.hline(5, 57, 18, kw[2])
    c.hline(6, 56, 19, nv[1])
    # Door seams & metallic handles
    c.vline(19, 18, 23, kr[0])
    c.vline(29, 18, 23, kr[0])
    c.vline(41, 17, 23, kr[0])
    c.hline(21, 22, 19, st[5])
    c.hline(32, 33, 19, st[5])
    # Hunter Guild gold/cyan tactical crest on front door
    c.rect(35, 20, 37, 22, yl[2])
    c.px(36, 21, tl[5])
    c.px(35, 20, yl[4])

    # Rear LED taillight & bumper (x=3..6, y=17..25)
    c.vline(4, 18, 21, R["red"][3])
    c.px(4, 18, R["red"][5])
    c.rect(3, 22, 7, 25, kr[0])
    c.hline(4, 6, 22, st[2])

    # 3/4 Front Fascia: Armored Grille, Cyan-White LED DRL & Skid Plate (x=54..60, y=17..25)
    c.vline(59, 16, 24, kr[0])
    c.rect(54, 18, 57, 19, gl[6])  # sharp LED DRL brow
    c.px(53, 18, og[4])
    c.rect(57, 18, 59, 22, kr[0])  # dark mesh grille
    c.vline(58, 19, 21, st[2])
    c.rect(55, 22, 60, 25, kr[1])  # front bumper + metallic skid plate
    c.hline(56, 59, 22, st[3])
    c.hline(57, 59, 24, st[4])

    # Metallic Side Running Board between wheels (x=21..42, y=24..25)
    c.hline(21, 42, 24, st[3])
    c.hline(21, 42, 25, kr[0])

    # 5-Spoke Alloy Wheels in Recessed Arches
    draw_wheel_34(c, 14, 25, radius=4, hub_style="alloy")
    draw_wheel_34(c, 48, 25, radius=4, hub_style="alloy")

    return c.save("hg-ogv2-veh-guild-suv-black.png")


# ===========================================================================
# 3. oz-ogv2-veh-police-barricade-car.png (64x32, 4x2)
# ===========================================================================
def build_oz_police_barricade_car() -> Path:
    c = Canvas(64, 32)
    nv = R["navy"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    sn = R["stone"]

    # Opaque ground shadow
    draw_ground_shadow(c, 4, 61, 29, R["ink"][0], kr[0])

    # --- Rear Trunk Top (x=5..15, y=11..16 -> visible 3/4 trunk deck!) ---
    c.hline(6, 14, 11, nv[1])
    for y in range(12, 17):
        c.hline(5, 15, y, nv[3] if y <= 14 else nv[2])
        c.px(4, y, nv[0])
    c.hline(6, 13, 12, nv[4])

    # Slanted rear window (x=13..18, y=7..13)
    for dy in range(7):
        xl = 16 - dy // 2
        c.hline(xl, 18, 7 + dy, gl[1] if dy > 1 else gl[2])
        c.px(xl - 1, 7 + dy, nv[0])
    c.line(15, 11, 17, 8, gl[4])

    # --- Broad Sunlit White Cruiser Roof Top (x=17..37, y=5..12 -> 8px roof top!) ---
    c.hline(17, 36, 5, cw[1])
    for y in range(6, 13):
        c.hline(17, 37, y, cw[4] if y <= 8 else cw[3])
    c.hline(18, 35, 6, cw[5])
    # Weathered soot/grime patch on roof
    c.hline(20, 23, 9, sn[3])
    c.px(22, 10, sn[2])

    # Red / Chrome / Blue Emergency Lightbar on Roof (x=23..32, y=2..5)
    c.hline(23, 32, 5, st[2])
    # Red left module
    c.rect(23, 3, 26, 4, rd[3])
    c.px(24, 3, rd[5])
    c.px(23, 2, rd[2])
    c.px(25, 2, rd[4])
    # Center speaker/chrome mount
    c.rect(27, 3, 28, 4, st[4])
    c.px(27, 2, st[5])
    # Blue right module
    c.rect(29, 3, 32, 4, bl[3])
    c.px(30, 3, bl[5])
    c.px(29, 2, bl[4])
    c.px(31, 2, bl[2])

    # --- Cracked Angled Front Windshield (x=36..45, y=6..15) ---
    draw_slanted_windshield_right(c, 36, 6, 9, 4, slope_num=3, slope_den=4, frame_col=nv[0], cracked=True)

    # --- Weathered & Slightly Dented Navy Hood Top (x=44..57, y=11..17 -> 7px hood top!) ---
    for y in range(11, 18):
        xl = 43 + (y - 11) // 2
        xr = 55 + (1 if y >= 13 else 0) + (1 if y >= 15 else 0)
        tone = nv[3] if y <= 13 else nv[2]
        c.hline(xl, xr, y, tone)
        c.px(xr + 1, y, nv[0])
    c.hline(45, 53, 12, nv[4])
    # Scraped dent hollow on hood top
    c.hline(49, 53, 14, nv[1])
    c.hline(50, 52, 15, st[3])  # bare scraped metal

    # --- Cruiser Side Windows & Two-Tone Body (x=4..58, y=12..25) ---
    c.rect(18, 12, 39, 16, gl[0])
    c.rect(19, 12, 27, 16, gl[1])
    c.rect(29, 12, 38, 16, gl[1])
    c.vline(28, 11, 17, kr[1])
    c.line(20, 15, 23, 12, gl[5])
    c.line(31, 15, 34, 12, gl[4])
    # Broken/cracked side glass corner + spotlight on A-pillar
    c.px(36, 13, cw[4])
    c.rect(39, 13, 41, 15, kr[1])
    c.px(41, 13, cw[5])  # police pillar spotlight

    # Lower side panels: Navy fenders (x=4..18, 41..58) + White doors (x=19..40)
    c.rect(4, 17, 18, 24, nv[1])
    c.hline(5, 18, 17, nv[2])
    c.rect(41, 17, 57, 24, nv[1])
    c.hline(41, 56, 17, nv[2])
    # Crisp white police doors with lower mud/grime spatter
    c.rect(19, 17, 40, 23, cw[3])
    c.hline(19, 40, 17, wh[5])
    c.hline(19, 40, 23, sn[2])  # road grime along rocker
    c.hline(19, 40, 24, kr[1])
    c.vline(28, 17, 23, cw[1])
    # Police shield badge on front door
    c.rect(32, 19, 34, 21, yl[3])
    c.px(33, 19, yl[5])

    # Yellow/Dark Caution-Tape Detail stretched diagonally across cruiser barricade!
    tape_pts = [
        (8, 18), (9, 18), (10, 18), (11, 19), (12, 19), (13, 19), (14, 19),
        (15, 20), (16, 20), (17, 20), (18, 20), (19, 20), (20, 21), (21, 21),
        (22, 21), (23, 21), (24, 20), (25, 20), (26, 20), (27, 19), (28, 19),
        (29, 19), (30, 18), (31, 18),
    ]
    for idx, (tx, ty) in enumerate(tape_pts):
        is_yel = (idx // 2) % 2 == 0
        c.px(tx, ty, yl[4] if is_yel else kr[1])
        if idx in (0, 23):
            c.px(tx, ty + 1, yl[3])  # dangling torn tape tail

    # Rear taillight & bumper
    c.vline(4, 18, 20, rd[4])
    c.rect(3, 22, 6, 24, kr[1])

    # Slightly Dented Front Steel Bullbar / Push-Bumper (x=56..61, y=15..25)
    c.rect(54, 18, 56, 20, cw[5])  # headlight
    c.px(54, 18, R["orange"][4])
    # Bent push-bar uprights & crossbars
    c.vline(58, 15, 25, st[2])
    c.vline(59, 16, 25, st[4])  # bent forward at top!
    c.px(60, 16, st[3])
    c.px(60, 17, st[2])
    c.hline(56, 60, 18, st[3])
    c.hline(56, 61, 21, st[2])
    c.rect(56, 23, 61, 25, kr[1])
    c.hline(57, 60, 23, st[3])

    # Weathered Steel Police Wheels
    draw_wheel_34(c, 14, 25, radius=4, hub_style="police")
    draw_wheel_34(c, 48, 25, radius=4, hub_style="police")

    return c.save("oz-ogv2-veh-police-barricade-car.png")


# ===========================================================================
# 4. oz-ogv2-veh-quarantine-ambulance.png (80x32, 5x2)
# ===========================================================================
def build_oz_quarantine_ambulance() -> Path:
    c = Canvas(80, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]

    # Opaque ground shadow
    draw_ground_shadow(c, 4, 77, 29, R["ink"][0], kr[0])

    # --- Quarantine Box Module Sunlit Roof Top (x=4..52, y=3..12 -> 10px roof top = 37%!) ---
    c.hline(5, 51, 3, cw[1])
    for y in range(4, 13):
        tone = wh[6] if y <= 5 else (wh[5] if y <= 9 else cw[4])
        c.hline(5, 51, y, tone)
        c.px(4, y, cw[0])
        c.px(52, y, cw[0])
    c.hline(4, 52, 13, cw[2])

    # Corner Roof Emergency Strobes (red/amber)
    c.rect(6, 4, 8, 5, rd[4])
    c.px(7, 4, rd[5])
    c.rect(48, 4, 50, 5, og[4])
    c.px(49, 4, yl[5])

    # Bold 3/4 Foreshortened Red Cross Emblem on Roof Top (x=20..30, y=5..11)
    c.rect(24, 5, 26, 11, rd[3])
    c.rect(20, 7, 30, 9, rd[3])
    c.hline(24, 26, 5, rd[4])
    c.hline(20, 30, 7, rd[4])
    c.hline(20, 30, 9, rd[2])
    c.hline(24, 26, 11, rd[2])

    # Roof HEPA Bio-Filtration HVAC Unit (x=36..45, y=5..10)
    c.rect(36, 5, 45, 10, st[2])
    c.hline(36, 45, 5, st[5])
    c.rect(37, 6, 40, 9, st[4])
    c.rect(42, 6, 44, 9, kr[1])  # intake grille
    c.px(43, 7, st[3])

    # --- Quarantine Module Side Body (x=4..52, y=14..24) ---
    c.rect(4, 14, 52, 24, wh[4])
    c.hline(5, 51, 14, wh[5])
    c.vline(4, 13, 24, cw[0])
    c.vline(52, 13, 24, cw[0])

    # Rear Bio-Filter Louver Vent (x=7..15, y=15..19)
    c.rect(7, 15, 15, 19, st[1])
    c.frame(7, 15, 15, 19, cw[1])
    for vy in (16, 18):
        c.hline(8, 14, vy, st[4])

    # Side Red Cross + Bio-Quarantine Seal Window (x=19..48, y=15..18)
    c.vline(21, 15, 19, rd[3])
    c.vline(22, 15, 19, rd[4])
    c.hline(19, 24, 17, rd[3])
    # Sealed dark bio-isolation window
    c.rect(31, 15, 43, 18, gl[1])
    c.frame(30, 14, 44, 18, cw[1])
    c.line(32, 17, 35, 15, gl[5])
    c.line(37, 17, 39, 15, gl[4])
    # Compartment door seam
    c.vline(46, 15, 23, cw[1])
    c.px(48, 18, st[4])

    # Hazard-Amber & Red Bio-Quarantine Stripe Band across Box & Cab (y=20..22)
    c.hline(5, 51, 20, rd[3])
    for x in range(5, 52):
        h_on = ((x // 2) % 2) == 0
        c.px(x, 21, yl[4] if h_on else og[3])
    c.hline(5, 51, 22, rd[2])
    c.hline(5, 51, 23, cw[2])
    c.hline(4, 52, 24, kr[1])
    # Rear brake lamp
    c.vline(4, 20, 22, rd[4])
    c.px(4, 20, og[4])

    # --- Ambulance Cab (x=53..76) ---
    # Cab roof top (x=53..65, y=6..12 -> 7px sunlit roof top)
    c.hline(53, 64, 5, cw[1])
    for y in range(6, 13):
        xr = 64 + (y - 6) // 2
        c.hline(53, xr, y, wh[5] if y <= 8 else wh[4])
    # Flashing Red/White/Amber Emergency Lightbar on Cab Roof (x=56..63, y=3..5)
    c.hline(56, 63, 5, st[3])
    c.rect(56, 3, 58, 4, rd[4])
    c.px(57, 3, rd[5])
    c.rect(59, 3, 60, 4, wh[6])
    c.rect(61, 3, 63, 4, og[4])
    c.px(62, 3, yl[5])

    # Angled Cab Windshield (x=64..73, y=7..15)
    draw_slanted_windshield_right(c, 64, 7, 9, 4, slope_num=3, slope_den=4, frame_col=cw[0])

    # Short White Cab Hood Top (x=69..76, y=14..17)
    c.hline(69, 75, 14, wh[6])
    c.hline(69, 76, 15, wh[5])
    c.hline(70, 76, 16, cw[4])
    c.hline(71, 76, 17, cw[3])

    # Cab Side Door & Window (x=53..76, y=13..24)
    c.rect(53, 13, 75, 24, wh[4])
    c.vline(53, 12, 24, cw[0])
    c.rect(55, 12, 65, 16, gl[1])
    c.frame(54, 11, 66, 17, cw[0])
    c.line(57, 15, 60, 12, gl[5])
    c.line(61, 16, 64, 13, gl[4])
    c.rect(65, 14, 67, 16, kr[1])  # side mirror

    # Continuation of Red & Hazard-Amber Stripe onto Cab Door
    c.hline(54, 73, 19, rd[3])
    for x in range(54, 73):
        c.px(x, 20, yl[4] if ((x // 2) % 2) == 0 else og[3])
    c.hline(54, 73, 21, rd[2])
    c.px(57, 18, st[4])  # door handle

    # 3/4 Front Nose: Grille, Headlights, Red Strobe & Bumper (x=72..77, y=17..25)
    c.vline(76, 15, 24, cw[0])
    c.rect(73, 18, 75, 20, wh[6])  # bright headlight
    c.px(73, 18, og[4])
    c.px(75, 21, rd[4])  # front emergency flasher
    c.rect(72, 22, 77, 25, st[2])
    c.hline(72, 76, 22, st[4])
    c.hline(72, 77, 24, kr[1])

    # Undercarriage oxygen/equipment tank between wheels
    c.rect(31, 24, 51, 26, kr[1])
    c.rect(35, 24, 45, 25, st[3])

    # Heavy Ambulance Wheels
    draw_wheel_34(c, 18, 25, radius=4, hub_style="heavy")
    draw_wheel_34(c, 63, 25, radius=4, hub_style="heavy")

    return c.save("oz-ogv2-veh-quarantine-ambulance.png")


# ===========================================================================
# 5. wl-ogv2-car-rust-h.png (64x48, 4x3)
# ===========================================================================
def build_wl_car_rust_h() -> Path:
    c = Canvas(64, 48)
    tl = R["teal"]
    md = R["midori"]
    og = R["orange"]
    ch = R["cha"]
    br = R["brick"]
    sl = R["soil"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]

    # Wasteland Dust & Rubble Ground Shadow (y=38..44, opaque earthy/dark shadow)
    c.hline(6, 59, 39, sl[1])
    c.hline(4, 61, 40, sl[0])
    c.hline(5, 62, 41, R["ink"][0])
    c.hline(6, 61, 42, kr[0])
    c.hline(9, 59, 43, sl[0])
    c.hline(14, 54, 44, sl[1])
    # Scattered scrap pebbles in dust
    for px_x, px_y, col in [(7, 43, sl[2]), (28, 44, ch[2]), (39, 43, st[2]), (57, 43, sl[2])]:
        c.px(px_x, px_y, col)

    # --- Rear Rusted Trunk Deck Top (x=5..16, y=17..24 -> 8px 3/4 top surface) ---
    c.hline(6, 15, 17, ch[1])
    for y in range(18, 25):
        c.hline(5, 16, y, tl[2] if y >= 21 else md[3])
        c.px(4, y, ch[0])
    # Rust patches on trunk top
    c.rect(7, 18, 11, 20, og[2])
    c.px(8, 19, og[3])
    c.px(12, 20, ch[3])

    # Slanted shattered rear window (x=14..20, y=10..19)
    for dy in range(9):
        xl = 18 - dy // 2
        c.hline(xl, 20, 10 + dy, gl[0] if dy % 2 else kr[1])
        c.px(xl - 1, 10 + dy, ch[1])
    c.px(17, 13, gl[4])  # jagged glass shard

    # --- Visibly Dented Sunlit Roof Top (x=18..38, y=8..19 -> 12px tall roof top!) ---
    # Notice indented dip at x=25..32 where roof is caved in by 1-2px!
    for x in range(18, 39):
        dip = 1 if 24 <= x <= 33 else 0
        if 27 <= x <= 30:
            dip = 2
        y0 = 8 + dip
        c.px(x, y0, ch[1])
        for y in range(y0 + 1, 20):
            # Peeling teal paint mixed with orange-rust patches
            if (x - 26) ** 2 + (y - 13) ** 2 <= 14:
                # Caved-in rusted dent basin
                col = og[2] if (x + y) % 2 == 0 else ch[2]
                if y == y0 + 2:
                    col = og[1]
                elif y >= 15:
                    col = og[3]
            elif x >= 34 and y <= 13:
                col = ch[3]
            elif y <= y0 + 2:
                col = tl[4]
            elif y <= 15:
                col = tl[3]
            else:
                col = md[3]
            c.px(x, y, col)
    # Peeling paint rim highlight around roof dent
    c.hline(20, 24, 9, tl[5])
    c.hline(33, 37, 10, tl[4])
    c.hline(26, 31, 16, og[4])

    # --- Cracked Angled Front Windshield (x=37..47, y=10..21) ---
    draw_slanted_windshield_right(c, 37, 10, 11, 5, slope_num=3, slope_den=4, frame_col=ch[0], cracked=True)
    # Dark jagged hole in windshield
    c.rect(41, 14, 43, 16, kr[0])
    c.px(40, 14, gl[6])
    c.px(44, 16, R["coolwhite"][4])

    # --- Dented & Popped-Open Rusted Hood Top (x=45..58, y=16..26 -> 11px hood top!) ---
    for y in range(16, 26):
        xl = 44 + (y - 16) // 2
        xr = 56 + (1 if y >= 19 else 0) + (1 if y >= 22 else 0)
        for x in range(xl, xr + 1):
            if (x + y * 2) % 7 in (0, 1) or x >= 53:
                col = og[3] if y <= 20 else og[2]
            elif (x * 3 + y) % 5 == 0:
                col = ch[3]
            else:
                col = tl[3] if y <= 20 else md[2]
            c.px(x, y, col)
        c.px(xr + 1, y, ch[0])
    c.hline(46, 52, 17, tl[4])
    # Dark popped-hood gap revealing engine scrap underneath (y=25..27)
    c.hline(49, 58, 26, kr[0])
    c.px(52, 26, st[3])
    c.px(55, 26, og[2])

    # --- Side Windows (scrap-plated & broken) + Peeling Teal/Rust Side Body (y=19..36) ---
    c.rect(19, 19, 40, 24, kr[0])
    # Corrugated scrap metal sheet bolted over rear passenger window
    c.rect(20, 19, 28, 24, st[2])
    c.vline(22, 19, 24, st[4])
    c.vline(25, 19, 24, ch[2])
    c.px(21, 20, og[3])
    c.px(27, 23, og[2])
    # Broken front door glass shards
    c.line(31, 23, 34, 20, gl[4])
    c.px(35, 20, gl[5])
    c.vline(29, 19, 35, ch[0])

    # Lower Body Doors & Fenders (x=4..58, y=25..36)
    for y in range(25, 36):
        for x in range(4, 58):
            if y == 25:
                col = tl[3] if x % 5 else og[3]
            elif y >= 33:
                # Heavy lower rocker rust & rot
                col = ch[1] if (x + y) % 2 else og[1]
            elif 23 <= x <= 34 and y >= 28:
                col = og[2] if (x + y) % 3 else br[3]
            elif 9 <= x <= 15 and y >= 27:
                col = ch[2]
            else:
                col = tl[2] if y <= 29 else md[1]
            c.px(x, y, col)
    c.vline(4, 23, 35, ch[0])
    c.vline(19, 25, 35, ch[0])
    c.vline(41, 25, 35, ch[0])
    # Peeling paint highlight flakes
    c.hline(20, 25, 26, tl[4])
    c.hline(35, 40, 26, tl[4])
    # Broken hanging rear bumper on left
    c.rect(3, 33, 7, 36, ch[1])
    c.hline(3, 6, 33, st[3])

    # Welded Scrap Front Bumper & Rebar Teeth (x=55..61, y=26..37)
    c.rect(56, 27, 60, 36, ch[1])
    c.vline(58, 25, 36, st[3])
    c.vline(59, 26, 36, st[4])
    c.hline(55, 61, 29, og[2])
    c.hline(55, 61, 32, st[2])
    # Welded scrap spikes jutting right
    c.px(61, 28, st[4])
    c.px(61, 31, st[4])
    c.px(61, 34, og[3])
    # One surviving yellow-hazed cracked headlight
    c.rect(54, 27, 56, 29, R["cream"][4])
    c.px(55, 28, og[3])

    # Deflated / Flat Tires Sunk into Wasteland Dust (cy=36, flat=True)
    draw_wheel_34(c, 14, 36, radius=4, hub_style="rust", flat=True, dusty=True)
    draw_wheel_34(c, 47, 36, radius=4, hub_style="rust", flat=True, dusty=True)
    # Dust drift overlapping bottom of flat tires
    c.hline(10, 18, 40, sl[2])
    c.hline(43, 52, 40, sl[2])

    return c.save("wl-ogv2-car-rust-h.png")


# ===========================================================================
# 6. wl-ogv2-van-rust.png (80x48, 5x3)
# ===========================================================================
def build_wl_van_rust() -> Path:
    c = Canvas(80, 48)
    cr = R["cream"]
    sn = R["stone"]
    ms = R["moss"]
    og = R["orange"]
    ch = R["cha"]
    br = R["brick"]
    st = R["steel"]
    kr = R["kuro"]
    sl = R["soil"]
    rd = R["red"]
    wd = R["wood"]
    gl = R["glass"]

    # Heavy Ground Shadow with Wasteland Dust Rim (y=38..44)
    c.hline(6, 75, 39, sl[0])
    c.hline(5, 76, 40, R["ink"][0])
    c.hline(6, 77, 41, kr[0])
    c.hline(7, 76, 42, kr[0])
    c.hline(10, 74, 43, sl[0])
    c.hline(15, 70, 44, sl[1])

    # --- Long Corrugated Van Roof Top (x=6..57, y=7..19 -> 13px roof top = 36%!) ---
    c.hline(7, 56, 7, ch[1])
    for y in range(8, 20):
        for x in range(6, 58):
            # Longitudinal corrugated ribs + rust streaks
            rib = (y in (10, 13, 16))
            if (x * 5 + y * 3) % 13 in (0, 1):
                col = og[2] if y > 12 else og[3]
            elif rib:
                col = cr[4] if x < 45 else sn[4]
            elif y <= 10:
                col = cr[3]
            elif y <= 16:
                col = cr[2]
            else:
                col = sn[3]
            c.px(x, y, col)
        c.px(5, y, ch[0])
    c.hline(7, 55, 8, cr[4])
    c.hline(5, 58, 19, ch[2])

    # Bolted Steel Roof Rack Frame (x=9..52, y=5..18)
    c.hline(9, 52, 6, st[3])
    c.hline(9, 52, 17, st[2])
    for rx in (10, 24, 38, 51):
        c.vline(rx, 6, 18, st[1])
        c.px(rx, 6, st[5])
        c.px(rx, 17, st[4])

    # Roof Prop 1: Strapped 3/4 Spare Tire lying flat on left rack (x=12..22, y=7..15)
    for dy in range(-4, 5):
        for dx in range(-5, 6):
            d2 = (dx * dx) / 25.0 + (dy * dy) / 16.0
            if d2 <= 1.0:
                col = kr[2] if (dx + dy < -2) else (kr[0] if (dx + dy > 2) else kr[1])
                c.px(17 + dx, 11 + dy, col)
    c.rect(16, 10, 18, 12, st[3])  # spare wheel rim hollow
    c.px(17, 11, kr[0])
    c.line(13, 8, 21, 14, og[3])  # orange tie-down strap

    # Roof Prop 2: Two Jerrycans (Red & Olive) + Wooden Crate on middle/right rack
    # Red fuel jerrycan (x=26..31, y=5..13)
    c.rect(26, 6, 31, 13, rd[2])
    c.frame(26, 6, 31, 13, rd[0])
    c.hline(27, 30, 6, rd[4])
    c.line(27, 8, 30, 12, rd[4])  # X-stamp rib
    c.line(30, 8, 27, 12, rd[3])
    c.rect(27, 5, 29, 5, st[4])  # spout handle
    # Olive water/fuel jerrycan (x=33..38, y=6..14)
    c.rect(33, 7, 38, 14, ms[2])
    c.frame(33, 7, 38, 14, ms[0])
    c.hline(34, 37, 7, ms[4])
    c.line(34, 9, 37, 13, ms[3])
    c.px(35, 6, st[4])
    # Bolted wooden ammo/supply crate (x=40..49, y=7..15)
    c.rect(40, 8, 49, 15, wd[4])
    c.frame(40, 8, 49, 15, wd[1])
    c.hline(41, 48, 9, wd[5])
    c.hline(41, 48, 11, wd[2])
    c.vline(44, 8, 15, st[2])  # iron strap

    # --- Slanted Armored Van Windshield & Stubby Nose (x=56..74, y=9..25) ---
    draw_slanted_windshield_right(c, 57, 10, 11, 5, slope_num=3, slope_den=4, frame_col=ch[0], cracked=True)
    # Riveted sun-visor brow above windshield
    c.hline(56, 63, 9, st[3])
    c.hline(57, 64, 10, ch[1])
    # Short 3/4 Van Hood Top (x=64..73, y=19..24 -> 6px hood top)
    for y in range(19, 25):
        xr = 72 + (y - 19) // 2
        c.hline(64, xr, y, cr[3] if y <= 20 else cr[2])
        c.px(xr + 1, y, ch[0])
    c.hline(65, 71, 20, cr[3])
    c.rect(67, 21, 70, 23, og[2])  # rusted hood patch

    # --- Van Vertical Side Panels, Barred Windows & Rust Streaks (x=5..74, y=20..36) ---
    for y in range(20, 37):
        for x in range(5, 74):
            if y == 20:
                col = cr[3]
            elif y >= 34:
                col = ch[1] if (x + y) % 2 else og[1]
            elif y >= 30:
                col = ms[1] if (x % 7) else og[2]  # faded olive lower two-tone band
            else:
                col = cr[1] if y >= 26 else cr[2]
            c.px(x, y, col)
    c.vline(5, 19, 36, ch[0])
    # Vertical panel & sliding door seams + rust streaks dripping from roof/windows
    for sx in (18, 35, 50):
        c.vline(sx, 20, 35, ch[1])
    for rx, ry0, ry1 in [(11, 20, 29), (26, 27, 34), (42, 27, 35), (54, 25, 33), (67, 25, 34)]:
        c.vline(rx, ry0, ry1, og[2])
        c.px(rx + 1, ry0 + 2, br[3])
        c.px(rx, ry1, ch[2])

    # Barred Side Cargo Windows (x=20..33 & x=37..48, y=21..26) + Armored Cab Window (x=52..62)
    for wx0, wx1 in ((20, 33), (37, 48)):
        c.rect(wx0, 21, wx1, 26, kr[0])
        c.frame(wx0 - 1, 20, wx1 + 1, 27, ch[1])
        # Vertical iron security bars welded across window
        for bx in range(wx0 + 2, wx1, 3):
            c.vline(bx, 21, 26, st[3])
            c.px(bx, 21, st[5])
        c.hline(wx0, wx1, 23, st[2])  # horizontal crossbar
    # Cab driver window with steel mesh/slat slit
    c.rect(52, 18, 62, 24, kr[0])
    c.frame(51, 17, 63, 25, ch[0])
    c.hline(53, 61, 20, st[3])
    c.hline(53, 61, 22, st[2])
    c.px(55, 19, gl[4])
    # Riveted scrap armor patch on sliding door (x=37..47, y=29..33)
    c.rect(37, 29, 47, 33, st[2])
    c.frame(37, 29, 47, 33, ch[0])
    for rvx in (38, 42, 46):
        c.px(rvx, 30, st[5])
        c.px(rvx, 32, st[4])

    # Rear ladder & jerrycan mount on left tail (x=3..6, y=18..34)
    c.vline(4, 18, 33, st[2])
    for ly in (20, 24, 28, 32):
        c.hline(3, 5, ly, st[4])

    # Heavy Welded Front Bullbar / Cattle-Ram (x=71..77, y=21..37)
    c.rect(70, 25, 72, 28, cr[5])  # caged headlight
    c.hline(70, 72, 26, st[2])
    c.vline(74, 21, 37, st[2])
    c.vline(75, 22, 37, st[4])
    c.vline(76, 24, 36, ch[2])
    c.hline(72, 77, 25, st[3])
    c.hline(72, 77, 29, og[3])
    c.hline(72, 77, 33, st[3])
    c.px(77, 27, st[5])
    c.px(77, 31, st[5])
    c.px(77, 35, og[3])

    # Undercarriage skid tank & exhaust pipe between wheels
    c.rect(30, 36, 54, 38, kr[1])
    c.hline(32, 46, 37, ch[2])

    # Chunky Off-Road Survival Van Wheels (radius=5 for rugged 48px van scale!)
    draw_wheel_34(c, 19, 36, radius=5, hub_style="rust", dusty=True)
    draw_wheel_34(c, 62, 36, radius=5, hub_style="rust", dusty=True)

    return c.save("wl-ogv2-van-rust.png")


def main() -> None:
    outputs = [
        build_hg_gate_scanner_truck(),
        build_hg_guild_suv_black(),
        build_oz_police_barricade_car(),
        build_oz_quarantine_ambulance(),
        build_wl_car_rust_h(),
        build_wl_van_rust(),
    ]
    for p in outputs:
        print(f"Generated: {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
