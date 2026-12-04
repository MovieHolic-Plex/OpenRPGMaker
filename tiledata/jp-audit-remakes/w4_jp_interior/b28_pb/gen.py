#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 28 (`b28_pb`).

Generates 6 Gold-standard 3/4 top-down & wall-mounted RPG interior objects for `jp-city`:
  1. jp-ogv2-in-pb-map-board.png (32x32, 2x2) - Wooden-framed neighborhood map board
  2. jp-ogv2-in-pb-mural.png     (48x32, 3x2) - Sento ceramic tile Mt. Fuji mural
  3. jp-ogv2-in-po-mail-bag.png  (16x16, 1x1) - Leaning pair of taupe canvas mail sacks
  4. jp-ogv2-in-po-counter.png   (16x32, 1x2) - Post office counter w/ clear acrylic divider
  5. jp-ogv2-in-po-mail-cart.png (16x32, 1x2) - Red-frame postal wire-mesh mail cart
  6. jp-ogv2-in-po-poster.png    (16x32, 1x2) - Pin-mounted wall notice poster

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
        """Paint contact/wall shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-pb-map-board.png (32x32, 2x2) - Neighborhood Wall Map Board
# =============================================================================
def gen_pb_map_board() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    white, cw, cream, kinari = R["white"], R["coolwhite"], R["cream"], R["kinari"]
    straw, pnk, org, yel = R["straw"], R["pink"], R["orange"], R["yellow"]
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    glass, blue, teal = R["glass"], R["blue"], R["teal"]
    red, maple, steel = R["red"], R["maple"], R["steel"]

    # --- Subtle Wall-Mount Cast Shadow (bottom y=30 & right x=30) ---
    for x in range(2, 31):
        c.shadow(x, 30, inner=(x < 29))
    for y in range(3, 30):
        c.shadow(30, y, inner=(y < 28))

    # --- Varnished Cedar & Keyaki Wooden Frame (x=1..29, y=1..29) ---
    # Outer dark-wood silhouette (zero #000000)
    c.rect(1, 1, 29, 29, dw[1])
    c.hline(1, 29, 1, wood[1])
    c.vline(1, 1, 29, wood[1])
    c.hline(1, 29, 29, dw[0])
    c.vline(29, 1, 29, dw[0])

    # Beveled warm wooden molding (x=2..28, y=2..27) + protruding bottom tray (y=28)
    for x in range(2, 29):
        c.set(x, 2, cedar[6] if x < 16 else (cedar[5] if x % 4 != 0 else wood[4]))
        c.set(x, 3, wood[3] if x < 20 else wood[2])
        c.set(x, 27, cedar[4] if x < 18 else wood[3])
        # Protruding lower wooden ledge / pointer tray at y=28
        c.set(x, 28, cedar[5] if x < 14 else cedar[4])
    for y in range(2, 28):
        c.set(2, y, cedar[5] if y < 16 else cedar[4])
        c.set(3, y, wood[3] if y < 18 else wood[2])
        c.set(27, y, cedar[3] if y < 14 else wood[3])
        c.set(28, y, wood[2] if y < 16 else wood[1])

    # Mitered corner join lines & brass wall-mounting corner plates
    c.set(2, 2, yel[4]); c.set(3, 2, cedar[4]); c.set(2, 3, cedar[4])
    c.set(28, 2, yel[3]); c.set(27, 3, wood[1])
    c.set(2, 27, yel[3]); c.set(28, 27, yel[2])

    # --- Detailed Japanese Chome Neighborhood Map Canvas (x=4..26, y=4..26) ---
    # Base paper tone
    for y in range(4, 27):
        for x in range(4, 27):
            c.set(x, y, cream[5] if (x + y) < 30 else cream[4])

    # 1) Color-coded Residential & Commercial Chome Blocks (before roads & river)
    # Block NW (x=4..9, y=4..11): Warm cream-yellow residential ward
    for y in range(4, 12):
        for x in range(4, 10):
            c.set(x, y, yel[5] if (x + y) % 5 != 0 else straw[5])
    # Tiny house/block roof plots inside NW block (no text!)
    c.rect(5, 5, 6, 6, straw[3])
    c.rect(8, 5, 9, 7, straw[3])
    c.rect(5, 8, 7, 10, straw[4])

    # Block N-Center (x=12..18, y=4..8): Terracotta/peach commercial district
    for y in range(4, 9):
        for x in range(12, 19):
            c.set(x, y, org[5] if (x + y) % 4 != 0 else kinari[4])
    c.rect(13, 5, 15, 6, org[4])
    c.rect(17, 5, 18, 7, org[4])

    # Block Center (x=12..17, y=10..15): Warm straw/ochre civic block
    for y in range(10, 16):
        for x in range(12, 18):
            c.set(x, y, straw[5] if x < 16 else straw[4])
    c.rect(13, 11, 16, 13, straw[3])
    c.set(14, 12, straw[5])  # courtyard building plot

    # Block W-Park (x=4..9, y=14..20): Neighborhood lush green park!
    for y in range(14, 21):
        for x in range(4, 10):
            c.set(x, y, grn[4] if ((x + y) % 2 == 0) else fol[5])
    # Winding sandy park footpath & pond + rounded tree canopies
    c.set(4, 17, cream[5]); c.set(5, 17, cream[5]); c.set(6, 18, cream[5])
    c.set(7, 18, glass[5]); c.set(8, 18, glass[4])  # tiny park pond
    for tx, ty in [(5, 15), (8, 15), (5, 19), (8, 20)]:
        c.set(tx, ty, fol[6])
        c.set(tx + 1, ty, fol[3])

    # Block SW (x=4..9, y=22..26): Soft rose-tan residential block
    for y in range(22, 27):
        for x in range(4, 10):
            c.set(x, y, kinari[4] if (x + y) % 3 != 0 else pnk[5])
    c.rect(5, 23, 6, 25, pnk[4])
    c.rect(8, 23, 9, 24, kinari[2])

    # Block S-Center (x=12..17, y=18..26): Divided into upper lavender-grey & lower meadow-moss block
    for y in range(18, 22):
        for x in range(12, 18):
            c.set(x, y, cw[4] if x < 16 else cw[3])
    c.rect(13, 19, 15, 20, cw[2])
    for y in range(23, 27):
        for x in range(12, 18):
            c.set(x, y, moss[5] if (x + y) % 2 == 0 else grn[5])
    c.set(14, 24, fol[4]); c.set(16, 25, fol[4])

    # Block Far-East across the river (x=23..26, y=4..26): Quiet east-bank district & greenbelt
    for y in range(4, 27):
        for x in range(22, 27):
            if y < 12:
                c.set(x, y, kinari[4] if x < 26 else kinari[3])
            elif y < 19:
                c.set(x, y, fol[5] if (x + y) % 2 == 0 else moss[4])
            else:
                c.set(x, y, yel[5] if x < 26 else straw[4])
    c.rect(24, 5, 25, 8, kinari[2])
    c.rect(24, 22, 25, 24, straw[3])

    # 2) Meandering Blue River & Green Embankment (curving from top-right x=20..22 to S-E x=18..21)
    river_center = {
        4: 21, 5: 21, 6: 21, 7: 20, 8: 20, 9: 20,
        10: 19, 11: 19, 12: 19, 13: 19, 14: 20, 15: 20,
        16: 20, 17: 21, 18: 21, 19: 21, 20: 20, 21: 20,
        22: 19, 23: 19, 24: 19, 25: 18, 26: 18,
    }
    for y, rcx in river_center.items():
        # Grassy riverbanks (1px each side)
        c.set(rcx - 2, y, moss[5] if y % 2 == 0 else grn[5])
        c.set(rcx + 2, y, moss[4])
        # 3px wide flowing blue water channel
        c.set(rcx - 1, y, glass[5] if y % 3 != 0 else glass[6])
        c.set(rcx, y, blue[4] if (y % 4 != 0) else glass[5])
        c.set(rcx + 1, y, blue[3] if y % 2 == 0 else teal[3])

    # 3) Crisp White Road Network & Two River Bridges (길 = 흰)
    # Main North-South Avenue (x=10..11, y=4..26)
    for y in range(4, 27):
        c.set(10, y, white[6])
        c.set(11, y, white[5] if y < 20 else cw[4])
    # Main East-West Avenue (y=12..13 on west, stepping to y=16..17 across center & bridge!)
    for x in range(4, 11):
        c.set(x, 12, white[6])
        c.set(x, 13, white[5])
    # Secondary East-West streets + two white bridges crossing the river
    for x in range(11, 27):
        c.set(x, 9, white[6])  # Upper cross-street + North Bridge!
    c.hline(19, 21, 8, cw[3])  # Bridge parapet shadow/railing
    for x in range(11, 27):
        c.set(x, 16, white[6])  # Mid avenue + Main Bridge!
        c.set(x, 17, white[5])
    c.hline(19, 22, 15, cw[3])
    # Lower neighborhood cross-street (y=21..22)
    c.hline(4, 10, 21, white[6])
    c.hline(11, 18, 22, white[6])

    # Top- edge & left-edge subtle recessed inner frame shadow onto the map paper
    for x in range(4, 27):
        if c.get(x, 4) == white[6]:
            c.set(x, 4, cw[4])
    c.vline(4, 4, 26, cream[3])
    c.hline(4, 26, 26, cream[3])
    # Re-affirm white road mouths where they meet the frame shadow cleanly
    c.set(10, 4, cw[5]); c.set(11, 4, cw[4])
    c.set(10, 26, cw[4]); c.set(11, 26, cw[3])
    c.set(4, 12, cw[5]); c.set(4, 13, cw[4]); c.set(4, 21, cw[5])

    # 4) Red Map Pushpins (붉은 핀 몇 개) - 4 distinct spherical pins + 1px drop shadow
    pins = [
        (11, 9),   # Central intersection / koban marker
        (6, 7),    # NW residential point
        (15, 19),  # S-center civic point
        (24, 14),  # East riverside point
    ]
    for px, py in pins:
        c.set(px + 1, py + 1, wood[2])   # crisp tiny pin shadow on map
        c.set(px, py, red[3])            # red pin body
        c.set(px - 1, py - 1, red[5])    # bright glossy top-left pin head highlight
        c.set(px, py - 1, red[4])

    # Tiny chalk/marker stick resting on the bottom wooden frame tray (x=21..24, y=28)
    c.set(21, 28, white[6]); c.set(22, 28, white[5]); c.set(23, 28, red[4])

    return c.save("jp-ogv2-in-pb-map-board.png")


# =============================================================================
# 2. jp-ogv2-in-pb-mural.png (48x32, 3x2) - Sento Ceramic Tile Mt. Fuji Mural
# =============================================================================
def gen_pb_mural() -> Path:
    c = Canvas(48, 32)
    tile, glass, blue, navy, teal = R["tile"], R["glass"], R["blue"], R["navy"], R["teal"]
    white, cw, cream, kinari = R["white"], R["coolwhite"], R["cream"], R["kinari"]
    red, org, yel = R["red"], R["orange"], R["yellow"]

    # Strictly ONLY: sky + clouds, crimson sun, Mt. Fuji (+ distant foothills),
    # and water/waves painted on glazed bathhouse ceramic tiles (zero people, zero text!).

    # --- 1) Paint Full Mural Scene Inside (x=2..45, y=2..29) ---
    # Sky gradient (y=2..22): luminous cerulean top -> sky cyan -> soft ivory horizon
    for y in range(2, 23):
        for x in range(2, 46):
            if y <= 5:
                col = blue[4] if y <= 3 else blue[5]
            elif y <= 10:
                col = blue[5] if y <= 8 else glass[5]
            elif y <= 15:
                col = glass[5] if y <= 12 else glass[6]
            elif y <= 19:
                col = glass[6] if x < 30 else cw[5]
            else:
                col = cream[6] if x > 26 else cw[5]
            c.set(x, y, col)

    # Crimson Morning Sun (x=35..41, y=4..10, centered at (38, 7), radius ~3.2)
    for y in range(4, 11):
        for x in range(35, 42):
            dx = x - 38
            dy = y - 7
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                if dx + dy <= -2:
                    c.set(x, y, org[4])
                elif dx + dy <= 0:
                    c.set(x, y, red[4])
                elif dx + dy <= 2:
                    c.set(x, y, red[3])
                else:
                    c.set(x, y, red[2])
            elif d2 <= 13 and (dx + dy < 0):
                # Subtle 1px warm atmospheric rim on sunlit side
                c.set(x, y, glass[6])

    # Sculpted Sento Bathhouse Clouds (flanking Mt. Fuji, y=4..13)
    def paint_cloud(spans: list[tuple[int, int, int]]) -> None:
        # spans: list of (y, x0, x1)
        for idx, (cy, cx0, cx1) in enumerate(spans):
            is_bottom = (idx == len(spans) - 1)
            for cx in range(cx0, cx1 + 1):
                if is_bottom:
                    c.set(cx, cy, cw[4] if cx < (cx0 + cx1) // 2 else cw[3])
                elif idx == 0 or cx <= cx0 + 1:
                    c.set(cx, cy, white[6])
                else:
                    c.set(cx, cy, white[6] if cx < cx1 - 1 else white[5])

    # Upper-left billowing cloud bank (matching legacy composition)
    paint_cloud([
        (5, 7, 11),
        (6, 5, 14),
        (7, 4, 16),
        (8, 6, 15),
    ])
    # Mid-high small cloud drifting left of summit
    paint_cloud([
        (4, 27, 31),
        (5, 25, 33),
        (6, 26, 32),
    ])
    # Low horizon mist cloud on far right below the sun
    paint_cloud([
        (13, 38, 43),
        (14, 36, 45),
        (15, 37, 45),
    ])

    # Distant Foothill Silhouettes Flanking Fuji's Base (y=18..22)
    for x in range(2, 14):
        top_y = 19 + abs(x - 6) // 3
        for y in range(top_y, 23):
            c.set(x, y, tile[4] if y == top_y else tile[3])
    for x in range(36, 46):
        top_y = 19 + abs(x - 42) // 3
        for y in range(top_y, 23):
            c.set(x, y, tile[3] if y == top_y else tile[2])

    # Majestic Mt. Fuji (summit crater x=20..26 at y=7; sweeping concave slopes down to y=22)
    def fuji_bounds(y: int) -> tuple[int, int]:
        # Concave volcanic profile widening gracefully toward the base
        dy = y - 7  # 0..15
        # Left slope stretches from x=20 at y=7 out to x=2 at y=22
        xl = round(20.0 - 0.85 * dy - 0.024 * (dy ** 2))
        # Right slope stretches from x=26 at y=7 out to x=45 at y=22
        xr = round(26.0 + 0.90 * dy + 0.025 * (dy ** 2))
        return max(2, xl), min(45, xr)

    # Jagged snow-line boundary per column x (y=11..15)
    snow_bottom: dict[int, int] = {}
    for x in range(2, 46):
        dist = abs(x - 23)
        # Longer snow gullies down central ridges, tapering on outer shoulders
        gully = [2, 1, 0, 2, 3, 1, 0, 2, 1, 3, 1, 0][(x * 5) % 12]
        sb = 12 + gully - (dist // 7)
        snow_bottom[x] = max(10, min(15, sb))

    for y in range(7, 23):
        xl, xr = fuji_bounds(y)
        # Slight summit crater dip at y=7
        for x in range(xl, xr + 1):
            if y == 7 and x in (22, 23, 24):
                c.set(x, y, cw[5])
                continue
            # Central ridge line drifts slightly right from x=23 to x=25
            ridge_x = 23 + (y - 7) // 5
            on_snow = (y <= snow_bottom[x])

            if on_snow:
                # Crisp sunlit left snowcap vs cool sky-shaded right snow facets
                if x == xl or x == xl + 1:
                    c.set(x, y, white[6])
                elif x == xr:
                    c.set(x, y, cw[3])
                elif x < ridge_x - 1:
                    c.set(x, y, white[6] if (x + y) % 5 != 0 else white[5])
                elif x <= ridge_x + 1:
                    c.set(x, y, cw[5] if y % 2 == 0 else white[6])
                else:
                    c.set(x, y, cw[4] if (x + y) % 3 != 0 else glass[6])
            else:
                # Volcanic blue-indigo slopes with radial ridge facets (top-left lit!)
                rel = x - ridge_x
                if x == xl:
                    c.set(x, y, blue[4])
                elif x == xr:
                    c.set(x, y, navy[1])
                elif rel < -6:
                    c.set(x, y, blue[4] if (x + y) % 4 == 0 else blue[3])
                elif rel < -1:
                    # Sunlit upper-left indigo facet + subtle lava gully rib
                    c.set(x, y, blue[3] if (x * 2 - y) % 5 != 0 else navy[3])
                elif rel <= 2:
                    # Central spine shadow transition
                    c.set(x, y, navy[3] if y < 18 else navy[2])
                elif rel <= 8:
                    c.set(x, y, navy[2] if (x + y) % 4 != 0 else navy[1])
                else:
                    c.set(x, y, navy[1] if y < 20 else tile[1])

    # Crisp snowcap outline accent along upper slopes so Fuji pops against clouds
    for y in range(7, 13):
        xl, xr = fuji_bounds(y)
        c.set(xl, y, cw[4] if y > 8 else white[5])
        c.set(xr, y, tile[4] if y < 11 else navy[3])

    # --- 2) Sparkling Bay / Lake Water & Stylized Rolling Waves (y=23..29, x=2..45) ---
    for y in range(23, 30):
        for x in range(2, 46):
            # Distant shoreline shimmer at y=23
            if y == 23:
                c.set(x, y, glass[6] if (x % 3 != 1) else teal[4])
                continue
            # Water depth gradient: vibrant turquoise-blue midwater -> deeper cobalt foreground
            if y <= 25:
                base = glass[4] if (x + y) % 3 != 0 else teal[3]
            elif y <= 27:
                base = glass[3] if (x + y) % 2 == 0 else blue[3]
            else:
                base = blue[2] if (x + y) % 3 != 0 else glass[2]
            c.set(x, y, base)

    # Shimmering reflection of Fuji's snowcap (x=19..27) & crimson sun (x=37..40) on water
    for ry, rx0, rx1 in [(24, 20, 26), (26, 21, 25), (28, 22, 24)]:
        for rx in range(rx0, rx1 + 1):
            if (rx + ry) % 2 == 0:
                c.set(rx, ry, glass[6] if ry < 28 else glass[5])
    for ry, rx in [(24, 38), (24, 39), (25, 37), (25, 39), (27, 38)]:
        c.set(rx, ry, org[4] if ry == 24 else red[4])

    # Stylized Japanese bathhouse whitecap wave crests across foreground water
    wave_crests = [
        (25, 5, 8), (25, 14, 17), (25, 30, 33),
        (27, 8, 12), (27, 26, 30), (27, 40, 43),
        (29, 3, 7), (29, 16, 20), (29, 33, 37),
    ]
    for wy, wx0, wx1 in wave_crests:
        for wx in range(wx0, wx1 + 1):
            c.set(wx, wy, white[6] if wx in (wx0 + 1, wx0 + 2) else glass[6])
        if wy + 1 <= 29:
            c.hline(wx0 + 1, wx1, wy + 1, blue[1])

    # --- 3) Authentic Glazed Ceramic Tile Grout Grid (8x6px bathhouse tiles!) ---
    # Subtle 1-step glaze modulation along tile seams x=9,17,25,33,41 and y=8,14,20,26
    # so it unmistakably reads as painted ceramic tiles without breaking the painting!
    seam_xs = {9, 17, 25, 33, 41}
    seam_ys = {8, 14, 20, 26}
    # Build quick lookup to nudge a pixel 1 step cooler/darker or add tiny glaze glint
    glaze_darken: dict[tuple[int, int, int, int], tuple[int, int, int, int]] = {
        blue[4]: blue[3], blue[5]: blue[4],
        glass[6]: glass[5], glass[5]: glass[4], glass[4]: glass[3], glass[3]: glass[2],
        cream[6]: cream[5], kinari[5]: kinari[4], cw[5]: cw[4], cw[4]: cw[3],
        white[6]: cw[5], white[5]: cw[4],
        navy[3]: navy[2], navy[2]: navy[1], blue[3]: blue[2],
        teal[3]: teal[2], teal[4]: teal[3],
        red[4]: red[3], red[3]: red[2],
    }
    for y in range(2, 30):
        for x in range(2, 46):
            if (x in seam_xs) or (y in seam_ys):
                cur = c.get(x, y)
                if cur in glaze_darken:
                    c.set(x, y, glaze_darken[cur])
            # Tiny specular ceramic glaze glint on upper-left corner of selected tiles
            elif ((x - 1) in seam_xs) and ((y - 1) in seam_ys) and ((x + y) % 16 == 3):
                if y < 22 and c.get(x, y) in (blue[5], glass[5], glass[6]):
                    c.set(x, y, white[6])

    # --- 4) Glazed Ceramic Molding Frame (x=0..47, y=0..31) ---
    # Outer dark slate-blue glaze rim (zero #000000!)
    c.hline(0, 47, 0, tile[0])
    c.hline(0, 47, 31, navy[0])
    c.vline(0, 0, 31, tile[0])
    c.vline(47, 0, 31, navy[0])

    # Inner ceramic frame bevel (x=1..46, y=1..30) with tile-joint notches every 8px
    for x in range(1, 47):
        is_joint = (x in seam_xs)
        c.set(x, 1, tile[4] if is_joint else (cw[5] if x < 30 else tile[6]))
        c.set(x, 30, tile[1] if is_joint else tile[2])
    for y in range(1, 31):
        is_joint = (y in seam_ys)
        c.set(1, y, tile[4] if is_joint else tile[6])
        c.set(46, y, tile[1] if is_joint else tile[2])
    c.set(1, 1, white[6])
    c.set(46, 1, tile[4])
    c.set(1, 30, tile[4])
    c.set(46, 30, tile[1])

    return c.save("jp-ogv2-in-pb-mural.png")


# =============================================================================
# 3. jp-ogv2-in-po-mail-bag.png (16x16, 1x1) - Pair of Taupe Canvas Mail Sacks
# =============================================================================
def gen_po_mail_bag() -> Path:
    c = Canvas(16, 16)
    stone, soil, earth, kinari = R["stone"], R["soil"], R["earth"], R["kinari"]
    red, maple = R["red"], R["maple"]

    # Taupe / grayish-brown heavy postal canvas ramp (darkest outline -> sunlit highlight)
    # Blending soil/stone/kinari for authentic Japanese 회갈색 천 우편 자루
    bag = [
        soil[0],    # 0: warm dark canvas outline (#2a1a24, zero pure black)
        soil[1],    # 1: deep crease / overlap shadow
        stone[2],   # 2: shaded taupe canvas (#6d6363)
        earth[1],   # 3: warm mid-shadow canvas (#7e5c44)
        stone[3],   # 4: midtone grayish-brown canvas (#928484)
        stone[4],   # 5: lit taupe canvas (#aa9a94)
        kinari[3],  # 6: sunlit upper-left canvas shoulder (#d6c4b4)
    ]

    # --- Ground Contact Shadow (y=14..15, x=2..15) ---
    for x in range(2, 15):
        c.shadow(x, 15, inner=(3 <= x <= 13))
    c.shadow(14, 14, inner=True)
    c.shadow(15, 14, inner=False)

    # --- Back/Left Taller Canvas Mail Sack (x=1..8, y=1..14) ---
    # Flared ruffled neck ears above tie (x=3..7, y=1..3)
    c.set(3, 1, bag[0]); c.set(4, 1, bag[5]); c.set(5, 1, bag[1]); c.set(6, 1, bag[4]); c.set(7, 1, bag[0])
    c.set(2, 2, bag[0]); c.set(3, 2, bag[6]); c.set(4, 2, bag[5]); c.set(5, 2, bag[2]); c.set(6, 2, bag[5]); c.set(7, 2, bag[0])
    c.set(3, 3, bag[0]); c.set(4, 3, bag[5]); c.set(5, 3, bag[2]); c.set(6, 3, bag[4]); c.set(7, 3, bag[0])

    # Cinched Red Postal Cord on Left Sack (x=3..7, y=4)
    c.set(3, 4, maple[1])
    c.set(4, 4, red[5])
    c.set(5, 4, red[4])
    c.set(6, 4, red[3])
    c.set(7, 4, maple[1])

    # Plump Sculpted Left Sack Body (x=1..8, y=5..14)
    left_rows = {
        5:  (2, 8),
        6:  (1, 8),
        7:  (1, 8),
        8:  (1, 8),
        9:  (1, 8),
        10: (1, 8),
        11: (1, 8),
        12: (1, 8),
        13: (1, 7),
        14: (2, 7),
    }
    for y, (x0, x1) in left_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 14:
                c.set(x, y, bag[0] if (x == x1 or y >= 13) else bag[1])
            elif y <= 7 and x <= 4:
                c.set(x, y, bag[6])
            elif x <= 3 and y <= 11:
                c.set(x, y, bag[5])
            elif y >= 12:
                c.set(x, y, bag[2] if x >= 4 else bag[3])
            else:
                c.set(x, y, bag[4] if x <= 5 else bag[2])

    # Radial neck-cinch fabric folds + hanging red cord knot on left sack
    c.set(5, 5, red[4])       # red knot loop hanging from tie
    c.set(6, 5, red[2])       # red cord tail
    c.set(4, 6, bag[3]); c.set(4, 7, bag[3])   # clean vertical cinch pleat
    c.set(2, 12, bag[4])      # plump lower-left belly volume
    c.set(3, 11, bag[3])      # subtle horizontal sag crease

    # --- Front/Right Leaning Plump Mail Sack (x=6..14, y=3..14) ---
    # Tilted ruffled neck top (x=8..13, y=3..5)
    c.set(9, 3, bag[0]); c.set(10, 3, bag[5]); c.set(11, 3, bag[1]); c.set(12, 3, bag[4]); c.set(13, 3, bag[0])
    c.set(8, 4, bag[0]); c.set(9, 4, bag[6]); c.set(10, 4, bag[4]); c.set(11, 4, bag[2]); c.set(12, 4, bag[4]); c.set(13, 4, bag[0])
    c.set(8, 5, bag[0]); c.set(9, 5, bag[5]); c.set(10, 5, bag[2]); c.set(11, 5, bag[4]); c.set(12, 5, bag[0])

    # Cinched Red Postal Cord on Right Sack (x=8..12, y=6)
    c.set(8, 6, maple[1])
    c.set(9, 6, red[5])
    c.set(10, 6, red[4])
    c.set(11, 6, red[3])
    c.set(12, 6, maple[0])

    # Plump Right Sack Body Overlapping in Front (x=6..14, y=7..14)
    right_rows = {
        7:  (7, 13),
        8:  (6, 14),
        9:  (6, 14),
        10: (6, 14),
        11: (6, 14),
        12: (6, 14),
        13: (6, 14),
        14: (7, 13),
    }
    for y, (x0, x1) in right_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                # Crisp dark separation seam where right sack leans against left sack
                c.set(x, y, bag[0] if y >= 9 else bag[1])
            elif x == x1 or y == 14:
                c.set(x, y, bag[0])
            elif y <= 9 and x <= 9:
                c.set(x, y, bag[6])
            elif x <= 10 and y <= 11:
                c.set(x, y, bag[5])
            elif x >= 12 or y == 13:
                c.set(x, y, bag[2] if (y < 13 and x == 12) else bag[1])
            else:
                c.set(x, y, bag[4] if x <= 10 else bag[3])

    # Radial cinch crease + hanging red cord tail on right sack
    c.set(10, 7, red[4]); c.set(11, 7, red[2])
    c.set(9, 8, bag[3]); c.set(9, 9, bag[4])   # cinch pleat
    c.set(8, 12, bag[3]); c.set(9, 12, bag[3]) # plump lower belly fold
    c.set(13, 13, bag[2]); c.set(14, 13, bag[0])

    return c.save("jp-ogv2-in-po-mail-bag.png")


# =============================================================================
# 4. jp-ogv2-in-po-counter.png (16x32, 1x2) - Post Counter w/ Acrylic Divider
# =============================================================================
def gen_po_counter() -> Path:
    c = Canvas(16, 32)
    white, cw, steel, glass = R["white"], R["coolwhite"], R["steel"], R["glass"]
    wood, cedar, kuro = R["wood"], R["cedar"], R["kuro"]
    red, maple, teal = R["red"], R["maple"], R["teal"]

    # Horizontally tileable (x=0..15) modular Japanese post office counter unit!
    # Customer stands on south side; clerk stands on north side behind the clear acrylic screen.

    # --- 1) Ground Contact Shadow at Front Base (y=31, x=0..15) ---
    for x in range(16):
        c.shadow(x, 31, inner=True)

    # --- 2) Upper See-Through Acrylic Partition Rising Above Countertop (y=6..13) ---
    # Keep interior x=3..12, y=8..13 CLEAR (alpha=0) with specular glints so floor/clerk shows through!
    # Top brushed-aluminum & polished acrylic cap bar (x=1..14, y=6..7)
    c.hline(2, 13, 6, steel[2])
    c.set(1, 6, steel[3]); c.set(14, 6, steel[1])
    c.hline(1, 14, 7, cw[5])
    c.set(1, 7, steel[3]); c.set(2, 7, white[6]); c.set(13, 7, glass[5]); c.set(14, 7, steel[2])
    # 1px icy-cyan inner top acrylic bevel at y=8
    c.hline(3, 12, 8, glass[6])
    c.set(11, 8, glass[5]); c.set(12, 8, glass[5])

    # Vertical stainless stanchions + polished cyan acrylic side edges (x=1..2 and x=13..14, y=8..13)
    for y in range(8, 14):
        c.set(1, y, steel[3] if y < 11 else steel[2])
        c.set(2, y, glass[6] if y < 12 else glass[5])
        c.set(13, y, glass[5] if y < 11 else glass[4])
        c.set(14, y, steel[1])

    # Crisp diagonal specular reflection streaks on the clear see-through acrylic pane
    for gx, gy, gcol in [
        (4, 12, white[6]), (5, 11, white[6]), (6, 10, glass[6]), (7, 9, glass[6]),
        (8, 13, glass[5]), (9, 12, glass[6]), (10, 11, glass[5]),
    ]:
        c.set(gx, gy, gcol)

    # --- 3) 3/4 White Laminate Countertop (y=14..21, x=0..15) + Mid-Deck Acrylic Screen ---
    # Back edge of white countertop at y=14 (seen behind & through the acrylic screen)
    c.set(0, 14, cw[2]); c.set(15, 14, cw[1])
    c.hline(3, 12, 14, glass[4])

    # Clerk-side back half of countertop (y=15..16) + Stanchions anchored at y=17
    for y in range(15, 17):
        for x in range(16):
            if x in (0, 15):
                c.set(x, y, white[5] if x == 0 else cw[3])
            else:
                c.set(x, y, cw[5] if x < 10 else cw[4])

    for y in range(14, 17):
        c.set(1, y, steel[3]); c.set(2, y, glass[5])
        c.set(13, y, glass[4]); c.set(14, y, steel[1])
    # Metal clamp foot pads bolted at mid-countertop y=17
    c.set(1, 17, steel[4]); c.set(2, 17, steel[5]); c.set(3, 17, glass[4])
    c.set(12, 17, glass[4]); c.set(13, 17, steel[3]); c.set(14, 17, steel[1])

    # Arched Document Pass-Through Slot (아래 서류 구멍, x=4..11, y=15..17)
    c.set(3, 16, glass[5]); c.set(4, 16, glass[6])
    c.set(11, 16, glass[5]); c.set(12, 16, glass[4])
    c.hline(5, 10, 15, glass[6])  # polished top arch of document slot opening!
    c.hline(5, 10, 16, white[6])  # bright un-occluded white countertop inside slot!

    # Customer-side front half of white countertop (y=17..20, x=0..15)
    for y in range(17, 21):
        for x in range(16):
            if (x in (1, 2, 3, 12, 13, 14)) and y == 17:
                continue
            if x == 15:
                c.set(x, y, cw[3] if y < 20 else cw[4])
            elif y == 20:
                c.set(x, y, white[6] if x < 12 else white[5])
            else:
                c.set(x, y, white[6] if (x + y) < 28 else cw[5])

    # Crisp White Envelope & Postage Stamps on Countertop (상판에 봉투·우표를 놓는다)
    c.rect(3, 17, 8, 18, white[6])
    c.hline(3, 8, 19, cw[2])
    c.set(8, 18, cw[3])
    c.set(7, 17, red[4])          # red stamp on envelope corner
    c.set(4, 18, cw[3]); c.set(5, 18, cw[3])

    # Perforated pair of commemorative postage stamps beside envelope (x=10..12, y=18..19)
    c.rect(10, 18, 12, 19, white[6])
    c.set(10, 18, red[4])
    c.set(11, 18, teal[3])
    c.set(12, 19, cw[2])

    # Countertop Front Thickness Lip (y=21) & Under-Overhang Shadow (y=22)
    for x in range(16):
        c.set(x, 21, cw[2] if x < 14 else cw[1])
        c.set(x, 22, wood[1])

    # --- 4) Warm Keyaki Wood Front Panel with Japan Post Red Stripe (y=23..30, x=0..15) ---
    for y in range(23, 29):
        for x in range(16):
            if y == 25:
                c.set(x, y, red[4] if x < 12 else red[3])
            elif y == 26:
                c.set(x, y, red[3] if x < 6 else (red[2] if x < 14 else maple[2]))
            elif y == 27:
                c.set(x, y, wood[2] if x < 14 else wood[1])
            else:
                if x == 0:
                    col = cedar[6] if y == 23 else cedar[5]
                elif x == 15:
                    col = wood[3] if y == 23 else wood[2]
                elif y == 23:
                    col = cedar[5] if (x % 5 != 0) else cedar[6]
                elif y == 24:
                    col = cedar[4] if (x % 4 != 2) else wood[4]
                else:
                    col = cedar[4] if x < 10 else wood[4]
                c.set(x, y, col)

    # Recessed Dark Plinth Toe-Kick (y=29..30, x=0..15, zero #000000!)
    for x in range(16):
        c.set(x, 29, kuro[2] if x < 12 else kuro[1])
        c.set(x, 30, kuro[0])

    return c.save("jp-ogv2-in-po-counter.png")


# =============================================================================
# 5. jp-ogv2-in-po-mail-cart.png (16x32, 1x2) - Red-Frame Wire-Mesh Mail Cart
# =============================================================================
def gen_po_mail_cart() -> Path:
    c = Canvas(16, 32)
    red, maple = R["red"], R["maple"]
    steel, kuro = R["steel"], R["kuro"]
    white, cw, blue = R["white"], R["coolwhite"], R["blue"]

    # --- 1) Ground Contact Shadow Under Chassis & 4 Wheels (y=29..31) ---
    for x in range(2, 15):
        c.shadow(x, 30, inner=(3 <= x <= 13))
    for x in range(3, 14):
        if 4 <= x <= 12:
            c.shadow(x, 31, inner=False)
    c.shadow(14, 29, inner=False)

    # --- 2) Four Clearly Readable Swivel Caster Wheels (아래 바퀴 넷, y=26..30) ---
    # Two recessed rear wheels at x=5..6 and x=9..10 (y=26..28) with crisp metallic forks
    for wx in (5, 9):
        c.set(wx, 26, steel[4]); c.set(wx + 1, 26, steel[2])       # rear caster swivel fork
        c.set(wx, 27, kuro[3]);  c.set(wx + 1, 27, kuro[1])        # rear rubber wheel highlight & body
        c.set(wx, 28, kuro[1]);  c.set(wx + 1, 28, kuro[0])
    # Two foreground front swivel casters at x=2..3 and x=12..13 (y=26..30)
    for wx in (2, 12):
        c.set(wx, 26, steel[6]); c.set(wx + 1, 26, steel[4])       # bright steel swivel fork
        c.set(wx, 27, steel[4]); c.set(wx + 1, 27, kuro[2])
        c.set(wx, 28, kuro[3]);  c.set(wx + 1, 28, kuro[1])        # round dark rubber wheel
        c.set(wx, 29, kuro[2]);  c.set(wx + 1, 29, kuro[0])
        c.set(wx, 30, kuro[0]);  c.set(wx + 1, 30, kuro[0])

    # --- 3) Raised Back Red Tubular Push-Handle (y=5..8, x=2..13) ---
    c.hline(3, 12, 5, maple[1])
    c.hline(3, 12, 6, red[5])        # sunlit red tubular steel pushbar
    c.set(3, 6, red[4]); c.set(12, 6, red[3])
    c.hline(3, 12, 7, red[2])
    for y in range(6, 10):
        c.set(2, y, red[4] if y < 8 else red[3])
        c.set(13, y, red[3] if y < 8 else red[2])
        if y >= 7:
            c.set(14, y, maple[0])

    # --- 4) 3/4 Open Top Mouth of Grey Wire-Mesh Basket & Mail Bundles (y=9..15) ---
    # Distinct 3/4 back & side galvanized steel basket rim (y=9, x=2..13)
    c.hline(2, 13, 9, steel[5])
    c.set(2, 9, steel[6]); c.set(12, 9, steel[4]); c.set(13, 9, steel[3])

    # Recessed shaded wire-mesh cavity inside the open basket mouth (x=2..13, y=10..14)
    for y in range(10, 15):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, steel[5] if y < 13 else steel[4])
            elif x == 13:
                c.set(x, y, steel[3] if y < 13 else steel[2])
            elif y == 10:
                c.set(x, y, steel[2] if x % 2 == 0 else kuro[2])
            else:
                c.set(x, y, kuro[2] if (x + y) % 2 == 0 else kuro[1])

    # Plump Tied White Letter Bundles Nestled Inside Basket Cavity (y=11..14)
    # Bundle 1 (left angled letter stack, x=3..7, y=11..14) tied with a crisp RED band
    c.rect(3, 11, 7, 13, white[6])
    c.hline(3, 7, 14, cw[3])
    c.vline(7, 11, 14, cw[4])
    c.vline(5, 11, 14, red[4])
    c.set(5, 11, red[5])

    # Bundle 2 (right slightly taller letter stack, x=8..12, y=10..14) tied with BLUE/RED band
    c.rect(8, 11, 12, 13, white[6])
    c.hline(9, 12, 10, white[5])
    c.hline(8, 12, 14, cw[3])
    c.set(12, 12, cw[4]); c.set(12, 13, cw[3])
    c.vline(10, 10, 14, blue[4])
    c.set(10, 11, blue[5])

    # --- 5) Front Galvanized Wire-Mesh Basket Face (y=15..23, x=2..13) ---
    # Crisp bright 3/4 front rim bar of the grey wire basket at y=15!
    c.hline(2, 13, 15, steel[6])
    c.set(2, 15, steel[5]); c.set(12, 15, steel[5]); c.set(13, 15, steel[4])

    # Grid wire-mesh front face (y=16..23, x=2..13) with white mail stacks peeking through!
    for y in range(16, 24):
        for x in range(2, 14):
            is_wire = ((x % 2 == 0) or (y in (17, 19, 21)))
            has_mail_behind = (3 <= x <= 11 and 16 <= y <= 21 and not (x in (3, 11) and y == 21))
            if x == 2:
                c.set(x, y, steel[4])
            elif x == 13:
                c.set(x, y, steel[2])
            elif y == 23:
                c.set(x, y, steel[3] if x < 10 else steel[2])
            elif is_wire:
                c.set(x, y, steel[5] if (x < 8 and y < 19) else (steel[4] if x < 11 else steel[3]))
            elif has_mail_behind:
                if x == 5 and y in (16, 18):
                    c.set(x, y, red[3])
                else:
                    c.set(x, y, white[5] if (x + y) < 26 else cw[3])
            else:
                c.set(x, y, kuro[1])

    # --- 6) Red Painted Tubular Steel Outer Frame & Lower Bumper Rail (빨강 철 틀) ---
    c.set(1, 10, maple[1]); c.set(1, 11, red[4])
    c.set(14, 10, maple[0]); c.set(14, 11, red[2])
    for y in range(12, 25):
        c.set(1, y, red[5] if y < 17 else (red[4] if y < 22 else red[3]))
        c.set(14, y, red[2] if y < 19 else maple[1])
        if 14 <= y <= 25:
            c.set(15, y, maple[0])
    c.vline(0, 14, 24, maple[0])

    # Sturdy Red Tubular Lower Chassis Rail (y=24..25, x=1..14)
    for x in range(1, 15):
        c.set(x, 24, red[5] if x < 7 else (red[4] if x < 12 else red[3]))
        c.set(x, 25, red[2] if x < 10 else maple[1])
    c.set(0, 25, maple[0]); c.set(15, 25, maple[0])

    return c.save("jp-ogv2-in-po-mail-cart.png")


# =============================================================================
# 6. jp-ogv2-in-po-poster.png (16x32, 1x2) - Pin-Mounted Wall Notice Poster
# =============================================================================
def gen_po_poster() -> Path:
    c = Canvas(16, 32)
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]
    red, maple, glass, blue = R["red"], R["maple"], R["glass"], R["blue"]

    # Positioned on the upper wall row (x=2..13, y=2..20) matching legacy y=3..20
    # so wall baseboards, monitors, and lobby plants below y=21 are never occluded!
    # Strictly ONLY: white paper, red & sky-blue color blocks, grey lines (NO text/logos), 4 corner pins.

    # --- 1) Subtle Wall Cast Shadow + Slightly Lifted Bottom-Right Corner Shadow ---
    for x in range(3, 15):
        c.shadow(x, 21, inner=(x >= 10))
    for y in range(3, 21):
        c.shadow(14, y, inner=(y >= 17))

    # --- 2) Crisp White Poster Sheet (x=2..13, y=2..20) with Tactile Paper Curl ---
    for y in range(2, 21):
        for x in range(2, 14):
            # Outer material-tinted paper border (cool slate-grey, zero #000000)
            if y == 2 or x == 2:
                c.set(x, y, cw[2] if (x + y) < 16 else cw[1])
            elif y == 20 or x == 13:
                c.set(x, y, cw[1] if (x + y) < 28 else cw[0])
            else:
                # Subtle top-left lit paper sheen across the sheet
                if (x + y) < 16:
                    c.set(x, y, white[6])
                elif (x + y) < 26:
                    c.set(x, y, white[5] if (x + y) % 4 != 0 else white[6])
                else:
                    c.set(x, y, cw[5])

    # Crisp sunlit inner top & left paper edge highlight
    c.hline(3, 12, 3, white[6])
    c.vline(3, 3, 19, white[6])

    # Subtle bottom-right lifted paper corner curl (x=11..13, y=18..20)
    c.set(12, 19, white[6])
    c.set(11, 19, cw[4])
    c.set(13, 20, R["ink"][0])  # curled corner reveals deeper shadow underneath!
    c.set(12, 20, cw[1])
    c.set(13, 19, cw[1])

    # --- 3) Graphic Color Blocks & Grey Lines (ZERO letters, ZERO logos!) ---
    # A) Bold Red Header Color Block (빨강 색 덩이, x=4..11, y=5..8)
    for y in range(5, 9):
        for x in range(4, 12):
            if y == 5 and x < 10:
                c.set(x, y, red[4])
            elif y == 8 or x == 11:
                c.set(x, y, red[2])
            else:
                c.set(x, y, red[3] if (x + y) >= 12 else red[4])

    # B) Sky-Blue Graphic Color Block (하늘 색 덩이, x=4..8, y=10..13) + Small Red Accent Block (x=10..11, y=10..13)
    for y in range(10, 14):
        for x in range(4, 9):
            if y == 10 and x < 8:
                c.set(x, y, glass[6])
            elif y == 13 or x == 8:
                c.set(x, y, blue[4])
            else:
                c.set(x, y, glass[5] if x < 7 else blue[5])

    # Companion warm red accent swatch beside the sky-blue block (pure solid color block, no icon)
    for y in range(10, 14):
        for x in range(10, 12):
            c.set(x, y, red[4] if (x == 10 and y < 12) else red[3])

    # C) Smooth Horizontal Grey Rule Lines (회색 줄, y=15, y=17, y=18 - continuous bars, not text!)
    c.hline(4, 11, 15, steel[4])
    c.set(11, 15, cw[3])
    c.hline(4, 10, 17, cw[2])
    c.hline(4, 8, 18, cw[3])

    # --- 4) Four Corner Pushpins (네 귀 핀) ---
    # Glossy crimson pushpins at all 4 corners with tiny 1px pin shadow on paper
    corner_pins = [
        (3, 3),
        (12, 3),
        (3, 19),
        (12, 18),  # sits just above the lifted bottom-right paper curl!
    ]
    for px, py in corner_pins:
        c.set(px, py, red[4] if px == 3 and py == 3 else red[3])
        if px + 1 <= 12 and py + 1 <= 19:
            # Subtle pin cast shadow onto white paper where clear of red blocks
            if c.get(px + 1, py + 1) in (white[6], white[5], cw[5], cw[4]):
                c.set(px + 1, py + 1, cw[2])
    # Tiny bright specular dot on top-left pin
    c.set(3, 3, red[5])
    c.set(12, 3, red[4])

    return c.save("jp-ogv2-in-po-poster.png")


def main() -> None:
    funcs = [
        gen_pb_map_board,
        gen_pb_mural,
        gen_po_mail_bag,
        gen_po_counter,
        gen_po_mail_cart,
        gen_po_poster,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
