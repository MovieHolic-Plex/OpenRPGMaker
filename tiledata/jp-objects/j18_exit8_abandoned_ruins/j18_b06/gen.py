#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b06
(폐허 공업지대·폐공장·녹슨 설비 10종:
 1. jp-j18-ruin-rust-drum  (3x2 = 48x32, B) - Cluster of dented rusted red-and-blue 200L oil drums leaking dark grime
 2. jp-j18-ruin-control-pn (4x3 = 64x48, A) - Weathered Showa factory steel control console with broken analog dials
 3. jp-j18-ruin-boiler-tnk (4x3 = 64x48, A) - Corroded riveted iron boiler tank with peeling insulated pipes & handwheel
 4. jp-j18-ruin-conveyor-b (4x2 = 64x32, B) - Broken rusted roller conveyor belt with crushed wooden crates & weeds
 5. jp-j18-ruin-forklift-a (4x2 = 64x32, B) - Rusted abandoned yellow factory forklift with flat tires & mossy hood (NO people)
 6. jp-j18-ruin-chain-fnc  (4x3 = 64x48, A) - Bent rusted chain-link security fence with barbed wire & crawl-through gap
 7. jp-j18-ruin-elec-box   (2x3 = 32x48, A) - Rusted open wall electrical breaker box with frayed copper wires & bolt emblem
 8. jp-j18-ruin-steel-beam (4x2 = 64x32, B) - Collapsed weathered red-oxide I-beam steel girders across concrete rubble
 9. jp-j18-ruin-crane-hook (2x3 = 32x48, A) - Heavy rusted yellow-and-black striped overhead crane hook on thick steel chain
10. jp-j18-ruin-rubble-dc  (4x2 = 64x32, C) - Walkable ground decal of broken concrete chunks, rusted rebar & weeds)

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

    def ellipse_fill(self, cx: int, cy: int, rx: int, ry: int, c: RGBA) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                nx = (x - cx) / max(0.5, rx + 0.35)
                ny = (y - cy) / max(0.5, ry + 0.35)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j18-ruin-rust-drum (3x2 = 48x32, Class B)
# Cluster of dented rusted red-and-blue 200L abandoned factory oil drums
# leaking dark grime.
# ---------------------------------------------------------------------------
def gen_ruin_rust_drum() -> None:
    c = PixelCanvas(48, 32)
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    ak = P["aka"]
    ch = P["cha"]
    br = P["brick"]
    st = P["steel"]
    kr = P["kuro"]
    ap = P["asphalt"]
    cr = P["cream"]
    yl = P["yellow"]
    gl = P["glass"]
    ms = P["moss"]
    fl = P["foliage"]

    # Ground contact shadow & spreading dark oil/grime spill pool (right & front)
    c.ellipse_fill(12, 26, 8, 2, ap[0])
    c.ellipse_fill(23, 28, 9, 2, ap[0])
    c.ellipse_fill(35, 27, 10, 3, kr[0])
    # Viscous dark oil grime puddle oozing toward lower-right (x=24..46, y=25..30)
    c.ellipse_fill(38, 28, 7, 2, kr[0])
    c.rect(25, 28, 43, 30, kr[0])
    c.hline(29, 45, 29, ink := P["ink"][0])
    c.hline(22, 39, 30, kr[0])
    # Subtle oily sheen highlights in dark grime
    c.hline(34, 38, 28, ap[2])
    c.px(36, 28, gl[2])
    c.px(41, 29, ap[1])
    c.px(27, 29, ap[2])

    # Helper for standing 200L drum with true 3/4 elliptical cap (>=5px tall) & dent
    def draw_standing_drum(
        x0: int, y0: int, w: int, h: int,
        ramp: list[RGBA], dark_out: RGBA, stripe_c: RGBA | None, dent_side: int
    ) -> None:
        # w=14, h=23 -> top ellipse occupies y0..y0+5 (6px deep 3/4 elliptical lid!)
        cx = x0 + w // 2
        y_bot = y0 + h - 1
        # Cylindrical vertical body
        for y in range(y0 + 3, y_bot):
            # Dented inward profile near middle
            dent_l = 1 if (dent_side < 0 and y0 + 9 <= y <= y0 + 14) else 0
            dent_r = 1 if (dent_side > 0 and y0 + 10 <= y <= y0 + 15) else 0
            lx = x0 + dent_l
            rx = x0 + w - 1 - dent_r
            c.px(lx, y, dark_out)
            c.px(rx, y, dark_out)
            for x in range(lx + 1, rx):
                rel = (x - x0) / max(1, w - 1)
                if rel < 0.22:
                    col = ramp[3]
                elif rel < 0.45:
                    col = ramp[4]
                elif rel < 0.72:
                    col = ramp[2]
                else:
                    col = ramp[1]
                # Center band stripe if present
                if stripe_c is not None and (y0 + 10 <= y <= y0 + 13):
                    col = stripe_c if rel < 0.65 else cr[2]
                c.px(x, y, col)

        # Curved bottom rim
        c.hline(x0 + 2, x0 + w - 3, y_bot, dark_out)
        c.hline(x0 + 1, x0 + w - 2, y_bot - 1, dark_out)
        c.hline(x0 + 3, x0 + w - 4, y_bot - 1, ramp[1])

        # Two rolled horizontal reinforcing ribs (curved 1px drop in center for 3/4 cylinder!)
        for ry in (y0 + 8, y0 + 15):
            c.hline(x0 + 1, x0 + 2, ry, ramp[4])
            c.hline(x0 + 3, x0 + w - 4, ry + 1, ramp[4])
            c.hline(x0 + w - 3, x0 + w - 2, ry, ramp[2])
            c.hline(x0 + 3, x0 + w - 4, ry + 2, dark_out)

        # 6px deep 3/4 Elliptical Top Cap (y0..y0+5)
        c.hline(x0 + 3, x0 + w - 4, y0, dark_out)
        c.hline(x0 + 1, x0 + w - 2, y0 + 1, dark_out)
        c.hline(x0, x0 + w - 1, y0 + 2, dark_out)
        c.hline(x0, x0 + w - 1, y0 + 3, dark_out)
        c.hline(x0 + 1, x0 + w - 2, y0 + 4, dark_out)
        c.hline(x0 + 3, x0 + w - 4, y0 + 5, dark_out)

        # Raised outer lip & sunken drum lid interior
        c.hline(x0 + 3, x0 + w - 4, y0 + 1, st[4])
        c.rect(x0 + 2, y0 + 2, x0 + w - 3, y0 + 3, ramp[3])
        c.hline(x0 + 3, x0 + w - 4, y0 + 4, ramp[4])  # front rim highlight!
        # Recessed lid well + bung plugs
        c.rect(x0 + 3, y0 + 2, x0 + w - 4, y0 + 3, ramp[2])
        c.px(x0 + 4, y0 + 2, kr[0])   # open/dark bung hole
        c.px(x0 + w - 5, y0 + 3, st[5])  # small breather plug

    # Drum 1: Back-left dented Blue 200L drum (x=3..16, y=2..25)
    draw_standing_drum(3, 2, 14, 24, bl, nv[0], stripe_c=None, dent_side=-1)
    # Rust patches & dent crease shadow on Blue drum
    c.rect(5, 4, 8, 5, ch[3])
    c.rect(11, 8, 14, 11, ch[3])
    c.px(12, 9, br[3])
    c.vline(5, 11, 16, nv[1])  # dent shadow
    c.rect(6, 18, 10, 22, ch[2])
    c.px(8, 20, ch[4])

    # Drum 2: Lying/tipped rusted industrial steel-yellow drum on right (x=27..44, y=13..27)
    # Drawn before center-front red drum so red drum cleanly overlaps its rear!
    c.box(27, 14, 41, 26, ch[0])
    # Top highlight -> cylindrical shading down barrel side
    c.hline(28, 40, 14, st[0])
    c.hline(28, 40, 15, st[4])
    c.hline(28, 40, 16, yl[3])
    c.hline(28, 40, 17, yl[4])
    c.rect(28, 18, 40, 20, ch[4])
    c.rect(28, 21, 40, 23, st[2])
    c.rect(28, 24, 40, 25, ch[1])
    # Vertical rolled ribs on horizontal drum
    for rx in (31, 36):
        c.vline(rx, 15, 25, st[4])
        c.vline(rx + 1, 15, 25, ch[1])
    # Elliptical 3/4 open mouth end facing right-front (x=39..44, y=15..26)
    c.ellipse_fill(41, 20, 3, 5, st[0])
    c.ellipse_fill(41, 20, 2, 4, st[3])
    c.rect(40, 18, 42, 23, kr[0])  # dark hollow drum opening
    # Thick black grime pouring out of the tipped drum mouth onto floor!
    c.rect(40, 22, 43, 28, kr[0])
    c.px(42, 24, ap[2])
    c.px(41, 26, ink)

    # Drum 3: Front-center dented Red-Oxide 200L drum (x=13..27, y=5..28)
    draw_standing_drum(13, 5, 15, 24, rd, rd[0], stripe_c=cr[4], dent_side=1)
    # Heavy rust corrosion, peeled white band & leaking black grime streak down front!
    c.rect(17, 7, 22, 8, ch[3])
    c.px(18, 7, kr[0])  # open bung
    # Dark oil overflow streak dripping from top rim down front of red drum
    c.vline(19, 9, 24, kr[0])
    c.vline(20, 10, 19, ap[1])
    c.rect(22, 16, 25, 21, ch[3])
    c.rect(15, 21, 18, 25, ch[2])
    c.px(23, 18, ch[4])
    c.px(16, 23, br[2])

    # Small tuft of factory weeds/moss growing by the left-front drum base
    for mx, my, mc in [
        (5, 25, ms[2]), (6, 24, fl[3]), (7, 25, ms[3]), (8, 26, fl[2]),
        (11, 26, ms[2]), (12, 25, ms[4]),
    ]:
        c.px(mx, my, mc)

    c.save("jp-j18-ruin-rust-drum")


# ---------------------------------------------------------------------------
# 2. jp-j18-ruin-control-pn (4x3 = 64x48, Class A)
# Weathered Showa abandoned factory steel control console with broken analog
# dials, cracked glass gauges and dangling wires.
# ---------------------------------------------------------------------------
def gen_ruin_control_pn() -> None:
    c = PixelCanvas(64, 48)
    md = P["midori"]
    st = P["steel"]
    cw = P["coolwhite"]
    cr = P["cream"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    ap = P["asphalt"]
    gl = P["glass"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    bl = P["blue"]
    ms = P["moss"]

    # Ground contact shadow
    c.rect(4, 44, 60, 46, ap[0])
    c.hline(6, 59, 47, ap[0])

    # Main Showa-era seafoam-steel console housing (x=4..59, y=4..44)
    # 1. Upper Instrument Cabinet 3/4 Top Plane (7px deep: y=4..10)
    c.box(4, 4, 59, 25, md[0])
    c.rect(5, 5, 58, 10, md[3])
    c.hline(5, 58, 5, md[4])
    c.hline(6, 48, 6, md[4])
    # Rust corrosion & dust patches on top surface
    c.rect(18, 6, 25, 9, st[3])
    c.rect(35, 6, 42, 9, ch[3])
    c.px(37, 7, ch[4])
    c.px(39, 8, br[3])
    c.rect(51, 7, 57, 10, ch[2])

    # Dead rusted red rotary beacon lamp mounted on top-left (x=9..14, y=1..6)
    c.box(9, 5, 14, 7, st[0])
    c.hline(10, 13, 6, st[4])
    c.box(10, 1, 13, 5, rd[0])
    c.rect(11, 2, 12, 4, rd[2])
    c.px(11, 2, rd[4])  # dim cracked red lens

    # Rusted conduit junction box & broken pipe stub on top-right (x=45..54, y=1..7)
    c.vline(48, 0, 3, st[2])
    c.vline(49, 0, 3, ch[3])
    c.box(45, 3, 53, 7, st[0])
    c.rect(46, 4, 52, 5, st[4])
    c.hline(46, 52, 6, ch[3])

    # Crisp 1px front bevel edge (y=11) + 1px dark eave shadow (y=12)
    c.hline(5, 58, 11, md[5])
    c.hline(36, 44, 11, ch[5])
    c.hline(5, 58, 12, kr[0])

    # 2. Vertical Instrument Panel Face (y=13..24)
    c.rect(5, 13, 58, 24, md[2])
    c.vline(5, 13, 24, md[3])
    c.vline(22, 13, 24, md[1])
    c.vline(42, 13, 24, md[1])

    # Left Bay: Two round analog dial gauges (x=7..13 & x=15..21, y=14..20)
    # Dial 1: yellowed analog dial with bent red needle
    c.box(7, 14, 13, 20, kr[0])
    c.rect(8, 15, 12, 19, cr[5])
    c.px(8, 15, cr[3])
    c.line(10, 18, 11, 16, rd[3])  # red needle
    c.px(10, 18, kr[1])
    # Dial 2: SMASHED dark glass gauge!
    c.box(15, 14, 21, 20, kr[0])
    c.rect(16, 15, 20, 19, kr[1])
    c.px(16, 15, cw[4])  # jagged glass shard corner
    c.px(17, 15, gl[5])
    c.px(20, 19, gl[4])
    c.px(18, 17, rd[2])  # broken needle stub
    # Nameplates under dials
    c.hline(8, 12, 22, st[4])
    c.hline(16, 20, 22, ch[3])

    # Center Bay: Cracked CRT / Strip-Chart Recorder Window (x=25..39, y=14..22)
    c.box(24, 14, 40, 22, st[0])
    c.rect(25, 15, 39, 21, gl[0])
    # Diagonal glass crack across screen
    c.line(26, 15, 32, 20, gl[5])
    c.line(32, 18, 37, 16, cw[4])
    c.px(27, 16, gl[3])
    c.px(35, 20, gl[2])
    # Torn yellowed chart paper tongue hanging out of lower slot (x=29..34, y=21..25)
    c.rect(29, 21, 34, 24, cr[5])
    c.px(30, 25, cr[4])
    c.px(31, 25, cr[5])
    c.hline(30, 33, 22, rd[3])  # faded red graph trace

    # Right Bay: Pilot lamp matrix + popped-out socket with dangling wires (x=44..56, y=14..23)
    for lx, lc in [(45, rd[2]), (48, yl[2]), (51, gl[2]), (54, kr[1])]:
        c.rect(lx, 14, lx + 1, 15, lc)
    # Missing square meter hole (x=45..51, y=17..22) spilling colored wires!
    c.rect(45, 17, 51, 22, kr[0])
    c.box(53, 17, 56, 22, st[1])
    c.rect(54, 18, 55, 21, cr[4])
    # Dangling wires from upper hole onto control deck
    c.line(47, 20, 45, 26, rd[3])
    c.line(49, 20, 50, 27, yl[4])
    c.line(48, 21, 52, 25, bl[4])

    # 3. Protruding 3/4 Sloped Operator Switch Desk (7px deep: x=3..60, y=25..31)
    c.box(3, 25, 60, 33, md[0])
    c.rect(4, 26, 59, 31, st[3])
    c.hline(4, 59, 26, st[4])
    # Rust patches on operator desk
    c.rect(37, 27, 43, 30, ch[3])
    c.px(39, 28, ch[4])
    # Big Red Emergency-Stop Mushroom Button on left (x=7..10, y=27..29)
    c.rect(7, 28, 10, 30, yl[4])
    c.rect(8, 27, 9, 28, rd[3])
    c.px(8, 27, rd[4])
    # Rotary selector switches & toggle levers across control deck
    for kx in (14, 19, 25, 31):
        c.rect(kx, 28, kx + 2, 29, kr[1])
        c.px(kx + 1, 27, cw[4])
    # Push-button bank on right
    for bx, bc in [(46, rd[3]), (49, md[5]), (52, yl[4]), (55, kr[2])]:
        c.rect(bx, 28, bx + 1, 29, bc)

    # Crisp 1px front desk lip (y=32) + 1px under-lip shadow (y=33)
    c.hline(4, 59, 32, md[5])
    c.hline(36, 44, 32, ch[4])
    c.hline(4, 59, 33, kr[0])

    # 4. Lower Cabinet Base Front (x=4..59, y=34..44)
    c.box(4, 34, 59, 44, md[0])
    c.rect(5, 34, 58, 43, md[2])

    # Left closed louver door (x=6..21, y=35..42)
    c.box(6, 35, 21, 42, md[1])
    for ly in (37, 39, 41):
        c.hline(8, 19, ly, kr[0])
    c.rect(6, 40, 10, 43, ch[2])
    c.px(8, 42, ms[2])

    # Center access panel POPPED OPEN exposing dark wiring bay & floor-dangling cables (x=24..40, y=35..43)
    c.rect(24, 35, 39, 43, kr[0])
    # Copper terminal busbar & tangled wires spilling onto floor
    c.hline(26, 35, 37, og[3])
    c.line(27, 37, 25, 44, rd[3])
    c.line(30, 37, 31, 45, yl[4])
    c.line(33, 37, 36, 44, bl[3])
    c.line(35, 38, 34, 45, og[4])
    # Detached leaning steel access cover resting slanted at x=36..43, y=36..44
    c.box(36, 36, 43, 44, st[0])
    c.rect(37, 37, 42, 43, md[3])
    c.px(38, 38, ch[3])
    c.px(41, 42, ch[4])

    # Right closed door with yellow high-voltage triangle sticker & heavy rust base (x=45..57, y=35..42)
    c.box(45, 35, 57, 42, md[1])
    # Yellow warning emblem
    c.hline(50, 52, 39, yl[4])
    c.hline(50, 52, 38, yl[4])
    c.px(51, 37, yl[5])
    c.px(51, 38, kr[0])
    # Rust & moss along bottom right base
    c.rect(48, 41, 58, 43, ch[2])
    c.hline(51, 56, 42, br[2])
    c.px(57, 43, ms[3])

    c.save("jp-j18-ruin-control-pn")


# ---------------------------------------------------------------------------
# 3. jp-j18-ruin-boiler-tnk (4x3 = 64x48, Class A)
# Corroded riveted iron industrial boiler tank wrapped in peeling insulated
# pipes and rusted pressure handwheel.
# ---------------------------------------------------------------------------
def gen_ruin_boiler_tnk() -> None:
    c = PixelCanvas(64, 48)
    ib = P["ibushi"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    yl = P["yellow"]
    gl = P["glass"]
    cn = P["concrete"]
    ms = P["moss"]
    fl = P["foliage"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    c.rect(6, 43, 58, 46, ap[0])
    c.hline(10, 55, 47, ap[0])

    # Concrete mounting plinths under boiler tank (x=11..43, y=40..44)
    c.box(11, 40, 43, 44, cn[0])
    c.hline(12, 42, 41, cn[4])
    c.rect(12, 42, 42, 43, cn[2])
    c.rect(13, 42, 17, 43, ms[2])
    c.px(15, 41, ms[3])

    # Left vertical insulated return pipe (x=5..10, y=10..42)
    c.box(5, 10, 10, 42, st[0])
    # Top elbow entering boiler side at y=10..13
    c.rect(6, 10, 12, 13, cr[4])
    c.hline(6, 12, 10, st[0])
    c.hline(6, 12, 11, cr[5])
    # White asbestos insulation with dark rusted gap where wrapping peeled away (y=21..28)
    c.rect(6, 14, 9, 41, cr[3])
    c.vline(6, 14, 41, cr[5])
    c.rect(6, 21, 9, 28, ch[2])   # exposed rusted iron core!
    c.vline(7, 21, 28, ch[4])
    c.hline(6, 9, 20, kn[1])      # tattered frayed insulation edge
    c.hline(6, 9, 29, kn[1])
    for sy in (16, 33, 38):
        c.hline(5, 10, sy, kr[1])  # metal pipe clamp bands

    # Main Heavy Riveted Cylindrical Iron Boiler Tank (x=12..42, y=4..41)
    # Cylindrical vertical iron tank body (y=8..40)
    for y in range(8, 41):
        c.px(12, y, ib[0])
        c.px(42, y, ib[0])
        for x in range(13, 42):
            rel = (x - 12) / 30.0
            if rel < 0.18:
                col = ib[3]
            elif rel < 0.42:
                col = ib[4]
            elif rel < 0.68:
                col = ib[2]
            else:
                col = ib[1]
            c.px(x, y, col)

    # Curved boiler base seam
    c.hline(14, 40, 41, ib[0])
    c.hline(14, 40, 40, ib[1])

    # Deep 8px 3/4 Elliptical Domed Boiler Crown Cap (x=12..42, y=4..11)
    c.ellipse_fill(27, 8, 15, 4, ib[0])
    c.ellipse_fill(27, 8, 14, 3, ib[3])
    c.ellipse_fill(25, 7, 10, 2, ib[4])
    c.hline(18, 36, 11, ib[5])  # crisp front crown highlight
    c.hline(15, 39, 12, ib[0])  # riveted crown seam shadow

    # Top central steam dome flange & brass/rusted relief valve (x=23..31, y=0..7)
    c.box(23, 3, 31, 7, ib[0])
    c.rect(24, 4, 30, 5, st[4])
    c.hline(24, 30, 6, ch[3])
    c.rect(26, 0, 28, 3, ch[4])
    c.px(27, 0, yl[3])

    # Rivet seams (horizontal bands at y=13, y=23, y=37 + vertical seam at x=27)
    for rx in range(14, 41, 3):
        c.px(rx, 13, ib[5] if rx < 28 else ib[3])
        c.px(rx, 23, ib[5] if rx < 28 else ib[3])
        c.px(rx, 38, ib[4] if rx < 28 else ib[2])
    for ry in range(15, 37, 3):
        c.px(16, ry, ib[5])

    # Heavy Organic Rust & Corrosion patches across iron boiler hull (non-rectangular irregular blotches)
    rust_clusters = [
        (30, 9, [(0, 0), (1, 0), (2, 0), (3, 1), (1, 1), (2, 1), (4, 1), (2, 2), (3, 2)]),
        (32, 14, [
            (1, 0), (2, 0), (3, 0),
            (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1),
            (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (6, 2),
            (1, 3), (2, 3), (3, 3), (5, 3),
            (2, 4), (3, 4), (4, 4),
            (2, 5), (3, 6), (2, 7), (2, 8),
        ]),
        (14, 17, [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 4)]),
        (14, 32, [
            (0, 1), (1, 0), (2, 0), (0, 2), (1, 1), (2, 1), (3, 1),
            (1, 2), (2, 2), (3, 2), (4, 2), (0, 3), (1, 3), (2, 3), (2, 4), (1, 5),
        ]),
        (33, 30, [
            (2, 0), (3, 0), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1),
            (0, 2), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 2),
            (1, 3), (2, 3), (3, 3), (4, 3), (2, 4), (3, 4), (5, 4), (3, 5),
        ]),
    ]
    for ox, oy, pts in rust_clusters:
        for dx, dy in pts:
            c.px(ox + dx, oy + dy, ch[2])
        for dx, dy in pts[2::2]:
            c.px(ox + dx, oy + dy, ch[3])
    c.px(34, 16, ch[4])
    c.px(35, 15, br[3])
    c.px(16, 34, br[2])
    c.px(36, 32, ch[4])

    # Cast-iron round firebox inspection door on lower front (x=19..30, y=25..36)
    c.box(19, 25, 30, 36, kr[0])
    c.rect(20, 26, 29, 35, ib[2])
    c.hline(20, 29, 26, ib[4])
    c.box(21, 27, 28, 34, ch[2])
    # Soot streak below firebox latch & heavy hinge bolts
    c.rect(18, 27, 19, 28, st[4])
    c.rect(18, 33, 19, 34, st[4])
    c.rect(29, 30, 31, 31, ch[4])  # latch handle
    c.vline(24, 35, 39, kr[0])     # black soot streak

    # Cracked glass water-level sight tube on right front of tank (x=34..37, y=15..27)
    c.rect(34, 15, 37, 16, ch[4])
    c.rect(34, 26, 37, 27, ch[4])
    c.vline(35, 17, 25, gl[5])
    c.vline(36, 17, 25, gl[1])
    c.px(35, 21, kr[0])  # cracked break in sight glass

    # Wrapped Horizontal & Right-Side Peeling Insulated Steam Pipes (x=37..58, y=7..43)
    # Overhead pipe arching from boiler crown to right vertical manifold (x=31..52, y=3..9)
    c.rect(31, 4, 52, 8, st[0])
    c.hline(31, 51, 5, cr[5])
    c.hline(31, 51, 6, cr[3])
    c.hline(31, 51, 7, kn[1])
    # Peeled gap on overhead pipe exposing rusted steel
    c.rect(38, 5, 43, 7, ch[3])
    c.hline(38, 43, 5, ch[5])

    # Right main vertical insulated steam header column (x=47..53, y=5..43)
    c.box(47, 5, 53, 43, st[0])
    c.rect(48, 6, 52, 42, cr[3])
    c.vline(48, 6, 42, cr[5])
    # Peeling torn insulation strips hanging off around y=16..22 & y=31..38
    c.rect(48, 16, 52, 22, ch[2])
    c.vline(49, 16, 22, ch[4])
    c.px(46, 15, cr[4])  # flapping torn asbestos strip
    c.px(46, 16, cr[3])
    c.rect(48, 32, 52, 38, st[2])
    c.vline(49, 32, 38, ch[3])

    # Round analog steam pressure gauge at top-right (x=53..59, y=9..15)
    c.box(53, 9, 59, 15, kr[0])
    c.rect(54, 10, 58, 14, cr[5])
    c.line(56, 12, 57, 10, rd[3])
    c.px(55, 13, gl[4])

    # Iconic Rusted Red Spoked Pressure Handwheel Valve (x=43..53, y=21..31)
    # Outer circular handwheel rim (diameter 11px)
    c.ellipse_fill(48, 26, 5, 5, rd[0])
    c.ellipse_fill(48, 26, 4, 4, rd[3])
    # Cut out 4 inner quadrants between cross spokes so it reads as a real spoked wheel!
    for qx, qy in [(46, 24), (50, 24), (46, 28), (50, 28)]:
        c.rect(qx, qy, qx, qy, ib[1] if qx < 48 else cr[2])
    # Highlight upper-left wheel rim, rust lower-right rim, brass hub center
    c.hline(46, 50, 22, rd[4])
    c.vline(44, 24, 28, rd[4])
    c.hline(47, 51, 30, ch[3])
    c.rect(47, 25, 49, 27, yl[3])
    c.px(48, 26, ch[4])

    # Secondary drain pipe & moss on lower right (x=53..58, y=35..43)
    c.rect(53, 36, 57, 38, ch[3])
    c.rect(55, 36, 58, 43, st[2])
    c.px(56, 42, ms[3])
    c.px(54, 43, fl[3])

    c.save("jp-j18-ruin-boiler-tnk")


# ---------------------------------------------------------------------------
# 4. jp-j18-ruin-conveyor-b (4x2 = 64x32, Class B)
# Broken rusted factory roller conveyor belt strewn with crushed wooden crates
# and creeping weeds.
# ---------------------------------------------------------------------------
def gen_ruin_conveyor_b() -> None:
    c = PixelCanvas(64, 32)
    st = P["steel"]
    md = P["midori"]
    ch = P["cha"]
    br = P["brick"]
    cd = P["cedar"]
    wd = P["wood"]
    fl = P["foliage"]
    ms = P["moss"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow across full conveyor footprint
    c.rect(3, 27, 61, 29, ap[0])
    c.hline(6, 58, 30, ap[0])

    # Rusted H-frame support legs (back legs darker & 2px higher, front legs brighter & lower for 3/4 depth)
    # Left leg pair (standing upright at x=6..8) & Mid leg pair (x=31..33)
    for lx in (6, 31):
        c.vline(lx + 2, 17, 26, st[1])      # back leg
        c.vline(lx, 18, 28, st[0])          # front leg outline
        c.vline(lx + 1, 18, 28, md[2])      # faded industrial green steel leg
        c.hline(lx - 1, lx + 2, 28, ch[3])  # rusted footplate
        c.px(lx + 1, 24, ch[3])

    # Right leg buckled/collapsed diagonally (x=51..56, y=21..28)
    c.line(52, 21, 56, 28, st[0])
    c.line(53, 21, 57, 28, ch[3])

    # 1. Level Left-to-Center 3/4 Roller Conveyor Section (x=2..37, y=9..18)
    # Back steel side-channel rail (y=9..10)
    c.hline(2, 37, 9, st[0])
    c.hline(3, 37, 10, md[3])
    # Exposed cylindrical steel rollers inside 6px 3/4 top bed (y=11..15)
    c.rect(3, 11, 37, 15, kr[0])
    for rx in range(4, 37, 3):
        if rx == 25:
            # Missing jammed roller leaving dark gap!
            continue
        rusted = rx in (10, 19, 28, 34)
        c.vline(rx, 11, 15, ch[4] if rusted else st[4])
        c.px(rx, 11, ch[5] if rusted else st[5])
        c.vline(rx + 1, 11, 15, ch[2] if rusted else st[2])

    # Front steel side-channel rail (y=16..18) with bolt heads & rust
    c.hline(2, 37, 16, md[4])
    c.hline(2, 37, 17, md[2])
    c.hline(2, 37, 18, st[0])
    c.vline(2, 9, 18, st[0])
    for bx in range(5, 36, 6):
        c.px(bx, 17, st[4])
    c.rect(18, 16, 24, 17, ch[3])
    c.px(20, 17, br[3])

    # 2. Broken / Collapsed Right 3/4 Roller Conveyor Section sloping down to floor (x=38..61)
    # Slopes 1px down every ~4px from y=11 at x=38 down to y=17 at x=60
    for x in range(38, 61):
        drop = (x - 37) // 4
        yt = 10 + drop
        yb = 18 + drop
        # Back rail
        c.px(x, yt, st[0])
        c.px(x, yt + 1, ch[3] if (x % 5 < 2) else md[3])
        # Rollers inside bed
        for ry in range(yt + 2, yb - 2):
            if (x - 38) % 3 == 0:
                c.px(x, ry, st[4] if (x % 2 == 0) else ch[4])
            elif (x - 38) % 3 == 1:
                c.px(x, ry, st[2])
            else:
                c.px(x, ry, kr[0])
        # Front rail
        c.px(x, yb - 2, md[4] if (x % 4 != 0) else ch[4])
        c.px(x, yb - 1, ch[2] if (x > 48) else md[2])
        c.px(x, yb, st[0])
    c.vline(61, 16, 24, st[0])

    # Torn dark rubber conveyor belt strip hanging snapped over the break onto floor (x=33..45, y=13..28)
    c.rect(34, 12, 39, 16, kr[2])
    c.hline(34, 38, 12, kr[3])
    # Drooping rubber belt tongue falling to ground
    for dy in range(16, 28):
        ox = (dy - 16) // 3
        c.hline(35 + ox, 39 + ox, dy, kr[1])
        c.px(35 + ox, dy, kr[2])
        c.px(39 + ox, dy, kr[0])
    c.hline(38, 44, 28, kr[1])

    # 3. Crushed Wooden Factory Crates strewn on conveyor
    # Crate A (left-center: x=8..19, y=3..14) — 3/4 wooden crate with caved-in top slat
    c.box(8, 3, 19, 14, wd[0])
    c.rect(9, 4, 18, 7, cd[4])   # 4px 3/4 crate top
    c.hline(9, 18, 4, cd[5])
    c.rect(12, 5, 16, 7, kr[0])  # smashed dark hole in crate lid!
    c.line(11, 5, 15, 7, cd[3])  # splintered plank dipping into hole
    c.hline(9, 18, 8, cd[5])     # front top edge
    c.rect(9, 9, 18, 13, cd[3])  # front slats
    c.hline(9, 18, 11, wd[2])    # slat seam
    c.line(10, 9, 17, 13, cd[4])  # diagonal brace

    # Crate B (collapsed splintered wooden slats sliding down broken right section: x=42..53, y=10..19)
    c.box(42, 11, 52, 18, wd[0])
    c.rect(43, 12, 51, 14, cd[4])
    c.rect(43, 15, 51, 17, wd[3])
    c.line(41, 16, 48, 20, cd[5])  # loose broken plank jutting off
    c.line(41, 17, 48, 21, wd[1])

    # 4. Creeping green factory weeds & ivy climbing legs and jammed rollers
    weed_pts = [
        (24, 15, fl[2]), (25, 13, fl[4]), (25, 14, fl[3]), (26, 12, ms[4]), (26, 14, ms[3]),
        (30, 27, fl[2]), (31, 25, fl[3]), (32, 23, fl[4]), (32, 26, ms[3]), (33, 21, ms[4]),
        (46, 27, fl[2]), (47, 26, fl[4]), (48, 25, ms[4]), (49, 27, fl[3]),
        (56, 26, ms[2]), (57, 25, fl[3]), (58, 24, fl[4]), (59, 26, ms[3]),
    ]
    for wx, wy, wc in weed_pts:
        c.px(wx, wy, wc)

    c.save("jp-j18-ruin-conveyor-b")


# ---------------------------------------------------------------------------
# 5. jp-j18-ruin-forklift-a (4x2 = 64x32, Class B)
# Rusted abandoned yellow factory forklift with flat tires and green moss
# growing across its hood. NO people.
# ---------------------------------------------------------------------------
def gen_ruin_forklift_a() -> None:
    c = PixelCanvas(64, 32)
    yl = P["yellow"]
    og = P["orange"]
    ch = P["cha"]
    br = P["brick"]
    st = P["steel"]
    kr = P["kuro"]
    ap = P["asphalt"]
    ms = P["moss"]
    fl = P["foliage"]
    cr = P["cream"]

    # Ground contact shadow under chassis & forks
    c.rect(4, 27, 45, 30, ap[0])
    c.rect(45, 27, 61, 29, ap[0])

    # 1. Overhead Driver Roll-Cage Canopy (x=15..37, y=2..14) — completely EMPTY cab, NO people!
    # Back support pillars (darker, drawn behind seat & steering)
    c.vline(17, 6, 14, kr[2])
    c.vline(34, 6, 15, kr[2])

    # 5px 3/4 Slatted Overhead Guard Roof (x=15..37, y=2..6)
    c.box(15, 2, 37, 7, kr[0])
    c.rect(16, 3, 36, 6, kr[3])
    c.hline(16, 36, 3, st[4])
    # Slatted safety bars across roof top with sky/interior dark slits & patch of moss
    for gx in range(18, 35, 4):
        c.vline(gx, 4, 5, kr[1])
    c.rect(19, 3, 24, 5, ms[2])
    c.px(21, 4, ms[4])
    c.hline(16, 36, 6, st[3])  # front roof rail highlight

    # Empty operator seat & steering column inside open cab (x=18..35, y=9..17) — ZERO person!
    # Backrest & 3/4 seat cushion (dark cracked vinyl)
    c.box(18, 9, 22, 16, kr[0])
    c.rect(19, 10, 21, 15, kr[2])
    c.px(20, 12, cr[3])  # tiny foam tear on empty seat
    c.box(20, 14, 26, 17, kr[0])
    c.hline(21, 25, 15, kr[3])
    # Tilted steering column, wheel & twin hydraulic control levers (x=30..35, y=9..17)
    c.line(33, 16, 30, 10, kr[1])
    c.hline(29, 32, 10, kr[3])  # steering wheel rim
    c.px(29, 11, kr[0])
    c.vline(34, 12, 16, st[3])  # hydraulic tilt/lift lever
    c.px(34, 11, rd_knob := P["red"][3])

    # Front roll-cage pillars rising from body to canopy corners
    c.vline(15, 7, 14, kr[0])
    c.vline(16, 7, 14, kr[3])
    c.vline(36, 7, 16, kr[0])
    c.vline(35, 7, 16, st[3])
    # Small dead work-headlamp mounted on front-right pillar
    c.rect(37, 9, 38, 11, st[4])

    # 2. Forklift Yellow Body, Engine Hood & Heavy Counterweight Rear (x=3..40, y=13..26)
    # 6px deep 3/4 Engine Hood & Counterweight Top Plane (x=4..25, y=13..18)
    c.box(3, 13, 25, 26, yl[0])
    c.rect(4, 14, 24, 18, yl[4])
    c.hline(5, 23, 14, yl[5])
    # Low open cab footwell & front cowl (x=25..40, y=16..26)
    c.box(25, 16, 40, 26, yl[0])
    c.rect(25, 17, 30, 20, kr[1])   # dark empty floorboard footwell
    c.rect(31, 16, 39, 19, yl[4])   # 4px 3/4 front dashboard cowl top
    c.hline(31, 39, 16, yl[5])

    # Crisp 1px 3/4 side-edge bevel + vertical yellow body panel
    c.hline(4, 24, 19, yl[5])
    c.rect(4, 20, 39, 25, yl[3])
    c.hline(4, 39, 24, yl[2])
    c.hline(4, 39, 25, og[1])

    # Black-and-yellow diagonal hazard stripes on heavy rear counterweight (x=4..9, y=19..24)
    for hx in range(4, 10):
        for hy in range(19, 25):
            if (hx + hy) % 3 == 0:
                c.px(hx, hy, kr[1])

    # Engine louver vents & heavy rust flaking on yellow chassis
    for vx in (15, 17, 19, 21):
        c.vline(vx, 20, 22, yl[1])
    c.rect(11, 20, 14, 23, ch[3])
    c.px(12, 21, br[2])
    c.rect(26, 22, 31, 25, ch[2])
    c.px(28, 23, ch[4])

    # Lush Green Moss Carpet growing across the engine hood & counterweight top!
    moss_patches = [
        (6, 14, ms[3]), (7, 14, fl[4]), (8, 14, ms[4]), (9, 14, ms[3]),
        (5, 15, ms[2]), (6, 15, fl[3]), (7, 15, fl[4]), (8, 15, ms[4]), (9, 15, fl[3]), (10, 15, ms[2]),
        (7, 16, ms[2]), (8, 16, fl[3]), (9, 16, ms[3]), (10, 16, ms[4]), (11, 16, fl[2]),
        (14, 15, ms[3]), (15, 15, fl[4]), (16, 15, ms[4]), (17, 15, ms[2]),
        (13, 16, ms[2]), (14, 16, fl[3]), (15, 16, ms[3]), (16, 16, fl[3]),
        (15, 17, ms[2]), (16, 17, ms[3]),
        (15, 18, ms[2]), (16, 19, fl[2]),  # moss creeping over hood edge!
    ]
    for mx, my, mc in moss_patches:
        c.px(mx, my, mc)

    # 3. Squashed Flat Industrial Rubber Tires (Rear x=8..15, Front x=31..39)
    def draw_flat_tire(cx: int, r: int) -> None:
        # Wheel arch cutout
        c.rect(cx - r, 22, cx + r, 26, kr[0])
        # Deflated tire: rounded top (y=22..26), squashed wide flat pancake bottom at y=27..29!
        c.rect(cx - r + 1, 22, cx + r - 1, 27, kr[1])
        c.hline(cx - r + 2, cx + r - 2, 22, kr[2])
        # Bulging flat rubber base resting squashed on floor
        c.rect(cx - r - 1, 27, cx + r + 1, 29, kr[0])
        c.hline(cx - r, cx + r, 28, kr[2])
        # Rusted yellow/steel wheel rim hub lowered inside flat tire
        c.rect(cx - 2, 24, cx + 2, 27, ch[3])
        c.rect(cx - 1, 25, cx + 1, 26, st[3])
        c.px(cx, 26, kr[1])

    draw_flat_tire(11, 4)
    draw_flat_tire(35, 4)

    # 4. Vertical Twin-Rail Hydraulic Lift Mast & Lowered Rusted Steel Forks (x=41..62)
    # Twin vertical mast channels in 3/4 (back rail x=41..42, front rail x=43..45, y=2..27)
    c.box(41, 2, 45, 27, st[0])
    c.vline(42, 3, 26, st[2])   # back mast rail
    c.vline(43, 3, 26, kr[1])   # lift chain & cylinder channel
    c.vline(44, 3, 26, st[4])   # front mast rail highlight
    # Mast crossbars & rusted patches
    for cy in (4, 11, 18, 24):
        c.hline(41, 45, cy, st[3])
    c.vline(44, 13, 17, ch[3])
    c.vline(43, 6, 19, ch[2])   # rusted hoist chain

    # Fork carriage backrest (x=46..47, y=17..27)
    c.rect(46, 17, 47, 27, kr[1])
    c.vline(46, 18, 26, ch[3])

    # Two parallel 3/4 steel fork tines resting on the ground (x=47..61):
    # Back tine (higher: y=24..25, x=47..59)
    c.hline(47, 59, 24, st[3])
    c.hline(47, 58, 25, ch[2])
    # Front tine (lower & brighter: y=27..28, x=47..61)
    c.hline(47, 61, 27, st[4])
    c.hline(52, 57, 27, ch[4])  # rust patch on fork blade
    c.hline(47, 60, 28, st[0])
    # Little weed tuft growing right between the immobile fork blades!
    c.px(54, 26, fl[3])
    c.px(55, 25, fl[4])
    c.px(56, 26, ms[3])

    c.save("jp-j18-ruin-forklift-a")


# ---------------------------------------------------------------------------
# 6. jp-j18-ruin-chain-fnc (4x3 = 64x48, Class A)
# Bent rusted chain-link security fence topped with barbed wire and a torn
# crawl-through gap.
# ---------------------------------------------------------------------------
def gen_ruin_chain_fnc() -> None:
    c = PixelCanvas(64, 48)
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    cn = P["concrete"]
    pv = P["pavement"]
    rd = P["red"]
    cr = P["cream"]
    fl = P["foliage"]
    ms = P["moss"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow along fence curb base
    c.rect(2, 44, 62, 46, ap[0])

    # 1. Weathered 3/4 Concrete Perimeter Curb Base (x=2..61, y=37..44)
    # Broken gap in curb under crawl-through hole around x=28..37
    c.box(2, 37, 61, 44, cn[0])
    # 4px 3/4 flat top of concrete curb (y=38..40)
    c.rect(3, 38, 60, 40, cn[4])
    c.hline(3, 60, 38, cn[5])
    # Front vertical face of curb (y=41..43)
    c.rect(3, 41, 60, 43, cn[2])
    # Crumbled notch in concrete curb at x=29..36
    c.rect(29, 37, 36, 39, pv[1])
    c.hline(30, 35, 37, TRANSPARENT)
    c.px(28, 39, cn[1])
    c.px(37, 39, cn[1])
    # Moss & cracks on curb
    c.rect(8, 39, 13, 41, ms[2])
    c.px(10, 40, ms[3])
    c.rect(46, 40, 51, 42, ms[2])
    c.vline(19, 39, 43, pv[1])

    # 2. Chain-Link Diamond Wire Mesh (x=6..57, y=10..37) with Sagging Top & Crawl-Through Gap!
    # Top rail dip profile
    def top_rail_y(x: int) -> int:
        if 24 <= x <= 41:
            # Bent/pushed-down top rail over the breached bay
            dist = min(x - 24, 41 - x)
            return 9 + min(3, (dist + 1) // 2)
        return 9

    # Draw diamond lattice wire pixels (leaving transparent holes so background shows through!)
    for x in range(6, 58):
        ty = top_rail_y(x) + 2
        for y in range(ty, 37):
            # Torn triangular/oval crawl-through gap in center-right bay (x=27..39, y=19..37)!
            if 27 <= x <= 39 and y >= 19:
                # Wider at bottom (x=26..39 at y=36), narrower near top tear (x=31..35 at y=19)
                half_w = 2 + (y - 19) // 3
                if abs(x - 33) <= half_w:
                    continue
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                # Patchy rust vs dull galvanized steel wire
                is_rust = ((x * 7 + y * 3) % 11 < 4) or (25 <= x <= 41 and y >= 17)
                wire_c = ch[3] if is_rust else (st[4] if (y % 2 == 0) else st[3])
                c.px(x, y, wire_c)

    # Jagged bent loose wire ends curling around the torn crawl-through gap!
    frayed_ends = [
        (29, 21), (30, 20), (35, 20), (36, 22),
        (27, 26), (28, 27), (38, 25), (37, 26),
        (26, 32), (27, 33), (39, 31), (38, 32),
    ]
    for fx, fy in frayed_ends:
        c.px(fx, fy, ch[4])
        c.px(fx, fy + 1, st[4])

    # Top & Bottom horizontal steel tension rails
    for x in range(5, 59):
        ry = top_rail_y(x)
        rusted = 25 <= x <= 40 or (x % 9 < 2)
        c.px(x, ry, st[0])
        c.px(x, ry + 1, ch[3] if rusted else st[4])
        if not (28 <= x <= 38):
            c.px(x, 36, ch[2] if rusted else st[3])

    # 3. Four Tubular Steel Posts + 3/4 Angled Barbed-Wire Extension Arms
    posts = [
        (5, 0),    # Left post (straight)
        (23, 1),   # Mid-left post (leaning 1px right at top!)
        (42, 0),   # Mid-right post
        (58, 0),   # Right post
    ]
    barbed_anchors: list[list[tuple[int, int]]] = []
    for px0, lean in posts:
        for y in range(8, 39):
            shift = lean if y < 20 else 0
            cx = px0 + shift
            rusted = (y % 7 < 3)
            c.px(cx - 1, y, st[0])
            c.px(cx, y, ch[4] if rusted else st[5])
            c.px(cx + 1, y, ch[2] if rusted else st[2])
        # 3/4 Angled barbed-wire outrigger arm tilting up-forward (y=2..8)
        top_x = px0 + lean
        c.line(top_x, 8, top_x - 2, 2, st[0])
        c.line(top_x + 1, 8, top_x - 1, 2, ch[3])
        barbed_anchors.append([(top_x - 2, 2), (top_x - 1, 4), (top_x, 6)])

    # 3 Strands of Rusted Barbed Wire across top (middle bay bottom strand snapped & dangling!)
    for s_idx in range(3):
        for seg in range(3):
            x1, y1 = barbed_anchors[seg][s_idx]
            x2, y2 = barbed_anchors[seg + 1][s_idx]
            if seg == 1 and s_idx == 2:
                # Snapped barbed wire strand over breached middle bay!
                c.line(x1, y1, x1 + 6, y1 + 4, ch[3])
                c.line(x2, y2, x2 - 5, y2 + 3, st[3])
                continue
            for x in range(x1 + 1, x2):
                # Slight catenary sag
                sag = 1 if (x1 + 4 < x < x2 - 4) else 0
                wy = y1 + sag
                c.px(x, wy, ch[3] if (x % 3 == 0) else st[3])
                # Razor barbs every 5px
                if x % 5 == 2:
                    c.px(x, wy - 1, st[5])
                    c.px(x, wy + 1, ch[4])

    # 4. Crooked Rusted Warning Plaque ("KEEP OUT / 立入禁止" graphic sign) wired to left bay (x=9..20, y=15..22)
    c.box(9, 15, 20, 22, rd[0])
    c.rect(10, 16, 19, 21, cr[4])
    c.rect(10, 16, 19, 17, rd[3])  # red danger header bar
    # Bold dark/red kanji-like warning glyphs + rust stain corner
    for gx in (11, 13, 15, 17):
        c.vline(gx, 19, 20, kr[1])
    c.rect(17, 19, 19, 21, ch[3])

    # 5. Tall Factory Weeds growing at fence base
    for wx, wh in [(4, 3), (7, 4), (21, 3), (26, 4), (40, 4), (44, 3), (56, 3), (60, 2)]:
        for dy in range(wh):
            c.px(wx, 43 - dy, fl[3] if dy < wh - 1 else fl[4])
        c.px(wx + 1, 43, ms[2])

    c.save("jp-j18-ruin-chain-fnc")


# ---------------------------------------------------------------------------
# 7. jp-j18-ruin-elec-box (2x3 = 32x48, Class A)
# Rusted open factory wall electrical breaker box hanging with frayed copper
# wires and yellow bolt emblem.
# ---------------------------------------------------------------------------
def gen_ruin_elec_box() -> None:
    c = PixelCanvas(32, 48)
    st = P["steel"]
    tl = P["tile"]
    ch = P["cha"]
    br = P["brick"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    cr = P["cream"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Floor drop shadow beneath wall box & hanging cable loops
    c.rect(5, 44, 27, 46, ap[0])

    # Overhead steel electrical conduit pipes feeding into top of box (y=0..6)
    for cx in (8, 15):
        c.vline(cx, 0, 5, st[0])
        c.vline(cx + 1, 0, 5, st[4])
        c.vline(cx + 2, 0, 5, ch[2])
        c.hline(cx, cx + 2, 5, ch[4])  # rusted locknut collar

    # 1. Main Wall Breaker Enclosure (x=4..22, y=5..37)
    # 6px 3/4 Top Metal Roof (y=5..10)
    c.box(4, 5, 22, 37, st[0])
    c.rect(5, 6, 21, 10, tl[3])
    c.hline(5, 21, 6, tl[5])
    # Rust patches on top plane
    c.rect(14, 7, 20, 9, ch[3])
    c.px(16, 8, ch[4])
    # Crisp 1px front top lip (y=11) + 1px dark eave shadow (y=12)
    c.hline(5, 21, 11, tl[5])
    c.hline(14, 20, 11, ch[4])
    c.hline(5, 21, 12, kr[0])

    # Recessed Steel Cabinet Rim & Dark Breaker Interior (x=5..21, y=13..36)
    c.box(5, 13, 21, 36, tl[2])
    c.rect(6, 14, 20, 35, kr[0])
    # Scorch soot mark around shorted middle breaker
    c.rect(8, 22, 17, 27, ap[1])

    # Copper main vertical busbars & rows of industrial circuit breakers inside!
    c.vline(12, 16, 32, og[3])
    c.vline(14, 16, 32, og[4])
    # Top Ceramic Knife-Switch / Fuse block (y=15..19)
    for fx in (8, 12, 16):
        c.rect(fx, 15, fx + 2, 18, cr[4])
        c.px(fx + 1, 16, og[4])
    # Two rows of black MCCB toggle breakers (y=21..25 & y=28..32)
    for by in (21, 28):
        c.rect(7, by, 11, by + 3, kr[2])
        c.rect(15, by, 19, by + 3, kr[2])
        c.px(9, by + 1, rd[3])    # tripped red toggle
        c.px(17, by + 2, cw := P["coolwhite"][4])

    # 2. Rusted Open Steel Door Swung Out & Hanging Tilted on Right (x=20..30, y=10..39)
    # Top hinge intact at (21, 14), bottom hinge snapped loose so door sags down-right!
    c.rect(20, 14, 22, 15, ch[4])  # upper hinge
    c.box(21, 11, 30, 39, st[0])
    c.hline(22, 29, 12, tl[5])     # 1px top thickness of heavy steel door
    c.rect(22, 13, 29, 38, tl[3])
    c.vline(22, 13, 38, tl[4])
    # Heavy organic rust corrosion across lower third of open door
    for rx, ry, rc in [
        (23, 30, ch[2]), (24, 31, ch[2]), (27, 29, ch[2]), (28, 30, ch[3]),
        (22, 32, ch[2]), (23, 32, ch[3]), (24, 32, ch[2]), (26, 31, ch[2]), (27, 31, ch[3]), (28, 31, ch[2]),
    ]:
        c.px(rx, ry, rc)
    c.rect(22, 33, 29, 38, ch[2])
    c.rect(23, 34, 27, 37, ch[3])
    c.px(25, 35, br[3])
    c.px(28, 36, ch[4])

    # Crisp Yellow Triangular High-Voltage Emblem & Bright Lightning Bolt on open door (x=22..29, y=17..25)
    # Dark hazard triangle outline pointing up
    c.px(25, 17, kr[0])
    c.px(26, 17, kr[0])
    c.hline(24, 27, 18, kr[0])
    c.hline(23, 28, 19, kr[0])
    for ty in range(20, 24):
        c.hline(22, 29, ty, kr[0])
    c.hline(22, 29, 24, kr[0])
    # Yellow hazard triangle interior fill
    c.hline(25, 26, 18, yl[5])
    c.hline(24, 27, 19, yl[4])
    for ty in range(20, 24):
        c.hline(23, 28, ty, yl[4])
    # Crisp unmistakable diagonal zig-zag dark lightning bolt inside yellow triangle
    c.px(26, 19, kr[0])
    c.px(25, 20, kr[0])
    c.px(25, 21, kr[0])
    c.px(26, 21, kr[0])
    c.px(26, 22, kr[0])
    c.px(25, 23, kr[0])

    # 3. Tangled Frayed Copper, Red, Yellow & Blue Wires Dangling Below Box (y=33..45)
    # Torn rusted bottom conduit stub
    c.rect(9, 37, 11, 40, ch[3])
    # Red insulated wire loop
    c.line(8, 33, 6, 40, rd[3])
    c.line(6, 40, 8, 43, rd[3])
    c.px(9, 44, og[5])  # bare stripped copper tip!
    # Bare braided copper wire strand dangling longest
    c.line(13, 32, 12, 39, og[3])
    c.line(12, 39, 14, 44, og[4])
    c.px(14, 45, og[5])
    c.px(13, 45, og[4])
    # Yellow & Blue frayed wires
    c.line(16, 33, 18, 41, yl[4])
    c.px(19, 42, og[5])
    c.line(18, 34, 20, 39, bl[3])
    c.line(20, 39, 17, 43, bl[4])

    c.save("jp-j18-ruin-elec-box")


# ---------------------------------------------------------------------------
# 8. jp-j18-ruin-steel-beam (4x2 = 64x32, Class B)
# Collapsed weathered red-oxide I-beam steel girders resting across broken
# concrete rubble chunks.
# ---------------------------------------------------------------------------
def gen_ruin_steel_beam() -> None:
    c = PixelCanvas(64, 32)
    br = P["brick"]
    rd = P["red"]
    ak = P["aka"]
    ch = P["cha"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    ms = P["moss"]
    fl = P["foliage"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadows under concrete rubble & collapsed steel girders
    c.rect(3, 26, 61, 29, ap[0])
    c.hline(12, 58, 30, ap[0])

    # 1. Broken Concrete Rubble Block A (Back-Right: x=38..58, y=7..23)
    c.box(38, 8, 57, 22, cn[0])
    # 5px 3/4 fractured concrete top plane
    c.rect(39, 9, 56, 13, cn[4])
    c.hline(40, 54, 9, cn[5])
    c.line(45, 9, 49, 13, pv[2])  # crack across concrete top
    # Craggy vertical fracture front face
    c.rect(39, 14, 56, 21, cn[2])
    c.rect(48, 15, 55, 20, pv[2])
    # Bent rusted steel rebar rods jutting out of right concrete face!
    c.line(57, 13, 61, 11, ch[3])
    c.line(57, 17, 62, 18, ch[4])

    # 2. Secondary Collapsed Red-Oxide I-Beam Girder (angled back-left -> mid-right: x=8..52, y=6..18)
    for x in range(10, 51):
        y0 = 6 + (x - 10) // 10
        # Top flange (3px 3/4 strip)
        c.px(x, y0, br[0])
        c.px(x, y0 + 1, ak[4] if (x % 7 != 0) else st[4])
        c.px(x, y0 + 2, br[4])
        # Shadowed recessed web (3px)
        c.px(x, y0 + 3, br[1])
        c.px(x, y0 + 4, ch[1])
        # Lower flange lip
        c.px(x, y0 + 5, br[3])
        c.px(x, y0 + 6, br[0])
    # Crisp I-section profile on back-left end (x=8..10, y=6..12)
    c.hline(8, 10, 7, ak[5])
    c.vline(9, 7, 11, ak[3])
    c.hline(8, 10, 11, br[4])

    # 3. Broken Concrete Rubble Slab B (Left-Front support pillow: x=3..22, y=15..27)
    c.box(3, 16, 22, 27, cn[0])
    c.rect(4, 17, 21, 21, cn[4])   # 5px 3/4 concrete top
    c.hline(5, 19, 17, cn[5])
    c.rect(4, 22, 21, 26, cn[2])   # rough fractured concrete front
    c.rect(5, 24, 10, 26, ms[2])   # moss on rubble
    c.line(3, 21, 1, 23, ch[3])    # protruding bent rebar on left

    # 4. Foreground Primary Red-Oxide I-Beam Steel Girder (resting diagonally x=5..58, y=10..28)
    for x in range(6, 55):
        y0 = 11 + (x - 6) // 7
        peeled = (24 <= x <= 30)  # grey primer & rust patch
        # 5px deep 3/4 Top Flange (y0..y0+4)
        c.px(x, y0, br[0])
        c.px(x, y0 + 1, st[4] if peeled else ak[4])
        c.px(x, y0 + 2, st[3] if peeled else br[4])
        c.px(x, y0 + 3, ch[3] if (x % 9 < 3) else br[3])
        c.px(x, y0 + 4, ak[5] if not peeled else st[5])  # crisp front flange bevel!
        # Bolt rivets along top flange edges every 4px
        if x % 4 == 1:
            c.px(x, y0 + 1, br[1])
            c.px(x, y0 + 3, ch[5])
        # Deep recessed central vertical web (y0+5..y0+8)
        c.px(x, y0 + 5, kr[0])
        c.px(x, y0 + 6, br[1])
        c.px(x, y0 + 7, ch[2] if (x % 5 < 2) else br[2])
        c.px(x, y0 + 8, br[1])
        # Protruding lower 3/4 bottom flange shelf & front edge (y0+9..y0+10)
        c.px(x, y0 + 9, br[4] if not peeled else ch[4])
        c.px(x, y0 + 10, br[0])

    # Bolted steel splice-plate bracket in center of main girder web (x=28..35, y=18..23)
    c.box(28, 18, 35, 22, st[1])
    c.rect(29, 19, 34, 21, ch[3])
    for bx in (30, 33):
        c.px(bx, 20, st[4])

    # Unmistakable Crisp 'I'-Shaped Steel Cross-Section Cut Face at Right End (x=54..59, y=18..28)!
    c.rect(54, 18, 59, 28, br[0])
    # Top bar of 'I'
    c.hline(55, 58, 19, ak[5])
    c.hline(55, 58, 20, br[4])
    # Recessed pockets left & right of central web
    c.rect(55, 21, 55, 25, kr[0])
    c.rect(58, 21, 58, 25, br[1])
    # Central vertical web of 'I'
    c.vline(56, 20, 26, ak[5])
    c.vline(57, 20, 26, br[4])
    # Bottom bar of 'I'
    c.hline(55, 58, 26, ak[5])
    c.hline(55, 58, 27, br[3])

    # Left end edge closure of foreground I-beam (x=5..6, y=11..21)
    c.vline(5, 11, 21, br[0])

    # Smaller scattered concrete chunks & green weeds in foreground (y=24..29)
    c.box(25, 25, 31, 29, cn[0])
    c.hline(26, 30, 26, cn[5])
    c.rect(26, 27, 30, 28, cn[2])

    for wx, wy, wc in [
        (19, 27, fl[3]), (20, 26, fl[4]), (21, 27, ms[3]),
        (33, 27, ms[2]), (34, 26, fl[3]), (35, 25, fl[4]), (36, 27, ms[4]),
        (46, 27, ms[3]), (47, 26, fl[3]),
    ]:
        c.px(wx, wy, wc)

    c.save("jp-j18-ruin-steel-beam")


# ---------------------------------------------------------------------------
# 9. jp-j18-ruin-crane-hook (2x3 = 32x48, Class A)
# Heavy rusted yellow-and-black striped industrial overhead crane hook
# dangling on a thick steel chain.
# ---------------------------------------------------------------------------
def gen_ruin_crane_hook() -> None:
    c = PixelCanvas(32, 48)
    yl = P["yellow"]
    og = P["orange"]
    ch = P["cha"]
    br = P["brick"]
    st = P["steel"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground projection shadow directly beneath dangling crane hook
    c.ellipse_fill(16, 46, 5, 1, ap[0])

    # 1. Overhead Hoist Trolley Chain-Guide Bracket at Top (x=8..23, y=0..8)
    c.box(8, 0, 23, 8, st[0])
    # 4px 3/4 top housing plate (y=1..4)
    c.rect(9, 1, 22, 4, st[3])
    c.hline(9, 22, 1, st[4])
    c.rect(17, 2, 21, 4, ch[3])  # rust patch on top plate
    # Front bevel & heavy riveted guide collar (y=5..7)
    c.hline(9, 22, 5, st[5])
    c.rect(9, 6, 22, 7, st[2])
    for rx in (10, 13, 18, 21):
        c.px(rx, 6, st[4])

    # 2. Thick Heavy-Duty Twin Steel Load Chains (x=11..20, y=8..20)
    # Left chain at x=11..14, Right chain at x=17..20 with alternating oval & edge-on links!
    for cx in (11, 17):
        for ly in range(8, 20, 4):
            # Face-on thick oval link (4px wide x 3px tall, hollow center)
            rusted = (ly + cx) % 3 == 0
            c.box(cx, ly, cx + 3, ly + 2, st[0])
            c.px(cx + 1, ly, ch[4] if rusted else st[4])
            c.px(cx + 2, ly, ch[3] if rusted else st[3])
            c.px(cx, ly + 1, ch[4] if rusted else st[5])
            c.px(cx + 3, ly + 1, st[2])
            # Edge-on connecting vertical link (2px wide)
            if ly + 3 < 20:
                c.px(cx + 1, ly + 3, st[5])
                c.px(cx + 2, ly + 3, ch[2] if rusted else st[1])

    # 3. Massive Yellow-and-Black Striped Crane Sheave Pulley Block (x=7..24, y=19..33)
    # Strict orthogonal vertical side edges (x=7..24) + 5px 3/4 Top Shoulder Block (y=19..23)!
    c.box(7, 19, 24, 33, kr[0])
    c.rect(8, 20, 23, 23, yl[3])
    c.hline(8, 23, 20, yl[5])
    # Recessed chain entry slots & rust on 3/4 top face
    c.rect(11, 20, 14, 22, kr[1])
    c.rect(17, 20, 20, 22, kr[1])
    c.rect(19, 21, 23, 23, ch[3])

    # Crisp 1px front shoulder highlight (y=24)
    c.hline(8, 23, 24, yl[5])
    c.hline(19, 22, 24, ch[4])

    # Vertical Front Cheek Plate (x=8..23, y=25..32) with bold diagonal hazard chevron stripes!
    for y in range(25, 33):
        for x in range(8, 24):
            # Diagonal hazard stripe pattern (3px yellow, 3px dark charcoal)
            band = (x + y) % 6
            if band < 3:
                col = yl[4] if x < 17 else yl[3]
            else:
                col = kr[1] if x < 17 else kr[0]
            c.px(x, y, col)

    # Heavy rust corrosion & chipped paint patches over hazard block
    c.rect(8, 30, 11, 32, ch[3])
    c.px(9, 31, br[2])
    c.rect(20, 26, 23, 29, ch[3])
    c.px(21, 27, ch[4])

    # Central heavy steel pulley axle boss & corner structural rivets
    c.box(14, 27, 17, 30, st[0])
    c.rect(15, 28, 16, 29, st[4])
    c.px(15, 28, st[5])
    for rx, ry in [(9, 26), (22, 26), (9, 31), (22, 31)]:
        c.px(rx, ry, st[4])

    # 4. Heavy Forged Swivel Collar (x=13..18, y=33..35) & Massive Curved Industrial J-Hook (y=35..45)
    c.box(13, 33, 18, 35, st[0])
    c.hline(14, 17, 34, st[4])

    # Forged J-Hook: vertical neck at x=15..18 (y=35..38), sweeping right to x=16..21 (y=38..42),
    # thick rounded bottom saddle x=11..20 (y=42..45), curving sharply up-left to pointed hook tip x=9..11 (y=38..42)!
    # Neck & right outer spine
    c.rect(15, 35, 18, 38, st[0])
    c.px(16, 36, st[4])
    c.px(17, 36, ch[3])
    c.px(16, 37, st[4])
    c.px(17, 37, st[2])

    c.rect(16, 38, 20, 42, st[0])
    c.vline(21, 39, 42, st[0])
    c.vline(17, 38, 42, st[4])
    c.vline(18, 38, 42, st[3])
    c.vline(19, 39, 42, ch[3])
    c.vline(20, 39, 42, st[2])

    # Thick bottom forged hook saddle (y=42..45, x=10..20)
    c.rect(11, 42, 19, 45, st[0])
    c.px(10, 42, st[0])
    c.px(10, 43, st[0])
    c.px(20, 43, st[0])
    c.hline(12, 18, 42, st[5])   # bright polished steel wear saddle inside hook throat!
    c.hline(11, 19, 43, st[3])
    c.hline(12, 18, 44, ch[3])   # rusted underside of hook belly

    # Upturned pointed hook tip on left (x=9..12, y=38..42) leaving a clean open 4x4 hook throat at x=12..15, y=38..41!
    c.rect(9, 39, 11, 42, st[0])
    c.px(10, 38, st[0])
    c.px(11, 38, st[0])
    c.px(10, 39, st[5])
    c.px(10, 40, st[4])
    c.px(10, 41, st[3])
    # Thin diagonal spring safety latch wire from neck (15, 37) to tip (11, 39)
    c.px(14, 37, ch[4])
    c.px(13, 38, ch[3])
    c.px(12, 38, ch[4])

    c.save("jp-j18-ruin-crane-hook")


# ---------------------------------------------------------------------------
# 10. jp-j18-ruin-rubble-dc (4x2 = 64x32, Class C)
# Walkable ground decal of broken concrete chunks, rusted rebar and weeds
# across cracked factory floor.
# ---------------------------------------------------------------------------
def gen_ruin_rubble_dc() -> None:
    c = PixelCanvas(64, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    ch = P["cha"]
    br = P["brick"]
    ms = P["moss"]
    fl = P["foliage"]
    st = P["steel"]

    # Organic walkable concrete dust & spalled mortar patches (NO hard rectangular border!)
    dust_islands = [
        (16, 15, 9, 5),
        (31, 17, 12, 6),
        (47, 14, 9, 5),
        (24, 11, 7, 4),
    ]
    for cx, cy, rx, ry in dust_islands:
        c.ellipse_fill(cx, cy, rx, ry, pv[3])
        c.ellipse_fill(cx, cy, rx - 2, max(1, ry - 1), pv[4])

    # Jagged radiating factory floor crack network
    cracks = [
        (4, 12, 15, 15),
        (15, 15, 27, 13),
        (27, 13, 37, 18),
        (37, 18, 51, 14),
        (51, 14, 59, 17),
        (18, 15, 11, 24),
        (27, 13, 24, 5),
        (35, 17, 42, 26),
        (46, 15, 52, 7),
    ]
    for x1, y1, x2, y2 in cracks:
        c.line(x1, y1, x2, y2, pv[1])
        c.px((x1 + x2) // 2, (y1 + y2) // 2 + 1, cn[5])  # 1px chipped crack lip highlight

    # Exposed rusted steel rebar grid & bent rods emerging from shattered floor cavity (center x=26..37, y=12..20)
    c.ellipse_fill(31, 16, 6, 3, pv[0])
    for rx in (28, 31, 34):
        c.vline(rx, 13, 19, ch[3])
    for ry in (15, 18):
        c.hline(26, 36, ry, ch[4])
    # Bent loose rebar rods poking out at low walkable angles
    c.line(21, 18, 27, 15, ch[3])
    c.line(36, 17, 42, 20, ch[4])
    c.line(44, 12, 50, 10, br[3])

    # Helper to draw low-profile walkable 3/4 broken concrete slab chunks (2~3px top + 1px dark step)
    def draw_concrete_chunk(x1: int, y1: int, w: int, h: int) -> None:
        c.rect(x1, y1, x1 + w - 1, y1 + h - 1, cn[1])
        c.rect(x1, y1, x1 + w - 1, y1 + h - 2, cn[4])
        c.hline(x1 + 1, x1 + w - 2, y1, cn[5])
        c.hline(x1, x1 + w - 1, y1 + h - 1, pv[0])

    # Scattered broken concrete slabs & pebbles across decal
    chunks = [
        (8, 13, 6, 4),
        (14, 19, 7, 4),
        (20, 8, 5, 3),
        (37, 11, 6, 4),
        (38, 21, 7, 4),
        (48, 15, 6, 4),
        (53, 20, 5, 3),
    ]
    for cx1, cy1, cw, ch_h in chunks:
        draw_concrete_chunk(cx1, cy1, cw, ch_h)

    # Small grit pebbles & a rusted hex nut / bolt on floor
    for px0, py0, pc in [
        (6, 17, cn[4]), (12, 10, cn[3]), (19, 25, cn[4]), (25, 22, pv[2]),
        (30, 24, cn[5]), (44, 24, cn[3]), (56, 12, cn[4]), (58, 22, pv[2]),
        (23, 16, st[3]), (24, 16, ch[4]),  # rusted bolt
    ]:
        c.px(px0, py0, pc)

    # Hardy factory weeds & moss clusters sprouting from concrete cracks
    weed_clusters = [
        (15, 14), (16, 13), (28, 12), (29, 11),
        (34, 20), (35, 19), (46, 14), (47, 13), (12, 22),
    ]
    for wx, wy in weed_clusters:
        c.px(wx, wy, ms[2])
        c.px(wx + 1, wy, fl[3])
        c.px(wx, wy - 1, fl[4])
        c.px(wx - 1, wy, ms[3])

    c.save("jp-j18-ruin-rubble-dc")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-ruin-rust-drum", 3, 2, "B"),
    ("jp-j18-ruin-control-pn", 4, 3, "A"),
    ("jp-j18-ruin-boiler-tnk", 4, 3, "A"),
    ("jp-j18-ruin-conveyor-b", 4, 2, "B"),
    ("jp-j18-ruin-forklift-a", 4, 2, "B"),
    ("jp-j18-ruin-chain-fnc", 4, 3, "A"),
    ("jp-j18-ruin-elec-box", 2, 3, "A"),
    ("jp-j18-ruin-steel-beam", 4, 2, "B"),
    ("jp-j18-ruin-crane-hook", 2, 3, "A"),
    ("jp-j18-ruin-rubble-dc", 4, 2, "C"),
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
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b06 Abandoned Factory & Industrial Ruins (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j18-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ruin_rust_drum()
    gen_ruin_control_pn()
    gen_ruin_boiler_tnk()
    gen_ruin_conveyor_b()
    gen_ruin_forklift_a()
    gen_ruin_chain_fnc()
    gen_ruin_elec_box()
    gen_ruin_steel_beam()
    gen_ruin_crane_hook()
    gen_ruin_rubble_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
