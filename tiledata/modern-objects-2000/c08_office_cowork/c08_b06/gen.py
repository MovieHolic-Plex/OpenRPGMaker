#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c08_b06 — 서버실·IDC·네트워크·보안 관제 10종

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Alpha: strictly binary (0 or 255)
Pure black (#000000): 0px
Perspective: Form-Class A/B/C physical-depth 3/4 top-down orthographic
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            hx = hx.lstrip("#")
            rgb = (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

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


def assert_valid(img: Image.Image, name: str) -> None:
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: illegal RGB {(r,g,b)} at ({x},{y})"


# ---------------------------------------------------------------------------
# 1. mo2k-c08-server-rack-42u (32x48, Class A)
# Tall matte-black perforated 42U IT server rack glowing with crisp rows of
# green, cyan, and amber status LEDs
# ---------------------------------------------------------------------------
def gen_server_rack_42u() -> Image.Image:
    c = Canvas(32, 48)
    k = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    yl = P["yellow"]
    og = P["orange"]
    bl = P["blue"]
    cw = P["coolwhite"]
    asp = P["asphalt"]

    # Ground shadow (bottom-right directional light)
    c.rect(5, 45, 29, 46, asp[0])
    c.vline(29, 41, 45, asp[0])

    # Outer strictly-vertical Class A cabinet silhouette (x=3..28, y=2..45)
    c.rect(3, 2, 28, 44, k[1])
    c.hline(4, 27, 2, k[1])
    c.vline(3, 3, 44, k[1])
    c.vline(28, 3, 44, k[0])
    c.hline(3, 28, 44, k[0])

    # Top 3/4 Deck (7px deep: y=3..8 + 1px front bevel y=9 + 1px eave shadow y=10)
    for y in range(3, 9):
        for x in range(4, 28):
            c.set(x, y, k[3] if x < 21 else k[2])
    c.hline(4, 22, 3, k[4])
    c.vline(4, 3, 8, k[4])

    # Top exhaust fan grille (x=7..15, y=4..7)
    c.rect(7, 4, 15, 7, k[1])
    c.rect(8, 5, 14, 6, k[0])
    for fx in (9, 11, 13):
        c.vline(fx, 4, 7, k[2])
    c.set(11, 5, st[3])

    # Top rear cable-entry brush grommet (x=18..25, y=4..6) with neat Cat6 trunk tips
    c.rect(18, 4, 25, 6, k[0])
    c.hline(18, 25, 6, k[2])
    c.set(19, 4, bl[4])
    c.set(20, 4, bl[5])
    c.set(21, 5, bl[3])
    c.set(23, 4, yl[4])
    c.set(24, 5, gl[5])

    # Crisp 1px front roof edge + 1px under-eave shadow
    c.hline(4, 21, 9, k[5])
    c.hline(22, 27, 9, k[4])
    c.hline(4, 27, 10, k[0])

    # Front cabinet frame posts & header
    c.vline(4, 11, 43, k[3])
    c.vline(5, 11, 43, k[2])
    c.vline(26, 11, 43, k[2])
    c.vline(27, 11, 43, k[1])
    c.rect(6, 11, 25, 12, k[2])
    # Rack ID label plate "R-01" & top power status
    c.rect(6, 11, 10, 12, cw[4])
    c.set(7, 11, bl[3])
    c.set(9, 12, k[2])
    c.set(23, 11, gr[5])
    c.set(25, 11, gl[6])

    # Swing-handle biometric door latch on right stile
    c.rect(26, 24, 27, 29, k[0])
    c.vline(26, 25, 28, st[4])
    c.set(26, 24, gl[5])

    # Perforated dark interior bay (x=6..25, y=13..42)
    c.rect(6, 13, 25, 42, k[0])
    for ry in range(13, 43, 2):
        c.set(6, ry, st[2])
        c.set(25, ry, st[1])

    # U1-U2: Top TOR Fiber/Ethernet Switch (y=13..15)
    c.rect(7, 13, 24, 15, k[1])
    c.hline(7, 24, 13, k[2])
    for sx, col in [(8, gr[5]), (10, gr[4]), (12, gl[6]), (14, gr[5]), (16, yl[4]), (19, gl[6]), (21, gl[5]), (23, gr[5])]:
        c.set(sx, 14, col)

    # U4-U11: 6U Blade Server Chassis (y=17..22)
    c.rect(7, 17, 24, 22, k[1])
    for bx in range(8, 24, 2):
        c.vline(bx, 17, 22, k[2])
        c.vline(bx + 1, 17, 22, k[0])
        led = gl[6] if (bx % 4 == 0) else gr[5]
        if bx == 18:
            led = og[4]
        c.set(bx, 18, led)
        c.set(bx, 21, st[3])

    # Three 2U Compute Nodes (y=24..26, y=28..30, y=32..34)
    node_specs = [
        (24, [gr[5], gl[6], gr[4]], [gr[4], gr[5], yl[4], gr[4]]),
        (28, [gl[6], gl[5], gr[5]], [gl[5], gr[4], gl[6], gr[5]]),
        (32, [gr[5], yl[5], og[4]], [gr[5], gr[4], yl[4], gl[5]]),
    ]
    for ny, left_leds, bay_leds in node_specs:
        c.rect(7, ny, 24, ny + 2, k[1])
        c.hline(7, 24, ny, k[2])
        for i, lc in enumerate(left_leds):
            c.set(8 + i, ny + 1, lc)
        for di, dc in enumerate(bay_leds):
            dx = 12 + di * 3
            c.rect(dx, ny + 1, dx + 1, ny + 2, k[0])
            c.set(dx, ny + 1, dc)
            c.set(dx + 1, ny + 2, st[2])

    # U32-U42: 4U NVMe SAN Storage Array (y=36..41)
    c.rect(7, 36, 24, 41, k[1])
    c.hline(7, 24, 36, st[2])
    c.rect(8, 37, 11, 38, bl[2])
    c.set(9, 37, gl[6])
    c.set(10, 38, gl[5])
    c.set(8, 40, gr[5])
    c.set(10, 40, yl[4])
    for nx in range(13, 24, 2):
        c.vline(nx, 37, 40, k[0])
        c.set(nx, 37, gr[5] if nx != 19 else yl[4])
        c.set(nx, 39, gl[5] if nx % 4 == 1 else gr[4])

    # Lower bezel & heavy leveling feet
    c.hline(5, 26, 43, k[2])
    c.rect(5, 44, 8, 45, st[2])
    c.rect(23, 44, 26, 45, st[1])
    c.hline(5, 8, 45, k[0])
    c.hline(23, 26, 45, k[0])
    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c08-server-rack-open (32x48, Class C)
# Open-frame IT network switch rack neatly bundled with bright blue and yellow
# Cat6 Ethernet patch cables
# ---------------------------------------------------------------------------
def gen_server_rack_open() -> Image.Image:
    c = Canvas(32, 48)
    k = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    yl = P["yellow"]
    gl = P["glass"]
    gr = P["green"]
    cw = P["coolwhite"]
    kw = P["kawara"]
    asp = P["asphalt"]

    # Ground shadow under open skids (airy open center preserved)
    c.rect(5, 45, 11, 46, asp[0])
    c.rect(21, 45, 28, 46, asp[0])
    c.hline(11, 21, 45, asp[0])

    # Overhead cable waterfall entering top ladder
    for y in range(1, 5):
        c.set(4, y, bl[4])
        c.set(5, y, bl[3])
        c.set(26, y, yl[4])
        c.set(27, y, yl[3])

    # Rear 4-post frame elements (offset higher & darker for Class C 3/4 depth)
    c.hline(8, 23, 3, st[1])
    c.hline(8, 23, 4, k[1])
    c.vline(9, 4, 41, k[1])
    c.vline(22, 4, 41, k[1])
    c.hline(8, 23, 40, st[1])
    c.hline(8, 23, 41, k[0])

    # Top horizontal ladder bar (front, y=5..6) + 3/4 side gussets
    c.hline(6, 25, 5, st[4])
    c.hline(6, 25, 6, st[2])
    c.set(7, 4, st[3])
    c.set(24, 4, st[2])

    # Front vertical punched steel U-rails (x=6..7 and x=24..25, y=5..43)
    for y in range(5, 44):
        c.set(6, y, st[3])
        c.set(7, y, st[2] if y % 2 == 0 else k[0])
        c.set(24, y, st[2] if y % 2 == 0 else k[0])
        c.set(25, y, st[1])

    # Outer vertical cable-management channels:
    # Left = bundled bright BLUE Cat6 trunk (x=3..5), Right = bundled bright YELLOW Cat6 trunk (x=26..28)
    for y in range(6, 41):
        c.set(3, y, bl[2])
        c.set(4, y, bl[4] if y % 3 != 0 else bl[5])
        c.set(5, y, bl[3])
        c.set(26, y, yl[4] if y % 3 != 0 else yl[5])
        c.set(27, y, yl[3])
        c.set(28, y, yl[2])
        # Black D-ring velcro retention fingers every 5px
        if y in (8, 13, 18, 23, 28, 33, 38):
            c.hline(3, 5, y, k[2])
            c.set(3, y, st[3])
            c.hline(26, 28, y, k[2])
            c.set(28, y, k[0])

    # --- Rack Group 1 (y=7..15): 24-Port Patch Panel + Crisp Individual Blue Cat6 Strands + Core Switch ---
    c.rect(8, 7, 23, 9, k[1])
    c.hline(8, 23, 7, cw[3])
    # Core 48-port switch y=12..15
    c.rect(8, 12, 23, 15, st[3])
    c.hline(8, 23, 12, st[4])
    c.rect(9, 13, 19, 14, k[0])
    for sx in range(9, 19, 2):
        c.set(sx, 13, gr[5])
        c.set(sx + 1, 14, bl[4])
    c.set(21, 13, gl[6])
    c.set(22, 13, gl[5])
    c.set(21, 14, gr[5])

    # Recessed dark cable trough between y=10..11 with crisp separated vertical/curved Cat6 patch cords!
    c.rect(8, 10, 23, 11, k[0])
    for px in (9, 11, 13, 15, 17):
        c.set(px, 8, bl[5])
        c.set(px, 9, bl[4])
        c.set(px, 10, bl[5])
        c.set(px, 11, bl[3])
        c.set(px, 12, bl[4])
    # 2 yellow uplink cords on right side of upper patch bay sweeping to right yellow trunk
    for yx in (20, 22):
        c.set(yx, 8, yl[5])
        c.set(yx, 9, yl[4])
        c.set(yx, 10, yl[5])
        c.set(yx, 11, yl[3])
    c.hline(5, 9, 10, bl[4])
    c.hline(22, 26, 10, yl[4])

    # --- Open Air Gap 1 (y=16..18): transparent interior + neat 1U cable comb at y=17 ---
    c.hline(8, 23, 17, k[1])
    c.hline(6, 12, 17, bl[4])
    c.hline(19, 25, 17, yl[4])

    # --- Rack Group 2 (y=19..27): PoE Patch Panel + Crisp Individual Yellow Cat6 Strands + PoE Switch ---
    c.rect(8, 19, 23, 21, k[1])
    c.hline(8, 23, 19, cw[3])
    # Dark enterprise PoE switch y=24..27
    c.rect(8, 24, 23, 27, kw[1])
    c.hline(8, 23, 24, kw[3])
    c.rect(9, 25, 20, 26, k[0])
    for sx in range(10, 20, 2):
        c.set(sx, 25, gr[5] if sx != 14 else yl[5])
        c.set(sx, 26, yl[4])
    c.set(22, 25, gr[5])

    # Crisp separated yellow Cat6 patch cords + 2 blue left cords in y=22..23
    c.rect(8, 22, 23, 23, k[0])
    for bx in (9, 11):
        c.set(bx, 20, bl[5])
        c.set(bx, 21, bl[4])
        c.set(bx, 22, bl[5])
        c.set(bx, 23, bl[3])
    for px in (14, 16, 18, 20, 22):
        c.set(px, 20, yl[5])
        c.set(px, 21, yl[4])
        c.set(px, 22, yl[5])
        c.set(px, 23, yl[3])
        c.set(px, 24, yl[4])
    c.hline(5, 9, 22, bl[4])
    c.hline(22, 26, 22, yl[4])

    # --- Open Air Gap 2 (y=28..31): transparent air showing open frame! ---

    # --- Rack Group 3 (y=32..36): 2U Fiber Distribution Shelf & Cyan Uplinks ---
    c.rect(8, 32, 23, 35, k[1])
    c.hline(8, 23, 32, st[2])
    for fx in (10, 13, 16, 19):
        c.set(fx, 33, gl[6])
        c.set(fx + 1, 33, gl[4])
        c.set(fx, 34, bl[4])
    c.set(22, 34, gr[5])
    c.hline(5, 11, 35, gl[5])
    c.hline(19, 26, 35, yl[4])

    # --- Open Air Gap 3 (y=37..41): transparent air between bolted base skids! ---

    # Protruding bolted Class C steel T-base feet (front lower & brighter than rear bar)
    for bx0, bx1 in [(4, 10), (21, 27)]:
        c.rect(bx0, 42, bx1, 43, st[4])
        c.hline(bx0, bx1, 44, st[2])
        c.hline(bx0, bx1, 45, k[0])
        c.set(bx0 + 1, 42, st[5])
        c.set(bx1 - 1, 42, st[5])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c08-soc-monitor-wall (64x48, Class B)
# Dark cyber-operations control wall mounting a sleek 3x2 grid of slim live
# network-map and server-metric displays
# ---------------------------------------------------------------------------
def gen_soc_monitor_wall() -> Image.Image:
    c = Canvas(64, 48)
    k = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    cw = P["coolwhite"]
    asp = P["asphalt"]

    # Ground shadow
    c.rect(3, 45, 62, 46, asp[0])
    c.vline(62, 40, 45, asp[0])

    # Outer vertical architectural backing wall (x=2..61, y=2..45)
    c.rect(2, 2, 61, 44, k[1])
    c.vline(2, 3, 44, k[2])
    c.vline(61, 3, 44, k[0])

    # Top 3/4 Structural Truss Header (5px flat top y=2..6 + 1px front bevel y=7 + 1px shadow y=8)
    c.rect(3, 2, 60, 6, k[3])
    c.hline(3, 60, 2, k[2])
    c.vline(3, 3, 6, k[4])
    for jx in (22, 41):
        c.vline(jx, 2, 6, k[2])
    # Top SOC status light bar embedded in header
    c.rect(25, 4, 38, 5, k[1])
    for lx in range(26, 38, 2):
        c.set(lx, 4, gl[5] if lx != 32 else gr[5])
    c.hline(3, 52, 7, k[5])
    c.hline(53, 60, 7, k[4])
    c.hline(3, 60, 8, k[0])

    # 3x2 Slim-Bezel Monitor Grid (y=9..35)
    cols = [(4, 21), (23, 40), (42, 59)]
    rows = [(10, 21), (23, 34)]
    c.rect(4, 9, 59, 35, k[0])

    for x0, x1 in cols:
        for y0, y1 in rows:
            # 1px ultra-slim OLED bezel (Class B flatscreen contract)
            c.hline(x0, x1, y0, k[2])
            c.vline(x0, y0, y1, k[2])
            c.hline(x0, x1, y1, k[0])
            c.vline(x1, y0, y1, k[0])
            c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, nv[0])

    # --- Screen (0,0) Top-Left (x=5..20, y=11..20): SIEM Intrusion Log & Firewall Matrix ---
    c.hline(5, 20, 11, bl[2])
    c.set(6, 11, gl[6])
    log_rows = [
        (13, [(6, 11, gl[5]), (13, 17, gr[4])]),
        (14, [(6, 9, cw[3]), (11, 16, gl[4]), (18, 19, gr[5])]),
        (16, [(6, 12, og[4]), (14, 19, yl[5])]),
        (17, [(6, 10, gl[5]), (12, 18, gr[4])]),
        (19, [(6, 13, cw[3]), (15, 19, tl[4])]),
    ]
    for ly, segs in log_rows:
        for sx0, sx1, col in segs:
            c.hline(sx0, sx1, ly, col)

    # --- Screen (1,0) Top-Center (x=24..39, y=11..20): Global Cyber Threat World Map ---
    c.rect(24, 11, 39, 20, gl[0])
    for gx in (28, 32, 36):
        c.vline(gx, 11, 20, gl[1])
    c.hline(24, 39, 15, gl[1])
    for px, py in [
        (25, 12), (26, 12), (26, 13), (27, 13), (26, 14),
        (27, 16), (28, 17), (28, 18), (27, 19),
        (31, 12), (32, 12), (33, 12), (34, 12), (35, 13), (36, 13), (37, 13), (38, 14),
        (32, 13), (33, 13), (34, 13), (35, 14), (36, 14),
        (32, 15), (33, 15), (33, 16), (32, 17),
        (37, 17), (38, 18),
    ]:
        c.set(px, py, gl[3])
    for ax, ay in [(27, 13), (29, 12), (30, 12), (31, 13), (34, 14), (35, 13)]:
        c.set(ax, ay, gl[6])
    c.set(26, 13, yl[5])
    c.set(36, 13, rd[4])
    c.set(36, 14, rd[5])
    c.set(33, 15, tl[5])

    # --- Screen (2,0) Top-Right (x=43..58, y=11..20): Clean Dual Telemetry Waveforms ---
    c.hline(43, 58, 11, bl[1])
    c.hline(44, 47, 11, gl[6])
    c.hline(53, 57, 11, gr[5])
    # Subtle chart grid
    for gx in (47, 51, 55):
        c.vline(gx, 12, 20, nv[1])
    heights = [2, 3, 3, 4, 5, 4, 3, 5, 6, 5, 4, 5, 6, 4, 4, 5]
    cyan_y = [14, 13, 14, 13, 12, 13, 14, 13, 12, 12, 13, 12, 12, 13, 13, 12]
    for i, hgt in enumerate(heights):
        wx = 43 + i
        top_y = 20 - hgt
        if top_y + 1 <= 20:
            c.vline(wx, top_y + 1, 20, gr[1])
        c.set(wx, top_y, gr[5])
        if cyan_y[i] < top_y - 1:
            c.set(wx, cyan_y[i], gl[5])

    # --- Screen (0,1) Bottom-Left (x=5..20, y=24..33): Crisp 4x3 Server-Pod Heatmap Matrix ---
    node_colors = [
        [gr[4], gr[5], tl[4], yl[4]],
        [gr[5], gr[4], rd[4], gr[4]],
        [gr[4], tl[5], gr[4], gr[5]],
    ]
    for r_idx, row_cols in enumerate(node_colors):
        for c_idx, ncol in enumerate(row_cols):
            nx = 6 + c_idx * 3
            ny = 25 + r_idx * 3  # 1px dark gap between every 2x2 pod!
            c.rect(nx, ny, nx + 1, ny + 1, ncol)
    # Right mini rack load meter
    c.vline(19, 25, 32, gl[1])
    c.vline(19, 27, 32, gl[6])

    # --- Screen (1,1) Bottom-Center (x=24..39, y=24..33): Network Topology Graph ---
    for lx, ly in [
        (28, 27), (29, 28), (30, 28),
        (35, 27), (34, 28), (33, 28),
        (28, 31), (29, 30), (30, 30),
        (35, 31), (34, 30), (33, 30),
        (31, 26), (31, 31),
    ]:
        c.set(lx, ly, gl[3])
    c.rect(31, 28, 32, 29, gl[6])
    for sx, sy, scol in [
        (26, 26, tl[5]), (36, 26, gr[5]),
        (26, 31, gr[5]), (36, 31, yl[4]),
        (31, 25, bl[5]), (31, 32, tl[5]),
    ]:
        c.rect(sx, sy, sx + 1, sy + 1, scol)

    # --- Screen (2,1) Bottom-Right (x=43..58, y=24..33): SLA Gauges & Alert Bars ---
    for gx, gy in [(45, 25), (46, 25), (47, 25), (44, 26), (48, 26), (44, 27), (48, 27), (44, 28), (48, 28), (45, 29), (46, 29), (47, 29)]:
        c.set(gx, gy, tl[5] if gx <= 47 else gl[2])
    for gx, gy in [(53, 25), (54, 25), (55, 25), (52, 26), (56, 26), (52, 27), (56, 27), (52, 28), (56, 28), (53, 29), (54, 29), (55, 29)]:
        c.set(gx, gy, bl[5] if gy < 28 else og[4])
    c.hline(44, 57, 31, k[2])
    c.hline(44, 54, 31, gr[4])
    c.hline(44, 57, 32, k[2])
    c.hline(44, 51, 32, gl[5])

    # Lower Class B 3/4 Media Processor Credenza Base (5px deep ledge y=36..40 + front skirt y=41..44)
    c.rect(3, 36, 60, 40, k[3])
    c.hline(3, 60, 36, k[2])
    c.vline(3, 36, 40, k[4])
    c.rect(7, 37, 8, 39, tl[5])
    c.set(7, 37, gl[6])
    c.rect(27, 37, 36, 39, k[0])
    for tx in (28, 30, 33, 35):
        c.set(tx, 38, rd[4] if tx == 28 else gl[6])
    c.rect(54, 38, 56, 39, k[1])

    c.hline(3, 50, 41, st[4])
    c.hline(51, 60, 41, k[4])
    c.rect(3, 42, 60, 44, k[1])
    for bay_x0, bay_x1 in cols:
        c.rect(bay_x0 + 1, 42, bay_x1 - 1, 43, k[2])
        c.hline(bay_x0 + 3, bay_x1 - 3, 43, k[0])
        c.set(bay_x0 + 2, 42, bl[4])
    c.hline(2, 61, 44, k[0])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c08-ops-console-desk (64x32, Class B)
# Curved-front dark technical command console desk fitted with 3 slim status
# monitors, headset, and alert button panel
# ---------------------------------------------------------------------------
def gen_ops_console_desk() -> Image.Image:
    c = Canvas(64, 32)
    k = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    cw = P["coolwhite"]
    asp = P["asphalt"]

    # Ground shadow under left/right pedestals & recessed center bay
    c.rect(4, 29, 18, 30, asp[0])
    c.rect(46, 29, 61, 30, asp[0])
    c.hline(18, 46, 28, asp[0])

    # --- 3 Slim Status Monitors (Class B: 1px ultra-slim bezels, y=2..12) ---
    # Left monitor (x=7..22, y=3..12)
    c.rect(7, 3, 22, 12, k[0])
    c.hline(7, 22, 3, k[3])
    c.vline(7, 3, 12, k[2])
    c.rect(8, 4, 21, 11, nv[0])
    for idx, bh in enumerate([3, 5, 4, 6, 5, 4]):
        bx = 9 + idx * 2
        c.vline(bx, 11 - bh, 10, gl[5] if idx % 2 == 0 else bl[4])
    c.hline(9, 14, 5, gl[6])

    # Center primary monitor (x=24..39, y=2..11)
    c.rect(24, 2, 39, 11, k[0])
    c.hline(24, 39, 2, k[4])
    c.vline(24, 2, 11, k[2])
    c.rect(25, 3, 38, 10, gl[0])
    c.hline(25, 38, 3, bl[2])
    for nx, ny, col in [(27, 5, tl[5]), (31, 5, gl[6]), (35, 5, gr[5]), (29, 8, gr[4]), (33, 8, yl[5])]:
        c.rect(nx, ny, nx + 1, ny + 1, col)
    c.hline(28, 35, 7, gl[3])

    # Right monitor (x=41..56, y=3..12)
    c.rect(41, 3, 56, 12, k[0])
    c.hline(41, 56, 3, k[3])
    c.vline(41, 3, 12, k[2])
    c.rect(42, 4, 55, 11, nv[0])
    c.hline(43, 54, 5, rd[3])
    c.set(44, 5, rd[5])
    c.rect(43, 7, 48, 10, gl[2])
    c.set(45, 8, gl[6])
    c.hline(50, 54, 7, yl[4])
    c.hline(50, 54, 9, gr[4])

    # Monitor mounting stems anchored into rear console bridge
    for mx in (14, 31, 48):
        c.rect(mx, 11, mx + 1, 13, st[3])

    # --- Deep 3/4 Technical Console Desktop (y=12..21, strictly vertical outer ends x=3..60) ---
    c.rect(4, 12, 59, 13, k[2])
    c.hline(4, 59, 12, k[4])
    c.vline(3, 13, 28, k[1])
    c.vline(60, 13, 28, k[0])

    # Main charcoal slate worktop (y=14..20 on wings, curved cockpit recess y=14..19 in center x=19..44)
    c.rect(4, 14, 59, 19, k[3])
    c.rect(4, 20, 18, 20, k[3])
    c.rect(45, 20, 59, 20, k[3])
    c.vline(4, 14, 20, k[4])

    # Brushed-steel curved cockpit front bumper edge
    c.hline(4, 17, 21, st[4])
    c.set(18, 21, st[3])
    c.hline(19, 44, 20, st[5])
    c.set(45, 21, st[3])
    c.hline(46, 59, 21, st[3])

    # Shadow under desktop overhang
    c.hline(4, 18, 22, k[0])
    c.hline(19, 44, 21, k[0])
    c.hline(45, 59, 22, k[0])

    # --- Desktop Equipment ---
    # 1. Left Wing: Tactical Alert Button Panel & Gooseneck Intercom Mic (x=6..16, y=15..19)
    c.rect(6, 15, 16, 19, k[1])
    c.hline(6, 16, 15, k[2])
    c.rect(7, 16, 10, 18, yl[3])
    c.rect(8, 16, 9, 17, rd[4])
    c.set(8, 16, rd[5])
    c.set(12, 16, gr[5])
    c.set(14, 16, yl[5])
    c.set(12, 18, gl[6])
    c.set(14, 18, og[4])
    c.set(16, 14, st[3])
    c.set(17, 13, k[0])

    # 2. Center Cockpit: Desk Mat, Backlit Mechanical Keyboard & Mouse (x=22..42, y=15..18)
    c.rect(22, 15, 42, 18, k[1])
    c.rect(24, 16, 36, 18, k[0])
    for kx in range(25, 36, 2):
        c.set(kx, 16, gl[5])
        c.set(kx, 17, cw[3])
    c.hline(27, 33, 18, gl[4])
    c.rect(39, 16, 40, 17, k[2])
    c.set(39, 16, gl[5])

    # 3. Right Wing: Crisp Over-Ear Operator Headset & Steel Tumbler (x=46..58, y=14..19)
    # Rounded over-ear comms headset resting on dark headset pad
    c.hline(48, 51, 14, k[1])
    c.hline(48, 51, 15, st[5])   # brushed steel headband arch
    c.set(47, 15, k[1])
    c.set(52, 15, k[1])
    c.rect(46, 16, 47, 18, k[0])  # left earcup
    c.set(46, 17, gl[5])
    c.rect(52, 16, 53, 18, k[0])  # right earcup
    c.set(53, 17, gl[5])
    c.hline(48, 50, 19, st[3])    # boom mic arm
    c.set(50, 19, k[0])           # mic foam tip
    # Insulated steel tumbler
    c.rect(55, 15, 57, 18, st[4])
    c.vline(55, 15, 18, st[5])
    c.hline(55, 57, 15, k[1])

    # --- Under-Desk Technical Pedestals & Recessed Modesty Panel (y=22..29) ---
    c.rect(4, 23, 17, 28, k[2])
    c.vline(4, 23, 28, k[3])
    c.vline(6, 24, 27, gl[5])
    for vy in (24, 26):
        c.hline(9, 15, vy, k[0])
    c.hline(4, 17, 29, k[0])

    c.rect(46, 23, 59, 28, k[1])
    c.vline(46, 23, 28, k[2])
    c.vline(57, 24, 27, gl[4])
    for vy in (24, 26):
        c.hline(48, 54, vy, k[0])
    c.hline(46, 59, 29, k[0])

    c.rect(18, 22, 45, 26, k[1])
    c.hline(18, 45, 22, k[0])
    c.hline(21, 42, 24, k[0])
    c.hline(18, 45, 27, k[0])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c08-ups-battery-cab (32x48, Class A)
# Industrial charcoal server-room UPS power cabinet with glowing blue LCD load
# meter and ventilation louvers
# ---------------------------------------------------------------------------
def gen_ups_battery_cab() -> Image.Image:
    c = Canvas(32, 48)
    ib = P["ibushi"]
    k = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    gl = P["glass"]
    gr = P["green"]
    yl = P["yellow"]
    rd = P["red"]
    asp = P["asphalt"]

    # Ground shadow
    c.rect(5, 45, 29, 46, asp[0])
    c.vline(29, 41, 45, asp[0])

    # Strictly vertical Class A industrial cabinet silhouette (x=3..28, y=3..45)
    c.rect(3, 3, 28, 44, ib[1])
    c.vline(3, 4, 44, ib[1])
    c.vline(28, 4, 44, k[0])
    c.hline(4, 27, 3, ib[1])

    # Top 3/4 Deck (7px deep: y=3..9) + 1px front bevel (y=10) + 1px eave shadow (y=11)
    for y in range(4, 10):
        for x in range(4, 28):
            c.set(x, y, ib[3] if x < 21 else ib[2])
    c.hline(4, 21, 4, ib[4])
    c.vline(4, 4, 9, ib[4])

    # Recessed bolted busbar access hatch on roof + hazard stripe tag
    c.rect(8, 5, 23, 8, ib[2])
    c.hline(8, 23, 5, ib[1])
    for bx, by in [(9, 6), (22, 6), (9, 8), (22, 8)]:
        c.set(bx, by, ib[5])
    for hx in range(18, 24):
        c.set(hx, 8, yl[4] if hx % 2 == 0 else k[0])

    c.hline(4, 21, 10, ib[5])
    c.hline(22, 27, 10, ib[4])
    c.hline(4, 27, 11, k[0])

    # Front Industrial Charcoal Body (y=12..43)
    c.rect(4, 12, 27, 43, ib[2])
    c.vline(4, 12, 43, ib[3])
    c.vline(27, 12, 43, ib[0])

    # --- Upper UPS Power Control Head (y=12..24) ---
    # Glowing Blue LCD Load Meter (x=6..18, y=13..20)
    c.rect(6, 13, 18, 20, k[0])
    c.hline(6, 18, 20, ib[3])
    c.rect(7, 14, 17, 19, bl[2])
    c.hline(7, 17, 14, bl[3])
    c.rect(8, 15, 10, 17, gl[6])
    c.set(9, 16, bl[2])
    c.hline(12, 16, 15, gl[5])
    c.hline(12, 16, 17, bl[1])
    c.hline(12, 15, 17, gl[6])
    c.hline(8, 15, 18, bl[4])

    # 5-segment vertical Battery Capacity Bar + Guarded Red EPO Button (x=20..25, y=14..19)
    c.vline(20, 14, 19, k[0])
    for by in range(15, 19):
        c.set(20, by, gr[5] if by <= 17 else gr[4])
    c.set(22, 14, gr[5])
    c.set(22, 19, yl[4])
    c.rect(23, 15, 25, 17, yl[3])
    c.set(24, 16, rd[4])

    # High-voltage warning badge + upper ventilation louvers (y=21..23)
    c.rect(6, 21, 8, 23, yl[4])
    c.set(7, 21, yl[5])
    c.set(7, 22, k[0])
    for ly in (21, 23):
        c.hline(10, 25, ly, k[0])
        c.hline(10, 25, ly + 1 if ly == 21 else 22, ib[3])

    # Module divider seam (y=25)
    c.hline(4, 27, 25, k[0])
    c.hline(5, 26, 26, ib[3])

    # --- Lower Dual-Bank Battery Module Doors (y=27..42) ---
    c.vline(15, 26, 42, ib[1])
    c.vline(16, 26, 42, k[0])
    c.rect(13, 33, 14, 35, k[0])
    c.set(13, 34, st[5])
    c.rect(17, 33, 18, 35, k[0])
    c.set(18, 34, st[4])

    for ly in (28, 30, 37, 39, 41):
        c.hline(6, 12, ly, k[0])
        c.hline(6, 12, ly + 1, ib[3])
        c.hline(19, 25, ly, k[0])
        c.hline(19, 25, ly + 1, ib[3])

    # Heavy pallet/forklift steel plinth (y=43..45)
    c.rect(4, 43, 27, 45, k[1])
    c.hline(4, 27, 43, ib[1])
    c.rect(6, 44, 10, 45, k[0])
    c.rect(21, 44, 25, 45, k[0])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c08-crac-cooling-unit (32x48, Class A)
# Tall light-grey data-center precision air-cooling unit with intake grille,
# temperature readout, and chilled air vent
# ---------------------------------------------------------------------------
def gen_crac_cooling_unit() -> Image.Image:
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    k = P["kuro"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    asp = P["asphalt"]

    # Ground shadow
    c.rect(5, 45, 29, 46, asp[0])
    c.vline(29, 41, 45, asp[0])

    # Strictly vertical Class A cabinet silhouette (x=3..28, y=2..45)
    c.rect(3, 2, 28, 44, cw[0])
    c.vline(28, 3, 44, st[1])

    # Top 3/4 Deck (7px deep: y=2..8) — wide solid sheet-metal perimeter framing a
    # subtle recessed top return-air louver slot so the horizontal top plane is 100% clear!
    for y in range(3, 9):
        for x in range(4, 28):
            c.set(x, y, cw[4] if x < 21 else cw[3])
    c.hline(4, 27, 2, cw[1])
    c.hline(4, 22, 3, wh[6])
    c.vline(4, 3, 8, wh[6])

    # Recessed top return-air slot (x=8..23, y=5..7)
    c.rect(8, 5, 23, 7, cw[1])
    c.hline(8, 23, 5, st[2])
    for gx in range(10, 23, 3):
        c.vline(gx, 5, 7, cw[3])

    # Crisp 1px front top-edge highlight (y=9) + 1px under-eave shadow (y=10)
    c.hline(4, 22, 9, wh[6])
    c.hline(23, 27, 9, cw[5])
    c.hline(4, 27, 10, cw[0])

    # Front Light-Grey Precision HVAC Body (y=11..43)
    for y in range(11, 44):
        for x in range(4, 28):
            c.set(x, y, cw[3] if x < 23 else cw[2])
    c.vline(4, 11, 43, cw[4])
    c.vline(27, 11, 43, cw[1])

    # --- Upper Intake Grille & Temperature Readout Section (y=11..23) ---
    c.rect(6, 13, 17, 21, cw[0])
    for gy in range(14, 21, 2):
        c.hline(7, 16, gy, st[1])
        c.hline(7, 16, gy + 1, cw[2])
    c.vline(11, 13, 21, cw[1])

    # Digital Climate & Temperature Readout Panel (x=19..25, y=13..21)
    c.rect(19, 13, 25, 21, k[1])
    c.hline(19, 25, 21, cw[4])
    c.rect(20, 14, 24, 17, gl[1])
    c.vline(21, 15, 16, gl[6])
    c.rect(23, 15, 24, 16, tl[5])
    c.set(20, 19, gr[5])
    c.set(22, 19, bl[5])
    c.set(24, 19, cw[3])

    # Horizontal seam (y=24)
    c.hline(4, 27, 24, cw[0])
    c.hline(5, 26, 25, cw[4])

    # --- Middle Blower Access Doors (y=25..33) ---
    c.vline(15, 25, 33, cw[1])
    c.vline(16, 25, 33, cw[4])
    c.set(14, 29, k[1])
    c.set(17, 29, k[1])
    c.rect(7, 27, 10, 29, bl[4])
    c.set(8, 28, gl[6])
    c.set(9, 27, wh[6])
    c.hline(20, 24, 27, cw[0])
    c.hline(20, 23, 28, wh[6])

    # --- Lower Chilled-Air Supply Discharge Vent Plenum (y=34..43) ---
    c.hline(4, 27, 34, cw[0])
    c.rect(5, 35, 26, 42, st[1])
    c.hline(5, 26, 42, cw[4])
    for vy in (36, 38, 40):
        c.hline(6, 25, vy, k[0])
        c.hline(6, 25, vy + 1, gl[5] if vy == 38 else gl[4])
    for vx in (10, 15, 21):
        c.vline(vx, 35, 41, st[2])
    c.set(8, 39, gl[6])
    c.set(18, 37, gl[6])
    c.set(23, 41, gl[6])

    # Vibration-damped dark steel base plinth (y=43..45)
    c.rect(4, 43, 27, 45, k[2])
    c.hline(4, 27, 45, k[0])
    c.set(6, 44, st[4])
    c.set(25, 44, st[3])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c08-crash-cart-it (32x32, Class C)
# Rolling metal IT crash cart carrying an open diagnostic laptop, coiled
# network cables, and tool pouch
# ---------------------------------------------------------------------------
def gen_crash_cart_it() -> Image.Image:
    c = Canvas(32, 32)
    k = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    nv = P["navy"]
    gl = P["glass"]
    gr = P["green"]
    bl = P["blue"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    asp = P["asphalt"]

    # Ground shadow under open rolling base
    c.rect(6, 29, 27, 30, asp[0])

    # --- Open Diagnostic Laptop on Top Shelf (x=8..19, y=2..11) ---
    c.rect(8, 2, 19, 7, k[1])
    c.hline(8, 19, 2, k[3])
    c.rect(9, 3, 18, 6, nv[0])
    c.hline(9, 18, 3, bl[3])
    c.hline(10, 15, 4, gr[5])
    c.hline(10, 17, 5, gl[5])
    c.hline(10, 13, 6, yl[4])
    c.set(16, 6, gr[4])

    # 3/4 Laptop keyboard base (x=8..19, y=8..11)
    c.rect(8, 8, 19, 11, k[3])
    c.rect(9, 8, 18, 9, k[0])
    for kx in range(10, 18, 2):
        c.set(kx, 8, st[4])
        c.set(kx, 9, gl[5])
    c.rect(13, 10, 14, 10, st[4])

    # Console USB-Serial adapter & cyan cable on top tray right (x=20..24, y=9..11)
    c.hline(19, 21, 9, bl[5])
    c.rect(21, 9, 23, 10, k[1])
    c.set(22, 9, gr[5])

    # --- Left Tubular Push Handle & Top Steel Cart Shelf (y=9..14) ---
    c.hline(3, 6, 9, st[5])
    c.vline(3, 9, 12, st[4])
    c.hline(3, 6, 12, st[2])

    for y in range(10, 13):
        for x in range(6, 26):
            if c.px[x, y][3] == 0:
                c.set(x, y, st[4] if y < 12 else st[5])
    c.hline(6, 25, 13, st[2])
    c.hline(6, 25, 14, k[1])

    # --- Slender Class C Open Vertical Posts (rear higher/darker, front lower/brighter) ---
    c.vline(9, 14, 25, st[1])
    c.vline(22, 14, 25, st[1])
    c.vline(6, 14, 27, st[4])
    c.vline(7, 14, 27, st[2])
    c.vline(24, 14, 27, st[3])
    c.vline(25, 14, 27, st[1])

    # --- High-Contrast Rugged Canvas IT Tool Pouch on Left Frame (x=4..9, y=13..22) ---
    c.set(5, 13, rd[4])
    c.set(5, 14, st[5])
    c.set(7, 13, yl[5])
    c.set(7, 14, st[5])
    c.set(8, 14, gl[6])
    c.rect(4, 15, 9, 22, ib[2])
    c.vline(4, 15, 21, ib[4])
    c.hline(4, 9, 15, ib[4])
    c.hline(5, 8, 18, ib[4])
    c.hline(5, 8, 19, ib[1])
    c.set(6, 19, yl[4])  # brass snap buckle
    c.hline(4, 9, 22, k[0])

    # --- Coiled Blue & Yellow Network Cables on Right J-Hook (x=25..29, y=11..19) ---
    c.hline(25, 27, 12, st[3])
    for bx, by in [(26, 13), (27, 13), (28, 14), (28, 15), (28, 16), (27, 17), (26, 17), (26, 15)]:
        c.set(bx, by, bl[4] if by < 16 else bl[3])
    c.set(27, 13, bl[5])
    for yx, yy in [(27, 14), (29, 15), (29, 16), (29, 17), (28, 18), (27, 18)]:
        c.set(yx, yy, yl[4] if yy < 18 else yl[3])
    c.set(29, 15, yl[5])

    # --- Lower Utility Shelf (y=21..25) with Test PDU & Coiled Orange Fiber ---
    c.rect(7, 21, 24, 23, st[3])
    c.hline(7, 24, 21, st[2])
    c.hline(6, 25, 24, st[4])
    c.hline(6, 25, 25, st[1])

    c.rect(10, 19, 16, 22, k[2])
    c.hline(10, 16, 19, k[3])
    c.rect(10, 21, 16, 22, k[1])
    c.set(11, 21, gr[5])
    c.set(13, 21, gl[5])

    for ox, oy in [(18, 21), (19, 20), (20, 20), (21, 20), (22, 21), (21, 22), (20, 22), (19, 22)]:
        c.set(ox, oy, og[4] if oy <= 21 else og[3])
    c.set(20, 20, og[5])

    # --- 4 Swivel Caster Wheels ---
    c.rect(9, 26, 10, 27, k[1])
    c.rect(21, 26, 22, 27, k[1])
    for cx in (6, 24):
        c.set(cx, 27, st[4])
        c.rect(cx, 28, cx + 1, 29, k[1])
        c.set(cx, 28, k[2])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c08-server-worktable (48x32, Class A)
# ESD blue-mat IT workbench holding an open PC tower chassis, spare GPU/RAM
# modules, and precision screwdrivers
# ---------------------------------------------------------------------------
def gen_server_worktable() -> Image.Image:
    c = Canvas(48, 32)
    k = P["kuro"]
    st = P["steel"]
    cr = P["cream"]
    bl = P["blue"]
    gl = P["glass"]
    gr = P["green"]
    yl = P["yellow"]
    rd = P["red"]
    cd = P["cedar"]
    cw = P["coolwhite"]
    asp = P["asphalt"]

    # Ground shadow
    c.rect(4, 29, 45, 30, asp[0])

    # --- Class A Industrial Workbench Top (y=7..16 flat 10px 3/4 surface, x=2..45) ---
    c.rect(2, 7, 45, 16, cr[4])
    c.hline(2, 45, 7, st[2])
    c.vline(2, 7, 18, st[2])
    c.vline(45, 7, 18, st[1])
    c.vline(3, 8, 16, cr[5])
    c.hline(3, 44, 8, cr[5])

    # Anti-static ESD Royal-Blue Work Mat across benchtop (x=5..34, y=8..15)
    c.rect(5, 8, 34, 15, bl[3])
    c.hline(5, 34, 8, bl[4])
    c.vline(5, 8, 15, bl[4])
    c.hline(5, 34, 15, bl[2])
    c.set(6, 14, yl[5])
    for wy in (15, 16, 17, 18, 19):
        c.set(6 + (wy % 2), wy, k[1])

    # --- 1. Open PC / Server Tower Chassis laying flat on ESD mat (x=7..20, y=4..14) ---
    # 2px 3/4 rear chassis wall thickness + side rims so the open box has real depth
    c.rect(7, 4, 20, 14, k[2])
    c.hline(7, 20, 4, k[4])
    c.hline(7, 20, 5, k[3])
    c.vline(7, 4, 13, k[4])
    c.hline(7, 20, 13, k[3])
    c.hline(7, 20, 14, k[0])
    # Open internal chassis bay (x=8..19, y=6..12)
    c.rect(8, 6, 19, 12, k[0])
    # Motherboard PCB (x=8..15, y=6..12)
    c.rect(8, 6, 15, 12, gr[1])
    c.hline(8, 15, 6, gr[2])
    # Silver CPU tower cooler / heatsink block
    c.rect(10, 7, 12, 9, st[5])
    c.set(10, 7, st[6])
    c.set(11, 8, st[3])
    # Motherboard RAM slots, PCIe bar, glowing cyan diagnostic LED
    c.vline(14, 7, 9, yl[4])
    c.hline(9, 13, 11, st[3])
    c.set(9, 10, gl[6])
    c.set(14, 11, rd[4])
    # PSU unit on right side of chassis + 24-pin red/yellow power harness
    c.rect(16, 6, 19, 9, k[2])
    c.set(17, 7, st[3])
    c.set(16, 10, yl[4])
    c.set(17, 11, rd[4])
    c.set(15, 10, yl[5])

    # --- 2. Spare Dual-Fan GPU & Green DDR5 RAM Modules (x=22..33, y=8..14) ---
    c.vline(22, 8, 11, st[5])
    c.rect(23, 8, 29, 10, k[1])
    c.hline(23, 29, 8, k[2])
    c.rect(24, 9, 25, 10, k[0])
    c.set(24, 9, st[3])
    c.rect(27, 9, 28, 10, k[0])
    c.set(27, 9, st[3])
    c.hline(24, 28, 11, yl[4])

    c.rect(31, 9, 33, 11, st[3])
    c.set(31, 9, gl[5])

    for ry in (12, 14):
        c.hline(23, 30, ry, gr[4])
        for icx in (24, 26, 28, 29):
            c.set(icx, ry, k[0])
    c.hline(24, 29, 13, yl[5])

    # --- 3. Magnetic Screw Tray & Precision Screwdrivers (x=36..43, y=8..15) ---
    c.rect(36, 8, 40, 10, st[4])
    c.hline(36, 40, 8, st[6])
    c.rect(37, 9, 39, 9, st[2])
    c.set(38, 9, yl[4])
    drivers = [(36, rd[4], rd[5]), (39, yl[4], yl[5]), (42, gl[5], gl[6])]
    for dx, hcol, hhi in drivers:
        c.vline(dx, 11, 12, st[5])
        c.vline(dx, 13, 15, hcol)
        c.set(dx, 13, hhi)

    # --- Front Steel Bench Apron + Benchtop Power Strip + 1px Eave Shadow (y=17..19) ---
    c.hline(3, 44, 16, cr[3])
    c.rect(3, 17, 44, 18, st[2])
    c.hline(3, 44, 17, st[4])
    c.rect(11, 17, 27, 18, cw[4])
    c.set(12, 18, rd[4])
    for ox in range(15, 27, 3):
        c.set(ox, 18, k[0])
    c.hline(3, 44, 19, k[0])

    # --- Heavy Steel Workbench Legs & Lower Storage Shelf (y=19..29) ---
    for lx in (4, 41):
        c.rect(lx, 19, lx + 2, 29, st[2])
        c.vline(lx, 20, 28, st[3])
        c.vline(lx + 2, 20, 28, k[1])
        c.hline(lx, lx + 2, 29, k[0])

    c.rect(7, 25, 40, 26, st[2])
    c.hline(7, 40, 27, k[1])

    for bx in (9, 17):
        c.rect(bx, 22, bx + 5, 25, bl[3])
        c.hline(bx, bx + 5, 22, bl[4])
        c.rect(bx + 1, 23, bx + 4, 24, cw[5])

    c.rect(27, 21, 37, 25, cd[4])
    c.hline(27, 37, 21, cd[5])
    c.vline(37, 21, 25, cd[2])
    c.rect(29, 23, 32, 24, cw[5])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c08-cable-spool-rack (32x32, Class C)
# Metal IT workshop reel stand holding bright cyan, yellow, and orange
# network/fiber cable spools
# ---------------------------------------------------------------------------
def gen_cable_spool_rack() -> Image.Image:
    c = Canvas(32, 32)
    k = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    yl = P["yellow"]
    og = P["orange"]
    bl = P["blue"]
    cw = P["coolwhite"]
    asp = P["asphalt"]

    # Ground shadow under open steel frame skids
    c.rect(4, 29, 10, 30, asp[0])
    c.rect(22, 29, 29, 30, asp[0])
    c.hline(10, 22, 29, asp[0])

    # Rear frame legs (Class C 3/4 depth offset: slightly higher & darker)
    c.vline(7, 5, 26, st[1])
    c.vline(24, 5, 26, st[1])
    c.hline(7, 24, 26, k[1])

    # Top tubular handle bar (y=3..4)
    c.hline(5, 26, 3, st[4])
    c.hline(5, 26, 4, st[2])

    # Rounded 3/4 cylindrical cable spool: tall circular end-flanges (y0..y0+8)
    # extending 1px above & below the rounded wound cable drum (y0+1..y0+7)!
    def draw_spool(x0: int, y0: int, ramp: list[tuple[int, int, int, int]], alt_hi: tuple[int, int, int, int]) -> None:
        # Left flange (x0..x0+1) & Right flange (x0+7..x0+8) with rounded top/bottom silhouette
        c.vline(x0, y0 + 1, y0 + 7, k[3])
        c.vline(x0 + 1, y0, y0 + 8, k[2])
        c.set(x0 + 1, y0, k[4])
        c.set(x0 + 1, y0 + 8, k[0])

        c.vline(x0 + 7, y0, y0 + 8, k[2])
        c.set(x0 + 7, y0, k[3])
        c.set(x0 + 7, y0 + 8, k[0])
        c.vline(x0 + 8, y0 + 1, y0 + 7, k[0])

        # Wound cylindrical cable core (x0+2 .. x0+6, y0+1 .. y0+7)
        for dx in range(x0 + 2, x0 + 7):
            odd = (dx - x0) % 2 == 1
            c.set(dx, y0 + 1, ramp[4] if odd else ramp[3])
            c.set(dx, y0 + 2, alt_hi if odd else ramp[5])
            c.set(dx, y0 + 3, ramp[5] if odd else ramp[4])
            c.set(dx, y0 + 4, ramp[4])
            c.set(dx, y0 + 5, ramp[3] if odd else ramp[4])
            c.set(dx, y0 + 6, ramp[2])
            c.set(dx, y0 + 7, ramp[1])

    # Axles across frame
    c.hline(6, 25, 9, st[4])
    c.hline(6, 25, 20, st[4])

    # Upper Row Spools (y=5..13): Cyan Fiber/Cat6A + Yellow Cat6
    draw_spool(7, 5, gl, tl[5])
    draw_spool(16, 5, yl, yl[5])

    # Middle feeder guide bar with cable eyelets (y=15)
    c.hline(6, 25, 15, st[3])
    for ex in (10, 13, 19, 22):
        c.set(ex, 15, cw[5])

    # Lower Row Spools (y=16..24): Orange Fiber-Optic + Royal Blue Cat6
    draw_spool(7, 16, og, og[5])
    draw_spool(16, 16, bl, bl[5])

    # Loose cable pull-tails emerging through guide rings
    c.set(11, 14, gl[6])
    c.set(20, 14, yl[5])
    c.set(11, 25, og[4])
    c.set(10, 26, og[5])
    c.set(20, 25, bl[4])

    # Front upright tubular posts (x=4..5 and x=26..27, y=4..28)
    for lx, hi, sh in [(4, st[4], st[2]), (26, st[3], st[1])]:
        c.vline(lx, 4, 28, hi)
        c.vline(lx + 1, 4, 28, sh)
        c.set(lx, 9, cw[5])
        c.set(lx, 20, cw[5])

    # Front bolted steel skid feet (y=28..29)
    for fx0, fx1 in [(3, 8), (23, 28)]:
        c.hline(fx0, fx1, 28, st[4])
        c.hline(fx0, fx1, 29, k[1])
        c.set(fx0, 28, k[2])
        c.set(fx1, 28, k[2])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c08-biometric-door-pd (16x32, Class B)
# Wall-mounted high-security server-room biometric keypad & cyan optical
# scanner panel beside emergency break-glass
# ---------------------------------------------------------------------------
def gen_biometric_door_pd() -> Image.Image:
    c = Canvas(16, 32)
    k = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    cw = P["coolwhite"]
    wh = P["white"]
    asp = P["asphalt"]

    # Brushed steel mounting backplate behind coupled wall security fixtures
    c.rect(2, 9, 14, 23, st[1])
    c.hline(2, 14, 9, st[3])

    # Vertical armored steel wall conduit pipe (top & bottom) + junction base
    c.vline(4, 2, 4, st[4])
    c.vline(5, 2, 4, st[2])
    c.vline(4, 25, 28, st[4])
    c.vline(5, 25, 28, st[2])
    c.rect(3, 27, 6, 29, st[2])
    c.hline(3, 6, 27, st[4])
    c.hline(3, 7, 30, asp[0])

    # Horizontal conduit coupling biometric panel to break-glass box
    c.hline(9, 10, 16, st[4])
    c.hline(9, 10, 17, st[1])

    # --- Left Unit: Biometric Keypad & Cyan Optical Scanner (x=1..9, y=4..25) ---
    c.hline(1, 9, 4, k[3])
    c.hline(1, 9, 5, k[4])
    c.hline(1, 8, 6, st[4])
    c.set(9, 6, k[3])

    c.rect(1, 7, 9, 25, k[1])
    c.vline(1, 7, 24, k[3])
    c.vline(9, 7, 25, k[0])
    c.hline(1, 9, 25, k[0])

    # Top status LEDs (green READY + cyan LINK)
    c.set(3, 7, gr[5])
    c.set(4, 7, gr[4])
    c.set(7, 7, gl[6])

    # Glowing Cyan Optical Iris/Fingerprint Scanner Window (x=2..8, y=8..14)
    c.rect(2, 8, 8, 14, gl[0])
    c.rect(3, 9, 7, 13, gl[2])
    c.hline(3, 7, 11, gl[6])
    c.set(5, 9, gl[5])
    c.set(4, 10, tl[5])
    c.set(5, 10, wh[6])
    c.set(6, 10, tl[5])
    c.set(4, 12, gl[5])
    c.set(5, 12, tl[5])
    c.set(6, 12, gl[5])
    c.set(3, 9, wh[6])

    # Illuminated 3x4 Security Keypad Matrix (x=2..8, y=16..23)
    c.rect(2, 16, 8, 23, k[0])
    for ky in (16, 18, 20):
        for kx in (3, 5, 7):
            c.set(kx, ky, cw[4] if (kx + ky) % 4 != 0 else gl[5])
    c.set(3, 22, rd[4])
    c.set(5, 22, cw[4])
    c.set(7, 22, gr[5])
    c.hline(3, 7, 24, k[3])

    # --- Right Unit: Red Emergency Break-Glass Box (x=10..14, y=11..21) ---
    c.hline(10, 14, 11, rd[3])
    c.hline(10, 14, 12, rd[5])
    c.rect(10, 13, 14, 21, rd[3])
    c.vline(14, 12, 21, rd[1])
    c.hline(10, 14, 21, rd[0])
    # Crisp white/glass break-plate (x=11..13, y=14..19) with diagonal crack/arrow cue
    c.rect(11, 14, 13, 19, cw[5])
    c.set(11, 14, wh[6])
    c.set(12, 15, wh[6])
    c.set(13, 16, cw[3])
    c.set(12, 17, rd[4])  # red strike target dot
    c.set(11, 19, cw[3])
    # Drop shadow under wall units
    c.hline(2, 9, 26, asp[0])
    c.hline(10, 14, 22, asp[0])

    return c.img


SPRITES = [
    ("mo2k-c08-server-rack-42u", (2, 3), "A", gen_server_rack_42u),
    ("mo2k-c08-server-rack-open", (2, 3), "C", gen_server_rack_open),
    ("mo2k-c08-soc-monitor-wall", (4, 3), "B", gen_soc_monitor_wall),
    ("mo2k-c08-ops-console-desk", (4, 2), "B", gen_ops_console_desk),
    ("mo2k-c08-ups-battery-cab", (2, 3), "A", gen_ups_battery_cab),
    ("mo2k-c08-crac-cooling-unit", (2, 3), "A", gen_crac_cooling_unit),
    ("mo2k-c08-crash-cart-it", (2, 2), "C", gen_crash_cart_it),
    ("mo2k-c08-server-worktable", (3, 2), "A", gen_server_worktable),
    ("mo2k-c08-cable-spool-rack", (2, 2), "C", gen_cable_spool_rack),
    ("mo2k-c08-biometric-door-pd", (1, 2), "B", gen_biometric_door_pd),
]


def build_preview_4x(rendered: list[tuple[str, tuple[int, int], str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 332
    cell_h = 282
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 36, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 | c08_b06 (IDC / Server Room / SOC - 10 Sprites) | 4x QA Contact Sheet (fable-city locked)",
        fill=(230, 236, 245, 255),
        font=font,
    )

    for idx, (sid, (tw, th), fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        # Card background
        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6], fill=(38, 41, 56, 255), outline=(72, 78, 102, 255))

        # 4x sprite stage placed cleanly below top label & 1x inset band
        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        sx = cx + 16 + (236 - up.width) // 2
        sy = cy + 46 + (200 - up.height) // 2

        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (52, 56, 74, 255) if ((bx // 8 + by // 8) % 2 == 0) else (44, 48, 64, 255)
                draw.rectangle([sx + bx, sy + by, sx + min(up.width, bx + 8) - 1, sy + min(up.height, by + 8) - 1], fill=chk)

        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, up.width + 1, 64):
            draw.line([(sx + gx, sy), (sx + gx, sy + up.height)], fill=(82, 90, 118, 255))
        for gy in range(0, up.height + 1, 64):
            draw.line([(sx, sy + gy), (sx + up.width, sy + gy)], fill=(82, 90, 118, 255))

        sheet.alpha_composite(up, (sx, sy))

        # Dedicated right-hand 1x actual-size inset column (never overlaps 4x stage!)
        ix = cx + cell_w - img.width - 14
        iy = cy + 46
        draw.rectangle([ix - 3, iy - 3, ix + img.width + 2, iy + img.height + 2], fill=(48, 52, 68, 255), outline=(92, 98, 124, 255))
        sheet.alpha_composite(img, (ix, iy))
        draw.text((ix - 2, iy + img.height + 6), "1x", fill=(164, 172, 194, 255), font=font)

        short_id = sid.replace("mo2k-c08-", "")
        draw.text((cx + 12, cy + 12), f"{idx+1}. {short_id}", fill=(240, 244, 252, 255), font=font)
        badge_col = {"A": (104, 188, 116, 255), "B": (108, 152, 204, 255), "C": (232, 164, 72, 255)}[fclass]
        draw.text((cx + 12, cy + cell_h - 24), f"{tw}x{th} ({img.width}x{img.height}px)  Class {fclass}", fill=badge_col, font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, tuple[int, int], str, Image.Image]] = []
    for sid, dims, fclass, fn in SPRITES:
        img = fn()
        expected = (dims[0] * 16, dims[1] * 16)
        assert img.size == expected, f"{sid}: size {img.size} != {expected}"
        assert_valid(img, sid)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, dims, fclass, img))
        print(f"OK {sid}.png ({img.width}x{img.height}, Class {fclass})")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
