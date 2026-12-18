#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern / b02_bikes_moto.

Generates 6 Gold-standard 3/4 top-down RPG urban objects for `modern-city`:
  1. mc-ogv2-prop-bike-a.png     (32x16, 2x1) - Japanese mamachari city bicycle (sky-blue/silver, wire basket)
  2. mc-ogv2-prop-bike-c.png     (32x16, 2x1) - Sleek commuter road/cross bicycle (crimson-red diamond frame)
  3. mc-ogv2-prop-bike-row-a.png (48x16, 3x1) - Sidewalk steel wheel-hoop rack with 3 bikes (navy, cream, red)
  4. mc-ogv2-prop-bike-row-c.png (48x16, 3x1) - Modern steel U-bar rack on concrete pad (mint/teal, yellow/ochre, silver-gray)
  5. mc-ogv2-prop-moto-c.png     (32x16, 2x1) - Japanese 50cc Super Cub commuter/delivery scooter (cream & teal, cargo box)
  6. mc-ogv2-prop-hydrant-a.png  (16x16, 1x1) - Urban crimson-red fire hydrant with bolted bonnet & brass nozzles

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def draw_spoked_wheel_7x7(c: Canvas, x0: int, y0: int, aero_rim: bool = False) -> None:
    """Draw a crisp 7x7 3/4-shaded spoked bicycle wheel at (x0..x0+6, y0..y0+6).

    Uses dark rubber tire tones (asphalt/kuro, zero pure black), alloy rim,
    airy spoke glints, and a silver center hub at (x0+3, y0+3).
    """
    asp, kuro, steel, cw, ink = R["asphalt"], R["kuro"], R["steel"], R["coolwhite"], R["ink"]

    # Airy dark under-spoke backdrop inside wheel opening so spokes read crisply
    for dy in range(1, 6):
        for dx in range(1, 6):
            if (dx in (1, 5)) and (dy in (1, 5)):
                continue
            c.set(x0 + dx, y0 + dy, ink[1])

    #Alloy rim & delicate spoke glints inside the 5x5 wheel interior
    rim_hi = cw[4] if aero_rim else steel[5]
    rim_mid = steel[4] if aero_rim else steel[3]
    rim_shd = steel[2]

    c.set(x0 + 2, y0 + 1, rim_hi)
    c.set(x0 + 3, y0 + 1, rim_hi)
    c.set(x0 + 4, y0 + 1, rim_mid)
    c.set(x0 + 1, y0 + 2, rim_hi)
    c.set(x0 + 1, y0 + 3, rim_mid)
    c.set(x0 + 1, y0 + 4, rim_mid)
    c.set(x0 + 5, y0 + 2, rim_mid)
    c.set(x0 + 5, y0 + 3, rim_shd)
    c.set(x0 + 5, y0 + 4, rim_shd)
    c.set(x0 + 2, y0 + 5, rim_mid)
    c.set(x0 + 3, y0 + 5, rim_shd)
    c.set(x0 + 4, y0 + 5, rim_shd)

    # Diagonal spoke glints + bright alloy hub
    c.set(x0 + 2, y0 + 2, cw[3])
    c.set(x0 + 4, y0 + 4, steel[3])
    c.set(x0 + 3, y0 + 3, steel[6])

    # Outer rubber tire ring (top-left rubber sheen -> bottom-right deep rubber shadow)
    # Top tread (3px)
    c.set(x0 + 2, y0 + 0, asp[2])
    c.set(x0 + 3, y0 + 0, asp[1])
    c.set(x0 + 4, y0 + 0, kuro[1])
    # Upper corners
    c.set(x0 + 1, y0 + 1, asp[2])
    c.set(x0 + 5, y0 + 1, kuro[1])
    # Left tread (3px)
    c.set(x0 + 0, y0 + 2, asp[2])
    c.set(x0 + 0, y0 + 3, asp[1])
    c.set(x0 + 0, y0 + 4, kuro[1])
    # Right tread (3px)
    c.set(x0 + 6, y0 + 2, kuro[1])
    c.set(x0 + 6, y0 + 3, asp[0])
    c.set(x0 + 6, y0 + 4, kuro[0])
    # Lower corners
    c.set(x0 + 1, y0 + 5, kuro[1])
    c.set(x0 + 5, y0 + 5, kuro[0])
    # Bottom tread (3px)
    c.set(x0 + 2, y0 + 6, asp[0])
    c.set(x0 + 3, y0 + 6, kuro[0])
    c.set(x0 + 4, y0 + 6, kuro[0])


# =============================================================================
# 1. mc-ogv2-prop-bike-a.png (32x16, 2x1) - Japanese Mamachari City Bicycle
# =============================================================================
def gen_bike_a() -> Path:
    c = Canvas(32, 16)
    blue, cw, steel, kuro = R["blue"], R["coolwhite"], R["steel"], R["kuro"]
    wood, cedar = R["wood"], R["cedar"]
    red, yel = R["red"], R["yellow"]

    # --- Grounded contact shadow (bottom-right weighted, opaque binary alpha) ---
    for x in range(5, 28):
        c.shadow(x, 14, inner=(6 <= x <= 26))
    for x in range(6, 13):
        c.shadow(x, 15, inner=(7 <= x <= 11))
    for x in range(20, 28):
        c.shadow(x, 15, inner=(21 <= x <= 26))
    c.shadow(13, 13, inner=False)
    c.shadow(14, 13, inner=False)
    c.shadow(28, 14, inner=False)

    # --- Spoked 7x7 Rear & Front Wheels ---
    # Rear wheel: x=5..11, y=7..13 (hub at 8, 10)
    draw_spoked_wheel_7x7(c, 5, 7, aero_rim=False)
    # Front wheel: x=20..26, y=7..13 (hub at 23, 10)
    draw_spoked_wheel_7x7(c, 20, 7, aero_rim=False)

    # --- Rear Kickstand (3/4 twin-leg mamachari stand at rear axle) ---
    c.set(7, 11, steel[4])
    c.set(6, 12, steel[3])
    c.set(5, 13, steel[2])
    c.set(6, 13, steel[1])

    # --- Curved Sky-Blue Mudguards (Fenders) with 3/4 Top Highlight ---
    # Rear fender arching over rear wheel (x=4..11, y=6..9)
    c.set(6, 6, blue[5]); c.set(7, 6, cw[4]); c.set(8, 6, blue[5]); c.set(9, 6, blue[4])
    c.set(5, 7, blue[4]); c.set(10, 7, blue[3])
    c.set(4, 8, blue[3]); c.set(4, 9, red[4])  # red rear safety reflector!
    # Front fender arching over front wheel (x=19..25, y=6..8)
    c.set(21, 6, blue[5]); c.set(22, 6, cw[4]); c.set(23, 6, blue[4]); c.set(24, 6, blue[3])
    c.set(20, 7, blue[4]); c.set(19, 8, blue[2])

    # --- Rear Silver Luggage Carrier Rack (Nijidai, 3/4 top deck visible: x=3..8, y=5..6) ---
    c.hline(3, 8, 5, steel[5])   # far rail of carrier top
    c.set(4, 5, cw[5])
    c.hline(4, 9, 6, steel[4])   # near rail of carrier top
    c.set(3, 6, steel[2])
    c.set(8, 7, steel[3])        # support stay down to rear hub
    c.set(7, 8, steel[3])

    # --- Step-Through Sky-Blue Mamachari Frame & Full Chain Case ---
    # Seat tube (x=11..14, y=6..11)
    c.set(11, 6, steel[5])       # chrome seatpost
    c.set(12, 7, blue[4]); c.set(11, 7, blue[2])
    c.set(12, 8, blue[4]); c.set(13, 8, blue[2])
    c.set(13, 9, blue[4]); c.set(14, 9, blue[2])
    c.set(14, 10, blue[3])

    # Rear seat-stay (connecting seat tube to rear hub)
    c.set(11, 8, blue[3]); c.set(10, 9, blue[3]); c.set(9, 9, blue[2])

    # Signature mamachari full chain guard case (x=8..15, y=10..11)
    c.set(8, 10, cw[4]); c.set(9, 10, blue[5]); c.set(10, 10, blue[5])
    c.set(11, 10, cw[4]); c.set(12, 10, blue[4]); c.set(13, 10, blue[4]); c.set(14, 10, blue[3])
    c.set(9, 11, blue[2]); c.set(10, 11, blue[2]); c.set(11, 11, blue[3])
    c.set(12, 11, blue[2]); c.set(13, 11, blue[1]); c.set(14, 11, blue[1])
    # Pedal crank & dark rubber pedal
    c.set(14, 11, steel[5])
    c.set(14, 12, steel[4])
    c.set(15, 12, kuro[2]); c.set(16, 12, kuro[1])

    # Sweeping low step-through swan down-tube (head tube 20,5 -> bottom bracket 14,10)
    c.set(20, 5, blue[5]); c.set(21, 5, blue[3])
    c.set(19, 6, cw[4]);   c.set(20, 6, blue[4])
    c.set(18, 7, blue[5]); c.set(19, 7, blue[3])
    c.set(17, 8, blue[4]); c.set(18, 8, blue[2])
    c.set(16, 9, blue[4]); c.set(17, 9, blue[2])
    c.set(15, 10, blue[3]); c.set(16, 10, blue[1])

    # Front fork blades descending to front hub (23, 10) + dynamo headlamp
    c.set(21, 6, blue[4]); c.set(21, 7, blue[3])
    c.set(22, 8, blue[4]); c.set(22, 9, blue[3])
    c.set(23, 10, steel[6])
    c.set(22, 5, yel[5])  # warm front dynamo headlamp glint

    # --- Plush Brown Leather Saddle (3/4 top cushion + side skirt: x=9..13, y=4..5) ---
    c.set(10, 4, cedar[5]); c.set(11, 4, cedar[4]); c.set(12, 4, wood[5])
    c.set(9, 5, wood[2]); c.set(10, 5, wood[3]); c.set(11, 5, wood[2]); c.set(12, 5, wood[2]); c.set(13, 5, wood[1])

    # --- Swept-Back 3/4 Chrome Handlebars (both far & near grips visible: x=17..21, y=1..4) ---
    c.set(18, 1, wood[3]); c.set(19, 1, wood[2])   # far left brown grip
    c.set(20, 1, steel[5]); c.set(21, 2, cw[5])    # swept chrome bar
    c.set(20, 2, steel[6]); c.set(20, 3, steel[5]) # chrome stem
    c.set(19, 3, steel[6])
    c.set(17, 3, wood[4]); c.set(18, 3, wood[2])   # near right brown grip
    c.set(20, 4, steel[4])                         # headset collar
    c.set(21, 1, yel[4])                           # tiny brass handlebar bell

    # --- Front 3/4 Wire Mesh Basket (open top rim + lattice body: x=22..28, y=2..6) ---
    # Far top wire rim (y=2)
    c.hline(22, 27, 2, steel[4])
    c.set(23, 2, steel[5])
    # Basket open interior mouth (y=3)
    c.set(22, 3, steel[5])
    c.set(23, 3, kuro[2]); c.set(24, 3, kuro[3]); c.set(25, 3, kuro[2]); c.set(26, 3, kuro[2])
    c.set(27, 3, steel[4]); c.set(28, 3, steel[3])
    # Near front top wire rim (y=4, bright sunlit chrome)
    c.set(22, 4, steel[4])
    c.hline(23, 28, 4, cw[4])
    c.set(28, 4, steel[4])
    # Wire mesh vertical/side body (y=5..6, x=23..28)
    for bx in range(23, 29):
        c.set(bx, 5, steel[5] if (bx % 2 == 1) else steel[2])
        c.set(bx, 6, steel[3] if (bx % 2 == 0) else steel[1])
    c.set(28, 6, steel[1])

    return c.save("mc-ogv2-prop-bike-a.png")


# =============================================================================
# 2. mc-ogv2-prop-bike-c.png (32x16, 2x1) - Sleek Crimson Road / Cross Bicycle
# =============================================================================
def gen_bike_c() -> Path:
    c = Canvas(32, 16)
    red, maple = R["red"], R["maple"]
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]
    blue = R["blue"]

    # --- Grounded contact shadow (sleek road profile, bottom-right weighted) ---
    for x in range(4, 29):
        c.shadow(x, 14, inner=(5 <= x <= 27))
    for x in range(5, 12):
        c.shadow(x, 15, inner=(6 <= x <= 10))
    for x in range(21, 29):
        c.shadow(x, 15, inner=(22 <= x <= 27))
    c.shadow(29, 14, inner=False)

    # --- High-Profile Silver-Rimmed 7x7 Road Wheels ---
    # Rear wheel: x=4..10, y=7..13 (hub at 7, 10)
    draw_spoked_wheel_7x7(c, 4, 7, aero_rim=True)
    # Front wheel: x=21..27, y=7..13 (hub at 24, 10)
    draw_spoked_wheel_7x7(c, 21, 7, aero_rim=True)

    # --- Slim Alloy Kickstand at Rear Chainstay ---
    c.set(9, 11, steel[4])
    c.set(8, 12, steel[3])
    c.set(7, 13, steel[2])

    # --- Exposed Alloy Drivetrain (Chainstays, Chainring, Pedals) ---
    c.set(7, 10, steel[6])  # rear cassette hub
    c.hline(8, 13, 10, steel[4])
    c.hline(8, 13, 11, kuro[2])
    # Silver crankset & chainring at bottom bracket (14, 10..11)
    c.set(13, 10, steel[5]); c.set(14, 10, cw[4]); c.set(15, 10, steel[4])
    c.set(13, 11, steel[3]); c.set(14, 11, steel[5]); c.set(15, 11, steel[2])
    c.set(15, 12, kuro[2]); c.set(16, 12, kuro[1])  # clipless road pedal

    # --- Glossy Crimson-Red Diamond Frame (3/4 tubular shading) ---
    # Seat stays (rear hub 7,10 -> seat cluster 11,5)
    c.set(8, 9, red[3]); c.set(9, 8, red[4]); c.set(10, 7, red[4]); c.set(11, 6, red[3])

    # Seat tube (seat cluster 11,5 -> bottom bracket 14,10)
    c.set(11, 5, red[4])
    c.set(12, 6, red[4]); c.set(11, 6, maple[2])
    c.set(12, 7, red[4]); c.set(13, 7, maple[2])
    c.set(13, 8, red[3]); c.set(13, 9, red[3])

    # Horizontal / slightly sloping aero top tube (x=11..21, y=5..6)
    # Sunlit 3/4 top surface at y=5, shaded lower edge at y=6
    for x in range(11, 22):
        c.set(x, 5, red[5] if x < 18 else red[4])
    c.hline(12, 20, 6, maple[2])
    c.set(12, 6, red[3]); c.set(20, 6, red[3])

    # Diagonal aero down tube (head tube 21,6 -> bottom bracket 14,10)
    c.set(20, 6, red[4]); c.set(20, 7, maple[1])
    c.set(19, 7, red[4]); c.set(19, 8, maple[1])
    c.set(18, 8, red[4]); c.set(17, 8, red[3])
    c.set(17, 9, red[3]); c.set(16, 9, red[4])
    c.set(15, 9, red[3]); c.set(15, 10, maple[1])

    # Sport water bottle in front triangle cage (x=16..17, y=7..8)
    c.set(16, 7, blue[4]); c.set(17, 7, cw[5])
    c.set(16, 8, cw[4]);   c.set(17, 8, steel[3])

    # Head tube & straight bladed crimson/carbon road fork (21,4 -> 24,10)
    c.set(21, 4, steel[5])
    c.set(21, 5, red[5]); c.set(22, 5, red[3])
    c.set(22, 6, red[4]); c.set(22, 7, red[4]); c.set(23, 7, maple[1])
    c.set(23, 8, red[4]); c.set(23, 9, red[3])
    c.set(24, 10, cw[5])  # front quick-release hub

    # --- Narrow Charcoal Racing Saddle & Aero Seatpost (x=8..12, y=3..4) ---
    c.set(11, 4, steel[4])  # seatpost
    c.set(8, 3, kuro[4]); c.set(9, 3, kuro[5]); c.set(10, 3, kuro[4]); c.set(11, 3, kuro[3]); c.set(12, 3, kuro[2])
    c.set(9, 4, kuro[1]); c.set(10, 4, kuro[2])

    # --- 3/4 Drop / Bullhorn Road Handlebars (both far & near drops visible: x=20..26, y=1..5) ---
    # Far bar end & brake hood
    c.set(22, 1, kuro[4]); c.set(23, 1, kuro[3]); c.set(24, 1, steel[5])
    # Forward alloy stem & crossbar
    c.set(21, 2, steel[6]); c.set(22, 2, cw[5]); c.set(23, 2, kuro[3])
    # Near bar top & drop hook curling forward-down
    c.set(20, 3, kuro[4]); c.set(21, 3, kuro[3]); c.set(24, 2, kuro[2]); c.set(25, 2, steel[5])
    c.set(25, 3, kuro[3]); c.set(25, 4, kuro[2]); c.set(24, 4, kuro[1])

    return c.save("mc-ogv2-prop-bike-c.png")


# =============================================================================
# 3. mc-ogv2-prop-bike-row-a.png (48x16, 3x1) - Sidewalk Steel Hoop Bike Rack
# =============================================================================
def draw_echelon_rack_bike_right(
    c: Canvas,
    bx: int,
    frame_cols: list[tuple[int, int, int, int]],
    saddle_cols: list[tuple[int, int, int, int]],
    has_basket: bool = True,
    parcel_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw one 3/4 diagonal bike parked facing front-right into a steel wheel hoop.

    Footprint: x = bx .. bx+12 (13px wide), y = 1 .. 13.
    frame_cols = [hi, mid, shd, out], saddle_cols = [top_hi, top_mid, side_shd].
    """
    f_hi, f_mid, f_shd, f_out = frame_cols
    s_hi, s_mid, s_shd = saddle_cols
    asp, kuro, steel, cw = R["asphalt"], R["kuro"], R["steel"], R["coolwhite"]
    red, yel = R["red"], R["yellow"]

    # 1) Rear wheel & painted fender (back-left: bx+0..bx+4, y=4..11)
    c.set(bx + 1, 4, f_hi); c.set(bx + 2, 4, f_mid); c.set(bx + 3, 5, f_shd)
    c.set(bx + 0, 5, red[4])  # tiny rear reflector
    # Foreshortened rear rubber tire & silver spokes
    c.set(bx + 0, 6, asp[2]); c.set(bx + 0, 7, asp[1]); c.set(bx + 0, 8, kuro[1]); c.set(bx + 0, 9, kuro[1])
    c.set(bx + 1, 5, asp[1]); c.set(bx + 1, 10, asp[0]); c.set(bx + 2, 11, kuro[0]); c.set(bx + 3, 10, kuro[0])
    c.set(bx + 1, 6, steel[4]); c.set(bx + 1, 7, cw[4]); c.set(bx + 2, 7, steel[5])
    c.set(bx + 1, 8, steel[3]); c.set(bx + 2, 8, steel[4]); c.set(bx + 2, 9, steel[3])
    c.set(bx + 3, 8, asp[1]); c.set(bx + 3, 9, kuro[1])

    # 2) Saddle (3/4 cushion: bx+3..bx+6, y=3..4)
    c.set(bx + 3, 3, s_hi); c.set(bx + 4, 3, s_mid); c.set(bx + 5, 3, s_mid)
    c.set(bx + 3, 4, s_shd); c.set(bx + 4, 4, s_shd); c.set(bx + 5, 4, s_shd)
    c.set(bx + 4, 5, steel[4])  # seatpost

    # 3) Painted 3/4 diagonal frame (bx+3..bx+9, y=5..10)
    c.set(bx + 3, 6, f_mid); c.set(bx + 4, 6, f_hi)
    c.set(bx + 4, 7, f_mid); c.set(bx + 5, 7, f_hi); c.set(bx + 6, 7, f_mid)
    c.set(bx + 5, 8, f_shd); c.set(bx + 6, 8, f_hi); c.set(bx + 7, 8, f_mid)
    c.set(bx + 5, 9, f_out); c.set(bx + 6, 9, f_mid); c.set(bx + 7, 9, f_shd)
    # Up to head tube (bx+8..bx+9, y=5..7)
    c.set(bx + 8, 5, f_hi); c.set(bx + 9, 5, f_mid)
    c.set(bx + 7, 6, f_hi); c.set(bx + 8, 6, f_mid)
    c.set(bx + 8, 7, f_shd)

    # 4) Wide 3/4 handlebars (bx+6..bx+11, y=1..4)
    c.set(bx + 10, 1, kuro[3]); c.set(bx + 11, 1, kuro[2])  # far right grip
    c.set(bx + 9, 1, steel[5]); c.set(bx + 9, 2, cw[5])     # swept bar
    c.set(bx + 8, 2, steel[6]); c.set(bx + 7, 2, steel[5])
    c.set(bx + 6, 3, kuro[3]);  c.set(bx + 7, 3, kuro[2])   # near left grip
    c.set(bx + 8, 3, steel[5]); c.set(bx + 8, 4, steel[4])  # stem

    # 5) Front wheel (bx+8..bx+11, y=8..13) docked inside galvanized steel hoop
    c.set(bx + 9, 7, f_hi); c.set(bx + 10, 7, f_mid)  # front fender crown
    c.set(bx + 8, 8, asp[2]); c.set(bx + 9, 8, asp[1]); c.set(bx + 10, 8, kuro[1])
    c.set(bx + 8, 9, asp[1]); c.set(bx + 9, 9, cw[4]);  c.set(bx + 10, 9, steel[4]); c.set(bx + 11, 9, kuro[1])
    c.set(bx + 8, 10, kuro[1]); c.set(bx + 9, 10, steel[5]); c.set(bx + 10, 10, steel[3]); c.set(bx + 11, 10, asp[0])
    c.set(bx + 8, 11, kuro[1]); c.set(bx + 9, 11, steel[4]); c.set(bx + 10, 11, kuro[1]); c.set(bx + 11, 11, kuro[0])
    c.set(bx + 9, 12, asp[0]); c.set(bx + 10, 12, kuro[0])

    # 6) Front wire basket (bx+8..bx+12, y=3..6) or sporty front lamp
    if has_basket:
        c.hline(bx + 9, bx + 12, 3, steel[5])
        c.set(bx + 9, 4, steel[5])
        c.set(bx + 10, 4, kuro[2]); c.set(bx + 11, 4, kuro[2])
        if parcel_col is not None:
            c.set(bx + 10, 3, parcel_col)
            c.set(bx + 11, 4, parcel_col)
        c.set(bx + 12, 4, steel[4])
        c.hline(bx + 9, bx + 12, 5, cw[4])
        c.set(bx + 12, 5, steel[3])
        c.set(bx + 9, 6, steel[3]); c.set(bx + 10, 6, steel[2]); c.set(bx + 11, 6, steel[3]); c.set(bx + 12, 6, steel[1])
    else:
        c.set(bx + 9, 4, yel[5])   # bright commuter headlamp
        c.set(bx + 10, 4, steel[5])
        c.set(bx + 9, 6, f_mid)

    # 7) Galvanized steel wheel-slot hoop embracing front tire (bx+7..bx+12, y=9..13)
    c.set(bx + 7, 10, steel[5]); c.set(bx + 7, 11, steel[4]); c.set(bx + 7, 12, steel[3])
    c.set(bx + 8, 9, cw[4]); c.set(bx + 11, 9, steel[5])
    c.set(bx + 12, 10, steel[4]); c.set(bx + 12, 11, steel[3]); c.set(bx + 12, 12, steel[2])


def gen_bike_row_a() -> Path:
    c = Canvas(48, 16)
    steel, cw = R["steel"], R["coolwhite"]
    navy, cream, red, maple = R["navy"], R["cream"], R["red"], R["maple"]
    wood, cedar, kuro = R["wood"], R["cedar"], R["kuro"]

    # --- Unified Ground Contact Shadow across all 3 bikes & rack rail ---
    for y in range(11, 15):
        for x in range(2, 46):
            if y == 11 and x > 42:
                continue
            c.shadow(x, y, inner=(y <= 13 and 3 <= x <= 44))
    for x in range(4, 46):
        c.shadow(x, 15, inner=(6 <= x <= 43))
    c.shadow(46, 13, inner=False)
    c.shadow(46, 14, inner=False)

    # --- Continuous Galvanized Steel Ground Channel Rail (x=3..45, y=12..13) ---
    c.hline(3, 45, 12, steel[4])
    for x in range(4, 45, 3):
        c.set(x, 12, steel[5])
    c.hline(3, 45, 13, steel[2])
    c.set(3, 12, cw[4]); c.set(3, 13, steel[3])
    c.set(45, 12, steel[3]); c.set(45, 13, steel[1])
    # End & divider anchor plates
    for ax in (3, 16, 30, 44):
        c.set(ax, 13, steel[4])
        c.set(ax, 14, steel[1])

    # --- 3 Varied Bikes Parked in Angled 3/4 Echelon (slots bx = 3, 17, 31) ---
    # Bike 1 (bx=3): Deep Navy Mamachari with wire basket & brown leather saddle
    draw_echelon_rack_bike_right(
        c,
        bx=3,
        frame_cols=[navy[5], navy[4], navy[2], navy[0]],
        saddle_cols=[cedar[5], wood[5], wood[2]],
        has_basket=True,
        parcel_col=None,
    )
    # Bike 2 (bx=17): Warm Cream Mamachari with wire basket (+ tan shopping bag) & brown saddle
    draw_echelon_rack_bike_right(
        c,
        bx=17,
        frame_cols=[cream[6], cream[5], cream[3], cream[1]],
        saddle_cols=[cedar[5], cedar[4], wood[2]],
        has_basket=True,
        parcel_col=cedar[5],
    )
    # Bike 3 (bx=31): Crimson-Red Commuter Bike with basket/headlamp & dark racing saddle
    draw_echelon_rack_bike_right(
        c,
        bx=31,
        frame_cols=[red[5], red[4], red[2], maple[0]],
        saddle_cols=[kuro[4], kuro[3], kuro[1]],
        has_basket=True,
        parcel_col=None,
    )

    # Re-affirm crisp front hoop base welds along y=13 so tires & hoops sit locked in the channel
    for bx in (3, 17, 31):
        c.set(bx + 7, 13, steel[4])
        c.set(bx + 8, 13, cw[4])
        c.set(bx + 11, 13, steel[3])
        c.set(bx + 12, 13, steel[2])

    return c.save("mc-ogv2-prop-bike-row-a.png")


# =============================================================================
# 4. mc-ogv2-prop-bike-row-c.png (48x16, 3x1) - Modern Steel U-Bar Bike Rack
# =============================================================================
def draw_ubar_rack_bike_left(
    c: Canvas,
    bx: int,
    frame_cols: list[tuple[int, int, int, int]],
    saddle_cols: list[tuple[int, int, int, int]],
    sport_bar: bool = False,
) -> None:
    """Draw one 3/4 diagonal urban bike facing front-left beside a modern steel U-bar stand.

    Footprint: x = bx .. bx+12 (13px wide), y = 1 .. 13.
    """
    f_hi, f_mid, f_shd, f_out = frame_cols
    s_hi, s_mid, s_shd = saddle_cols
    asp, kuro, steel, cw = R["asphalt"], R["kuro"], R["steel"], R["coolwhite"]
    yel = R["yellow"]

    # 1) Rear wheel (back-right: bx+8..bx+11, y=4..10)
    c.set(bx + 8, 4, f_hi); c.set(bx + 9, 4, f_mid)
    c.set(bx + 8, 5, asp[2]); c.set(bx + 9, 5, asp[1]); c.set(bx + 10, 5, kuro[1])
    c.set(bx + 8, 6, steel[4]); c.set(bx + 9, 6, cw[4]); c.set(bx + 10, 6, asp[1])
    c.set(bx + 8, 7, steel[3]); c.set(bx + 9, 7, steel[4]); c.set(bx + 10, 7, kuro[1])
    c.set(bx + 8, 8, asp[1]);  c.set(bx + 9, 8, steel[3]); c.set(bx + 10, 8, asp[0])
    c.set(bx + 9, 9, asp[0]);  c.set(bx + 10, 9, kuro[0])

    # 2) Saddle (bx+6..bx+9, y=3..4)
    c.set(bx + 6, 3, s_hi); c.set(bx + 7, 3, s_mid); c.set(bx + 8, 3, s_mid)
    c.set(bx + 6, 4, s_shd); c.set(bx + 7, 4, s_shd)
    c.set(bx + 7, 5, steel[4])

    # 3) Painted 3/4 urban frame (bx+3..bx+8, y=5..10)
    c.set(bx + 3, 5, f_hi); c.set(bx + 4, 5, f_mid)
    if sport_bar:
        c.hline(bx + 4, bx + 7, 5, f_hi)  # sporty horizontal top tube
    c.set(bx + 4, 6, f_hi); c.set(bx + 5, 6, f_mid); c.set(bx + 7, 6, f_mid)
    c.set(bx + 4, 7, f_mid); c.set(bx + 5, 7, f_hi); c.set(bx + 6, 7, f_mid); c.set(bx + 7, 7, f_shd)
    c.set(bx + 5, 8, f_mid); c.set(bx + 6, 8, f_shd); c.set(bx + 7, 8, f_out)
    c.set(bx + 5, 9, steel[4]); c.set(bx + 6, 9, f_out)  # crankset

    # 4) Wide 3/4 handlebars on front-left (bx+1..bx+6, y=1..4)
    c.set(bx + 1, 1, kuro[3]); c.set(bx + 2, 1, steel[5])   # far grip
    c.set(bx + 3, 2, cw[5]);   c.set(bx + 4, 2, steel[6])   # bar
    c.set(bx + 5, 3, kuro[3]); c.set(bx + 6, 3, kuro[2])    # near grip
    c.set(bx + 3, 3, steel[5]); c.set(bx + 3, 4, steel[4])  # stem
    c.set(bx + 2, 4, yel[5])                                # compact front urban LED lamp

    # Optional sleek front commuter basket on non-sport bikes (bx+0..bx+2, y=4..6)
    if not sport_bar:
        c.set(bx + 0, 4, steel[5]); c.set(bx + 1, 4, kuro[2]); c.set(bx + 2, 4, steel[4])
        c.set(bx + 0, 5, cw[4]);    c.set(bx + 1, 5, steel[4]); c.set(bx + 2, 5, steel[3])
        c.set(bx + 0, 6, steel[3]); c.set(bx + 1, 6, steel[2])

    # 5) Front wheel on front-left (bx+1..bx+4, y=7..12) resting on concrete pad
    c.set(bx + 2, 6, f_hi); c.set(bx + 3, 6, f_mid)  # front fender
    c.set(bx + 1, 7, asp[2]); c.set(bx + 2, 7, asp[1]); c.set(bx + 3, 7, kuro[1])
    c.set(bx + 1, 8, asp[2]); c.set(bx + 2, 8, cw[4]);  c.set(bx + 3, 8, steel[4]); c.set(bx + 4, 8, kuro[1])
    c.set(bx + 1, 9, asp[1]); c.set(bx + 2, 9, steel[5]); c.set(bx + 3, 9, steel[3]); c.set(bx + 4, 9, asp[0])
    c.set(bx + 1, 10, kuro[1]); c.set(bx + 2, 10, steel[3]); c.set(bx + 3, 10, kuro[1]); c.set(bx + 4, 10, kuro[0])
    c.set(bx + 2, 11, asp[0]); c.set(bx + 3, 11, kuro[0])
    c.set(bx + 2, 12, kuro[0]); c.set(bx + 3, 12, R["ink"][0])  # tire contact on concrete

    # 6) Modern Tubular Stainless-Steel U-Bar Stand (Sheffield arch: bx+9..bx+12, y=5..12)
    # Gleaming 3/4 arch top
    c.set(bx + 9, 5, cw[5]); c.set(bx + 10, 5, cw[5]); c.set(bx + 11, 5, steel[6])
    c.set(bx + 12, 6, steel[5])
    # Back U-post descending into concrete pad at y=11
    for yy in range(6, 11):
        c.set(bx + 9, yy, steel[4] if yy < 9 else steel[3])
    c.set(bx + 9, 11, steel[2])
    # Front U-post descending into bolted flange at y=12
    for yy in range(7, 12):
        c.set(bx + 12, yy, steel[6] if yy < 9 else steel[5])
        c.set(bx + 11, yy, steel[2]) if yy == 6 else None
    c.set(bx + 11, 12, steel[4]); c.set(bx + 12, 12, cw[4])


def gen_bike_row_c() -> Path:
    c = Canvas(48, 16)
    conc, pav = R["concrete"], R["pavement"]
    teal, yel, org = R["teal"], R["yellow"], R["orange"]
    cw, steel, kuro = R["coolwhite"], R["steel"], R["kuro"]
    wood, cedar = R["wood"], R["cedar"]

    # --- Ground Contact Shadow beneath Concrete Rack Pad (y=13..15, x=2..46) ---
    for x in range(2, 47):
        c.shadow(x, 14, inner=(3 <= x <= 45))
    for x in range(4, 46):
        c.shadow(x, 15, inner=(5 <= x <= 44))
    c.shadow(46, 12, inner=False)
    c.shadow(46, 13, inner=True)

    # --- Bevelled 3/4 Urban Concrete Parking Curb Pad (x=2..45, y=10..13) ---
    # Top edge bevel (y=10)
    c.hline(3, 44, 10, conc[3])
    c.set(2, 10, conc[2]); c.set(45, 10, pav[1])
    # Sunlit 3/4 concrete top deck (y=11..12) with clean expansion joints at x=16, 31
    for y in (11, 12):
        for x in range(2, 46):
            if x == 2:
                c.set(x, y, conc[4] if y == 11 else conc[3])
            elif x == 45:
                c.set(x, y, pav[1])
            elif x in (16, 31):
                c.set(x, y, conc[2])  # crisp slab expansion seam
            else:
                c.set(x, y, conc[5] if (y == 12 and x < 34) else conc[4])
    # Shaded front vertical concrete curb riser (y=13)
    for x in range(2, 46):
        if x in (16, 31):
            c.set(x, 13, pav[0])
        elif x == 45:
            c.set(x, 13, pav[0])
        else:
            c.set(x, 13, conc[2] if x < 32 else conc[1])

    # Subtle diagonal bike shadow cast onto concrete pad
    for sx in (6, 7, 21, 22, 36, 37):
        c.set(sx, 11, conc[2])
        c.set(sx + 1, 12, conc[2])

    # --- 3 Distinct Urban Bikes + Steel U-Bar Stands (slots bx = 2, 17, 32) ---
    # Bike 1 (bx=2): Mint / Teal urban city bike
    draw_ubar_rack_bike_left(
        c,
        bx=2,
        frame_cols=[teal[5], teal[4], teal[2], teal[0]],
        saddle_cols=[cedar[5], wood[5], wood[2]],
        sport_bar=False,
    )
    # Bike 2 (bx=17): Sunny Yellow / Ochre sporty cross bike
    draw_ubar_rack_bike_left(
        c,
        bx=17,
        frame_cols=[yel[5], yel[4], org[3], yel[1]],
        saddle_cols=[kuro[4], kuro[3], kuro[1]],
        sport_bar=True,
    )
    # Bike 3 (bx=32): Brushed Silver-Gray commuter bike
    draw_ubar_rack_bike_left(
        c,
        bx=32,
        frame_cols=[cw[5], cw[3], steel[3], steel[1]],
        saddle_cols=[wood[5], wood[4], wood[1]],
        sport_bar=False,
    )

    return c.save("mc-ogv2-prop-bike-row-c.png")


# =============================================================================
# 5. mc-ogv2-prop-moto-c.png (32x16, 2x1) - Japanese 50cc Super Cub Scooter
# =============================================================================
def gen_moto_c() -> Path:
    c = Canvas(32, 16)
    teal, cream, white = R["teal"], R["cream"], R["white"]
    steel, cw, asp, kuro = R["steel"], R["coolwhite"], R["asphalt"], R["kuro"]
    wood, cedar = R["wood"], R["cedar"]
    red, org, yel = R["red"], R["orange"], R["yellow"]

    # --- Grounded Contact Shadow (bottom-right weighted under scooter & stand) ---
    for x in range(5, 29):
        c.shadow(x, 14, inner=(6 <= x <= 27))
    for x in range(6, 28):
        c.shadow(x, 15, inner=(8 <= x <= 25))
    c.shadow(29, 14, inner=False)
    c.shadow(28, 13, inner=False)

    # --- Chunky 6x6 Scooter Wheels (Rear x=6..11, y=8..13; Front x=21..26, y=8..13) ---
    for wx in (6, 21):
        # Tire ring
        c.hline(wx + 1, wx + 4, 8, asp[2])
        c.hline(wx + 1, wx + 4, 13, kuro[0])
        c.vline(wx, 9, 12, asp[1])
        c.set(wx, 9, asp[2])
        c.vline(wx + 5, 9, 12, kuro[0])
        c.set(wx + 5, 9, asp[0])
        # Chrome drum-brake wheel hub (4x4 interior)
        c.rect(wx + 1, 9, wx + 4, 12, kuro[2])
        c.set(wx + 2, 9, cw[4]);  c.set(wx + 3, 9, steel[5])
        c.set(wx + 1, 10, steel[5]); c.set(wx + 2, 10, cw[5]); c.set(wx + 3, 10, steel[4]); c.set(wx + 4, 10, steel[2])
        c.set(wx + 1, 11, steel[3]); c.set(wx + 2, 11, steel[4]); c.set(wx + 3, 11, steel[3]); c.set(wx + 4, 11, kuro[1])
        c.set(wx + 2, 12, steel[2]); c.set(wx + 3, 12, kuro[1])

    # Center parking stand touching ground (x=14..16, y=12..14)
    c.set(15, 12, steel[3]); c.set(14, 13, kuro[2]); c.set(15, 13, kuro[1])

    # --- Teal Rear Fender Skirt & Underbone Body Fairing (x=5..19, y=6..10) ---
    # Rear skirt arching cleanly over rear wheel (x=5..12, y=7..9)
    c.hline(6, 12, 7, teal[4])
    c.set(7, 7, teal[5]); c.set(8, 7, teal[5])
    c.set(5, 8, teal[3]); c.set(6, 8, teal[4]); c.set(11, 8, teal[3]); c.set(12, 8, teal[3])
    c.set(5, 9, teal[1])
    # Red tail lamp & amber rear blinker on rear fender tip (x=4..5, y=7..8)
    c.set(4, 7, red[4]); c.set(4, 8, red[2]); c.set(5, 7, org[4])

    # Under-seat teal side cover & step-through floorboard (x=11..19, y=7..10)
    c.rect(11, 7, 15, 9, teal[3])
    c.hline(11, 14, 7, teal[4])
    c.set(13, 8, cream[5]); c.set(14, 8, cream[4])  # classic cream side-badge emblem!
    c.hline(12, 18, 9, teal[2])
    c.hline(13, 19, 10, teal[1])
    # Step-through 3/4 rubber floorboard mat (x=16..18, y=8..9)
    c.set(16, 8, kuro[3]); c.set(17, 8, kuro[3])
    c.set(16, 9, teal[3]); c.set(17, 9, teal[3]); c.set(18, 9, teal[2])

    # --- Horizontal Gleaming Chrome Muffler & Engine Crankcase (x=5..18, y=10..12) ---
    # Finned silver 50cc horizontal engine block (x=15..18, y=10..11)
    c.set(15, 10, steel[5]); c.set(16, 10, cw[4]); c.set(17, 10, steel[4]); c.set(18, 10, steel[3])
    c.set(15, 11, steel[3]); c.set(16, 11, steel[4]); c.set(17, 11, steel[2])
    # Long horizontal Super Cub chrome exhaust pipe extending past rear axle (x=5..14, y=11..12)
    c.hline(5, 14, 11, cw[5])
    c.set(5, 11, steel[5]); c.set(13, 11, steel[5]); c.set(14, 11, steel[4])
    c.hline(6, 14, 12, steel[2])
    c.set(5, 12, kuro[2])

    # --- Iconic Cream Leg-Shield Fairing & Teal Front Nose/Fender (x=18..26, y=4..10) ---
    # Curved cream leg-shield (x=18..21, y=4..10) with 3/4 inner & outer shading
    c.set(19, 4, cream[6]); c.set(20, 4, cream[5])
    c.set(18, 5, cream[4]); c.set(19, 5, white[6]); c.set(20, 5, cream[5])
    c.set(18, 6, cream[3]); c.set(19, 6, cream[6]); c.set(20, 6, cream[5])
    c.set(18, 7, cream[3]); c.set(19, 7, cream[5]); c.set(20, 7, cream[4])
    c.set(18, 8, cream[2]); c.set(19, 8, cream[5]); c.set(20, 8, cream[4])
    c.set(18, 9, cream[2]); c.set(19, 9, cream[4]); c.set(20, 9, cream[3])
    c.set(19, 10, cream[2]); c.set(20, 10, cream[1])

    # Teal front apron & curved front fender over front wheel (x=21..26, y=4..9)
    c.set(21, 4, teal[4]); c.set(22, 4, teal[3])
    c.set(21, 5, teal[4]); c.set(22, 5, teal[3])
    c.set(21, 6, teal[3]); c.set(22, 6, teal[4])
    # Curved teal front fender (y=7..8, x=21..26)
    c.set(21, 7, teal[4]); c.set(22, 7, teal[5]); c.set(23, 7, teal[5]); c.set(24, 7, teal[4]); c.set(25, 7, teal[3])
    c.set(20, 8, teal[2]); c.set(26, 8, teal[2])
    # Front fork leg & chrome axle link (22,8 -> 23,10)
    c.set(22, 8, teal[3]); c.set(23, 9, steel[5]); c.set(23, 10, cw[5])

    # --- Handlebar Cowling, Mirrors, Blinker & Round Headlight (x=18..24, y=1..3) ---
    c.set(19, 1, cw[5])                          # chrome rear-view mirror
    c.set(20, 1, kuro[3])                        # far left handlebar grip
    c.set(20, 2, teal[5]); c.set(21, 2, teal[4]) # teal handlebar shroud top
    c.set(18, 3, kuro[3]); c.set(19, 3, kuro[2]) # near right handlebar grip
    c.set(20, 3, teal[4]); c.set(21, 3, teal[3])
    # Round chrome-rimmed headlight + amber turn signal
    c.set(22, 2, steel[6]); c.set(23, 2, white[6])
    c.set(22, 3, yel[5]);   c.set(23, 3, yel[4])
    c.set(22, 4, org[4])                         # amber front winker

    # --- Plush Brown Ribbed Leather Saddle (3/4 top cushion: x=10..15, y=4..6) ---
    c.set(10, 4, cedar[5]); c.set(11, 4, cedar[6]); c.set(12, 4, cedar[5])
    c.set(13, 4, cedar[6]); c.set(14, 4, cedar[4])
    c.set(10, 5, wood[5]);  c.set(11, 5, cedar[4]); c.set(12, 5, wood[5])
    c.set(13, 5, cedar[4]); c.set(14, 5, wood[4]);  c.set(15, 5, wood[3])
    c.hline(10, 15, 6, wood[2])
    c.set(15, 6, wood[1])

    # --- Rear Delivery Cargo Box on Chrome Rack (3/4 lid + body: x=3..9, y=1..6) ---
    # Chrome rear luggage carrier rail under box (y=6, x=4..9)
    c.hline(4, 9, 6, steel[5])
    c.set(4, 6, steel[3]); c.set(9, 6, steel[3])
    # 3/4 flat top lid of delivery box (y=1..2, x=3..8) - crisp 40% top face!
    c.hline(4, 8, 1, cream[4])
    c.set(3, 2, cream[5]); c.hline(4, 8, 2, white[6]); c.set(8, 2, cream[5])
    # Lid lip & teal accent band (y=3, x=3..8)
    c.set(3, 3, cream[3]); c.hline(4, 7, 3, teal[3]); c.set(8, 3, teal[4]); c.set(9, 3, steel[5])  # silver latch!
    # Box vertical side/rear walls (y=4..5, x=3..8)
    c.set(3, 4, cream[2]); c.set(4, 4, cream[5]); c.set(5, 4, cream[5]); c.set(6, 4, cream[4]); c.set(7, 4, cream[4]); c.set(8, 4, cream[3])
    c.set(3, 5, cream[1]); c.set(4, 5, cream[4]); c.set(5, 5, cream[4]); c.set(6, 5, cream[3]); c.set(7, 5, cream[3]); c.set(8, 5, cream[2])

    return c.save("mc-ogv2-prop-moto-c.png")


# =============================================================================
# 6. mc-ogv2-prop-hydrant-a.png (16x16, 1x1) - Urban Crimson Fire Hydrant
# =============================================================================
def gen_hydrant_a() -> Path:
    c = Canvas(16, 16)
    red, maple = R["red"], R["maple"]
    yel, org = R["yellow"], R["orange"]
    steel, cw = R["steel"], R["coolwhite"]
    conc, pav = R["concrete"], R["pavement"]

    # --- Grounded Contact Shadow (bottom-right weighted) ---
    for x in range(4, 14):
        c.shadow(x, 14, inner=(5 <= x <= 12))
    for x in range(5, 13):
        c.shadow(x, 15, inner=(6 <= x <= 11))
    c.shadow(13, 13, inner=True)
    c.shadow(14, 13, inner=False)

    # --- 3/4 Concrete Curb Base Plinth (x=3..12, y=12..14) ---
    # Sunlit top bevel of concrete pad (y=12)
    c.set(4, 12, conc[5]); c.set(5, 12, conc[5]); c.set(6, 12, conc[4])
    c.set(9, 12, conc[4]); c.set(10, 12, conc[3]); c.set(11, 12, conc[2])
    # Front concrete riser (y=13..14)
    c.set(3, 13, conc[3]); c.set(4, 13, conc[4]); c.hline(5, 9, 13, conc[3])
    c.set(10, 13, conc[2]); c.set(11, 13, conc[1]); c.set(12, 13, pav[0])
    c.hline(4, 11, 14, pav[1])
    c.set(10, 14, pav[0]); c.set(11, 14, pav[0])

    # --- Flanged Cast-Iron Hydrant Base Collar & Bolts (x=4..11, y=11..12) ---
    c.set(4, 11, red[2]); c.set(5, 11, cw[4]); c.set(6, 11, red[4])
    c.set(7, 11, red[3]); c.set(8, 11, red[2]); c.set(9, 11, steel[4])
    c.set(10, 11, red[1]); c.set(11, 11, maple[0])
    c.set(5, 12, red[3]); c.set(6, 12, red[4]); c.set(7, 12, cw[4])
    c.set(8, 12, red[2]); c.set(9, 12, red[1]); c.set(10, 12, maple[0])

    # --- Cylindrical Crimson Barrel (x=5..10, y=5..10) with Specular Shading ---
    for y in range(5, 11):
        c.set(5, y, red[1] if y < 9 else maple[1])   # left material-tinted edge
        c.set(6, y, red[5] if y < 8 else red[4])     # crisp sunlit cylindrical specular strip!
        c.set(7, y, red[4] if y < 9 else red[3])     # core crimson lit face
        c.set(8, y, red[3] if y < 9 else red[2])     # mid crimson transition
        c.set(9, y, red[1])                          # deep cylindrical shadow
        c.set(10, y, maple[0])                       # right dark crimson outline

    # --- Side & Front Brass Hose Nozzles + Safety Chain ---
    # Left protruding brass nozzle cap (x=3..4, y=6..8)
    c.set(3, 6, yel[5]); c.set(4, 6, yel[4])
    c.set(3, 7, yel[3]); c.set(4, 7, org[3])
    c.set(3, 8, yel[1]); c.set(4, 8, yel[0])
    # Right protruding brass nozzle cap (x=11..12, y=6..8, shaded side)
    c.set(11, 6, yel[4]); c.set(12, 6, yel[3])
    c.set(11, 7, org[2]); c.set(12, 7, yel[2])
    c.set(11, 8, yel[0]); c.set(12, 8, yel[0])
    # Front central large pumper steamer cap (x=7..8, y=7..8) + silver chain drape
    c.set(7, 7, yel[5]); c.set(8, 7, yel[4])
    c.set(7, 8, yel[3]); c.set(8, 8, yel[1])
    c.set(5, 9, steel[4]); c.set(6, 9, steel[5])  # safety chain link glint

    # --- 3/4 Domed & Flanged Bolted Bonnet Cap (x=4..11, y=1..5) ---
    # Wide upper bolted flange collar (y=4..5, x=4..11)
    c.set(4, 4, red[3]); c.set(5, 4, cw[5]);  c.set(6, 4, red[5]); c.set(7, 4, red[4])
    c.set(8, 4, red[3]); c.set(9, 4, steel[5]); c.set(10, 4, red[2]); c.set(11, 4, maple[0])
    c.set(4, 5, maple[1]); c.set(5, 5, red[3]); c.set(6, 5, red[4]); c.set(7, 5, cw[4])
    c.set(8, 5, red[2]); c.set(9, 5, red[1]); c.set(10, 5, maple[0]); c.set(11, 5, maple[0])

    # Rounded 3/4 top dome (y=2..3, x=5..10) showing sunlit upper bonnet surface
    c.set(6, 2, red[5]); c.set(7, 2, red[4]); c.set(8, 2, red[3]); c.set(9, 2, red[1])
    c.set(5, 3, red[2]); c.set(6, 3, red[5]); c.set(7, 3, red[5])
    c.set(8, 3, red[4]); c.set(9, 3, red[2]); c.set(10, 3, maple[1])

    # Pentagonal top brass operating spindle nut (x=7..8, y=1..2)
    c.set(7, 1, yel[5]); c.set(8, 1, yel[3])
    c.set(7, 2, yel[4]); c.set(8, 2, org[2])

    return c.save("mc-ogv2-prop-hydrant-a.png")


def main() -> None:
    outputs = [
        gen_bike_a(),
        gen_bike_c(),
        gen_bike_row_a(),
        gen_bike_row_c(),
        gen_moto_c(),
        gen_hydrant_a(),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
