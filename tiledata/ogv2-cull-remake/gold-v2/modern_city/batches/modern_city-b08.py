#!/usr/bin/env python3
"""Bespoke gold-standard object-gen-v2 pixel art generator for modern_city-b08.

Palette: harness/object-gen-v2/palettes/hunter-gate.json (locked, pv=0, av=0, pure_black=0).
Each of the 10 items is individually sculpted in 3/4 top-down orthographic projection
with zero shared box templates.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b08_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    """Thin pixel canvas wrapper (primitive pixel plots only, no box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa = max(0, x0)
            xb = min(self.w - 1, x1)
            for x in range(xa, xb + 1):
                self.pix[x, y] = c

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya = max(0, y0)
            yb = min(self.h - 1, y1)
            for y in range(ya, yb + 1):
                self.pix[x, y] = c

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.pix[x, y] = c

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mc-in-opus-arcade-racing-cabinet (32x48)
#    빨간 핸들과 도로 화면의 레이싱 오락기, 앞 버킷 시트.
# ---------------------------------------------------------------------------
def draw_arcade_racing_cabinet(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    red = R["red"]
    orange = R["orange"]
    white = R["white"]
    blue = R["blue"]
    green = R["green"]
    asphalt = R["asphalt"]
    glass = R["glass"]

    # Ground contact shadow under cabinet, skid rail, and bucket seat
    c.fill(6, 26, 26, 29, ink[0])
    c.fill(9, 29, 23, 44, ink[0])
    c.fill(7, 43, 25, 46, ink[0])
    c.hspan(8, 24, 47, ink[0])

    # Connecting diamond-plate floor skid platform (pinched waist between cab & seat)
    c.fill(9, 26, 22, 42, kuro[1])
    c.vspan(9, 26, 42, kuro[0])
    c.vspan(22, 26, 42, kuro[0])
    for y in range(28, 41, 2):
        for x in range(11, 21, 3):
            c.set(x, y, steel[2])
            c.set(x + 1, y + 1, kuro[2])
    # Chrome side rail runners
    c.vspan(10, 27, 41, steel[3])
    c.vspan(21, 27, 41, steel[2])

    # --- North: Arcade Cabinet Body & Marquee Canopy (y=1..27) ---
    # 3/4 Top Marquee Roof Plane (5px deep: y=1..5)
    c.hspan(6, 25, 1, red[0])
    c.fill(5, 2, 26, 5, red[3])
    c.hspan(6, 24, 2, red[4])
    c.hspan(6, 18, 3, red[5])
    # Brushed steel side roof ribs
    c.fill(5, 2, 6, 5, steel[4])
    c.fill(25, 2, 26, 5, steel[2])
    c.vspan(4, 2, 9, kuro[0])
    c.vspan(27, 2, 9, kuro[0])
    # Front edge of marquee roof
    c.hspan(5, 26, 6, red[5])

    # Glowing "RACING" Marquee Sign Banner (y=7..9)
    c.fill(5, 7, 26, 9, red[1])
    c.fill(7, 7, 24, 9, orange[3])
    c.hspan(8, 23, 8, orange[5])
    # Checkered flag & racing stripes on marquee
    for dx in (8, 10, 21, 23):
        c.set(dx, 7, white[6])
        c.set(dx + 1, 8, ink[0])
        c.set(dx, 9, white[5])
    c.hspan(13, 18, 7, red[3])
    c.hspan(12, 19, 8, white[6])
    c.hspan(14, 17, 9, red[2])
    c.hspan(5, 26, 10, kuro[0])

    # Sculpted Side Wings & Speaker Pods (x=4..7 and x=24..27, y=10..26)
    c.fill(4, 11, 7, 25, red[2])
    c.vspan(4, 11, 25, red[0])
    c.vspan(5, 11, 23, red[4])
    c.vspan(6, 12, 24, red[3])
    c.fill(24, 11, 27, 25, red[1])
    c.vspan(25, 11, 23, red[2])
    c.vspan(27, 11, 25, red[0])
    # White/yellow racing decal stripes on side wings
    c.vspan(5, 14, 18, white[5])
    c.vspan(25, 14, 18, white[3])
    # Stereo speaker grilles flanking monitor (y=12..15)
    c.fill(6, 12, 7, 15, kuro[1])
    c.fill(24, 12, 25, 15, kuro[1])
    c.set(6, 13, steel[3])
    c.set(24, 13, steel[2])

    # Recessed Monitor Bezel & Racing Track Screen (x=7..24, y=11..19)
    c.fill(7, 11, 24, 19, kuro[1])
    # Screen viewport (x=8..23, y=11..18)
    # Sky + clouds + distant mountains
    c.fill(8, 11, 23, 12, blue[4])
    c.hspan(8, 23, 13, blue[5])
    c.hspan(10, 12, 11, white[6])
    c.hspan(19, 21, 12, white[5])
    # Green trackside turf
    c.fill(8, 14, 23, 18, green[3])
    c.hspan(8, 23, 14, green[4])
    # Perspective road widening from horizon (x=14..17 at y=14) to bottom (x=9..22 at y=18)
    road_spans = [(14, 14, 17), (15, 13, 18), (16, 11, 20), (17, 10, 21), (18, 9, 22)]
    for ry, rx0, rx1 in road_spans:
        c.hspan(rx0, rx1, ry, asphalt[3] if ry % 2 == 0 else asphalt[4])
        # Red/white rumble curbs
        kerb = red[3] if ry % 2 == 0 else white[6]
        c.set(rx0, ry, kerb)
        c.set(rx1, ry, kerb)
    # Center dashed line & player racecar sprite on screen
    c.set(15, 15, white[6])
    c.set(15, 18, white[6])
    c.fill(14, 16, 17, 17, red[4])
    c.hspan(15, 16, 16, orange[5])
    # Screen glass reflection glint
    c.set(9, 11, glass[6])
    c.set(10, 11, white[6])
    c.set(9, 12, glass[6])

    # --- Angled 3/4 Dashboard Deck, Red Steering Wheel & Shifter (y=19..26) ---
    c.fill(6, 20, 25, 24, kuro[3])
    c.hspan(6, 25, 20, kuro[5])
    c.hspan(7, 20, 21, kuro[4])
    c.hspan(6, 25, 25, kuro[1])
    # Tachometer cluster behind wheel
    c.hspan(11, 16, 20, kuro[1])
    c.set(12, 20, green[4])
    c.set(14, 20, orange[4])
    c.set(15, 20, red[4])

    # Prominent Round RED Steering Wheel (center-left x=10..16, y=19..25) with crisp dark contour
    for ox in range(10, 17):
        for oy in range(19, 26):
            if (ox - 13) ** 2 + (oy - 22) ** 2 <= 13:
                c.set(ox, oy, kuro[0])
    wheel_pts = [
        (12, 20, red[5]), (13, 20, red[5]), (14, 20, red[4]),
        (11, 21, red[5]), (15, 21, red[3]),
        (10, 22, red[4]), (16, 22, red[3]),
        (10, 23, red[3]), (16, 23, red[2]),
        (11, 24, red[3]), (15, 24, red[1]),
        (12, 25, red[2]), (13, 25, red[3]), (14, 25, red[2]),
    ]
    # Dark steering column & 3-spoke hub
    c.fill(12, 22, 14, 23, kuro[1])
    c.set(13, 22, steel[5])
    c.set(11, 22, kuro[3])
    c.set(15, 22, kuro[3])
    c.set(13, 24, kuro[2])
    for wx, wy, wc in wheel_pts:
        c.set(wx, wy, wc)

    # Gear Shifter Gate & Red Ball Knob on right (x=19..23, y=21..24)
    c.fill(19, 22, 22, 24, kuro[1])
    c.set(20, 23, steel[4])
    c.set(20, 22, steel[5])
    c.set(20, 21, red[4])
    c.set(21, 21, red[3])
    # Start / View change arcade buttons
    c.set(8, 22, orange[5])
    c.set(23, 22, blue[4])

    # Lower Cabinet Front, Coin Mech & Chrome Gas/Brake Pedals (y=25..29)
    c.fill(7, 25, 24, 28, kuro[1])
    # Coin door on right lower cabinet
    c.fill(19, 25, 22, 28, kuro[2])
    c.set(20, 26, red[4])
    # Footwell & metallic pedals
    c.fill(11, 26, 17, 28, kuro[0])
    c.fill(12, 26, 13, 28, steel[4])
    c.fill(15, 26, 16, 28, steel[3])

    # --- South: Sculpted Racing Bucket Seat (facing North, viewed 3/4 from rear-top) ---
    # Seat cushion extending North under player thighs (y=31..35, x=9..22)
    c.fill(9, 31, 22, 35, kuro[2])
    c.hspan(10, 21, 31, kuro[4])
    c.fill(9, 32, 10, 35, red[3])
    c.fill(21, 32, 22, 35, red[2])

    # Flared Shoulder Bolsters (x=6..25, y=33..38) + High Racing Backrest Shell (y=30..43)
    # Headrest 3/4 top rim (y=29..32, x=11..20 -> 4px thick top plane!)
    c.hspan(11, 20, 29, red[0])
    c.fill(10, 30, 21, 32, red[4])
    c.hspan(11, 19, 30, red[5])
    c.fill(14, 30, 17, 32, white[5])
    c.hspan(14, 17, 30, white[6])

    # Dual racing harness slots at y=33..34
    c.fill(8, 33, 23, 34, red[3])
    c.fill(11, 33, 13, 34, kuro[0])
    c.fill(18, 33, 20, 34, kuro[0])
    c.fill(14, 33, 17, 34, red[4])

    # Wide winged shoulder bolsters (x=6..25, y=34..38) tapering to bucket waist (x=8..23, y=39..43)
    c.fill(6, 34, 25, 38, red[2])
    c.vspan(6, 34, 38, red[0])
    c.vspan(25, 34, 38, red[0])
    c.fill(7, 34, 9, 38, red[4])
    c.fill(22, 35, 24, 38, red[1])

    c.fill(8, 39, 23, 43, red[2])
    c.vspan(8, 39, 43, red[0])
    c.vspan(23, 39, 43, red[0])
    c.fill(9, 39, 11, 42, red[3])
    c.fill(20, 39, 22, 42, red[1])

    # Center white racing stripe + dark molded rib down the back of the bucket shell
    c.fill(14, 35, 17, 42, kuro[2])
    c.vspan(15, 35, 42, white[5])
    c.vspan(16, 35, 42, white[3])
    c.hspan(9, 22, 43, red[0])

    # Heavy steel seat pedestal & adjustment rails at base (y=44..45)
    c.fill(9, 44, 22, 45, steel[2])
    c.hspan(10, 18, 44, steel[4])
    c.hspan(9, 22, 46, ink[0])

    return c


# ---------------------------------------------------------------------------
# 2. mc-in-opus-manga-booth (32x48)
#    칸막이 안 리클라이너와 PC.
# ---------------------------------------------------------------------------
def draw_manga_booth(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    darkwood = R["darkwood"]
    wood = R["wood"]
    navy = R["navy"]
    cream = R["cream"]
    glass = R["glass"]
    blue = R["blue"]
    red = R["red"]
    orange = R["orange"]
    green = R["green"]
    pink = R["pink"]
    white = R["white"]
    teal = R["teal"]

    # Outer grounded contact shadow (L-shaped partition + entryway mat)
    c.fill(2, 44, 29, 46, ink[0])
    c.vspan(30, 5, 25, ink[0])

    # Cozy dark-wood & woven carpet booth floor (x=5..28, y=15..44)
    c.fill(5, 16, 28, 44, darkwood[2])
    for fy in range(17, 44, 3):
        c.hspan(6, 27, fy, darkwood[3])
    for fx in range(7, 27, 5):
        c.vspan(fx, 16, 43, wood[1])
    # Threshold trim strip at front-right entryway (x=24..28, y=26..44)
    c.vspan(28, 25, 44, cedar[2])
    c.hspan(5, 28, 44, darkwood[1])

    # --- North Partition Wall (x=2..29, y=1..17) with 4px 3/4 Top Plane ---
    c.hspan(2, 29, 1, darkwood[1])
    c.fill(2, 2, 29, 5, cedar[4])
    c.hspan(3, 28, 2, cedar[5])
    c.hspan(3, 28, 5, steel[4])  # aluminum partition cap rail
    # North Partition Front Wall Face (y=6..16)
    c.fill(6, 6, 26, 16, floorwood[2])
    for wx in (11, 17, 22):
        c.vspan(wx, 6, 15, floorwood[1])
    c.hspan(6, 26, 6, floorwood[1])

    # Upper Manga Shelf mounted on North wall (x=7..19, y=7..11)
    c.fill(7, 7, 19, 10, darkwood[1])
    # Colorful row of vertical manga book spines!
    spines = [
        (8, red[3], white[5]),
        (9, red[4], orange[5]),
        (10, blue[4], white[6]),
        (11, orange[4], white[5]),
        (12, green[4], white[6]),
        (13, pink[3], white[5]),
        (14, white[5], red[3]),
        (15, teal[4], white[6]),
        (16, orange[5], red[3]),
        (17, navy[4], white[5]),
        (18, red[3], white[6]),
    ]
    for sx, sc1, sc2 in spines:
        c.vspan(sx, 7, 10, sc1)
        c.set(sx, 8, sc2)
    c.hspan(7, 19, 11, cedar[4])  # shelf ledge

    # Booth Number Plaque "04" + Cozy Warm Reading Sconce on right of back wall (x=21..25, y=7..11)
    c.fill(21, 7, 25, 10, darkwood[1])
    c.set(22, 8, orange[5])
    c.set(22, 9, orange[4])
    c.set(24, 8, orange[5])
    c.set(24, 9, orange[5])

    # --- East Short Partition Wing (x=26..29, y=2..24) leaving open doorway y=25..44 ---
    c.fill(26, 2, 29, 19, cedar[4])
    c.vspan(26, 6, 24, darkwood[1])
    c.vspan(29, 2, 24, darkwood[1])
    c.hspan(26, 29, 19, steel[4])
    c.fill(26, 20, 29, 24, floorwood[2])
    c.vspan(27, 20, 23, floorwood[3])
    c.hspan(26, 29, 24, darkwood[1])

    # Pair of cozy guest slippers parked neatly at the right entrance (x=24..27, y=31..35)
    c.fill(25, 31, 27, 32, teal[3])
    c.set(25, 31, teal[5])
    c.fill(25, 34, 27, 35, teal[3])
    c.set(25, 34, teal[5])

    # --- Computer Desk inside North of Booth (x=6..25, y=15..24) ---
    # 6px deep 3/4 wooden desk surface (y=15..20) + 2px front edge + under-desk knee shadow
    c.fill(6, 15, 25, 20, cedar[4])
    c.hspan(6, 24, 15, cedar[3])
    c.hspan(7, 23, 16, cedar[5])
    c.hspan(6, 25, 21, floorwood[3])
    c.hspan(6, 25, 22, darkwood[1])
    c.fill(7, 23, 24, 24, ink[0])  # deep under-desk legroom shadow
    # PC Tower tucked under right side of desk (x=21..24, y=22..26)
    c.fill(21, 22, 24, 26, kuro[2])
    c.vspan(22, 23, 25, kuro[1])
    c.set(22, 23, teal[5])  # glowing power LED

    # Sleek Widescreen PC Monitor on Desk (Class B: 2px slim top bezel + glowing comic/web screen)
    c.fill(10, 10, 20, 16, kuro[1])
    c.hspan(10, 20, 10, kuro[4])  # slim top bezel
    # Screen content: split comic page (white panels) + dark taskbar
    c.fill(11, 11, 19, 15, glass[4])
    c.fill(12, 11, 15, 14, white[6])
    c.set(13, 12, kuro[2])
    c.set(14, 13, red[3])
    c.fill(16, 11, 18, 14, white[5])
    c.set(17, 12, blue[4])
    c.hspan(11, 19, 15, blue[3])
    # Monitor stand neck & base
    c.fill(14, 16, 16, 17, kuro[2])
    c.hspan(13, 17, 17, kuro[3])

    # Black mechanical keyboard + mouse + iced drink cup + stacked manga on desk
    c.fill(11, 18, 17, 19, kuro[1])
    for kx in range(12, 17, 2):
        c.set(kx, 18, kuro[4])
        c.set(kx, 19, kuro[3])
    c.set(19, 19, kuro[2])  # mouse
    # Iced melon/orange drink cup with dome lid & straw (x=22..23, y=16..19)
    c.set(23, 15, red[4])   # straw
    c.hspan(22, 23, 16, white[6])
    c.fill(22, 17, 23, 19, orange[4])
    c.set(22, 17, orange[5])
    # Open manga volume on left of desk (x=7..9, y=17..19)
    c.fill(7, 17, 9, 19, white[5])
    c.vspan(8, 17, 19, cream[2])

    # --- Plush Reclining Armchair facing North toward PC (x=8..22, y=24..43) ---
    # Extended legrest/ottoman cushion (y=24..27, x=11..19)
    c.fill(11, 24, 19, 27, navy[3])
    c.hspan(12, 18, 24, navy[4])
    c.hspan(11, 19, 27, navy[1])

    # Deep cushioned seat pan (y=28..34, x=10..20) + folded cream throw blanket!
    c.fill(10, 28, 20, 34, navy[3])
    c.hspan(11, 19, 28, navy[4])
    # Cozy folded cream blanket/cushion draped on recliner seat
    c.fill(12, 29, 18, 32, cream[4])
    c.hspan(13, 17, 29, cream[6])
    c.set(17, 32, cream[2])

    # Plush padded left & right armrests (x=8..10 and x=20..22, y=28..37)
    c.fill(8, 28, 10, 37, navy[2])
    c.vspan(8, 28, 37, navy[0])
    c.vspan(9, 28, 35, navy[4])
    c.fill(20, 28, 22, 37, navy[2])
    c.vspan(21, 28, 35, navy[3])
    c.vspan(22, 28, 37, navy[0])

    # Reclined high padded backrest & headrest (viewed 3/4 from behind-above, y=33..41)
    c.hspan(10, 20, 33, navy[0])
    c.fill(9, 34, 21, 38, navy[4])
    c.hspan(10, 19, 34, navy[5])  # thick 3/4 top pillow plane of reclined headrest!
    c.hspan(10, 20, 36, navy[3])
    c.fill(9, 39, 21, 41, navy[2])
    c.vspan(9, 34, 41, navy[0])
    c.vspan(21, 34, 41, navy[0])
    c.hspan(9, 21, 41, navy[0])
    # Round swivel pedestal base & shadow (y=42..43)
    c.hspan(11, 19, 42, steel[3])
    c.hspan(12, 17, 42, steel[4])
    c.hspan(10, 20, 43, ink[0])

    # --- West Partition Wall (x=2..5, y=2..43) continuous 3/4 wooden wall + front end face ---
    c.fill(2, 2, 5, 36, cedar[4])
    c.vspan(2, 2, 43, darkwood[1])
    c.vspan(3, 3, 35, cedar[5])
    c.vspan(5, 5, 43, darkwood[1])
    c.hspan(3, 4, 36, steel[4])  # clean front cap trim of West partition wall
    c.fill(3, 37, 4, 42, floorwood[3])
    c.vspan(4, 37, 42, floorwood[2])
    c.hspan(2, 5, 43, darkwood[1])

    return c


# ---------------------------------------------------------------------------
# 3. mc-in-opus-park-stall-lines (32x48, kind="flat", place="ground")
#    흰 구획선·차막이·번호.
# ---------------------------------------------------------------------------
def draw_park_stall_lines(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 48)
    tarmac = R["tarmac"]
    asphalt = R["asphalt"]
    coolwhite = R["coolwhite"]
    kuro = R["kuro"]
    orange = R["orange"]
    steel = R["steel"]

    edge = tarmac[0]      # subtle dark asphalt border so paint reads on any lot floor
    paint_hi = coolwhite[4]
    paint_mid = coolwhite[3]
    paint_wear = coolwhite[2]

    # Top Horizontal Closing Line of Parking Stall (x=2..29, y=2..5)
    c.hspan(2, 29, 2, edge)
    c.hspan(3, 28, 3, paint_hi)
    c.hspan(3, 28, 4, paint_mid)
    c.hspan(5, 26, 5, edge)

    # Left Vertical Stall Line (x=2..4, y=3..44) with entrance T-foot
    c.vspan(1, 3, 44, edge)
    c.vspan(2, 3, 44, paint_hi)
    c.vspan(3, 3, 44, paint_mid)
    c.vspan(4, 5, 42, edge)
    # Bottom-left corner L-tick (x=2..6, y=43..44)
    c.hspan(4, 6, 42, edge)
    c.hspan(2, 6, 43, paint_hi)
    c.hspan(2, 6, 44, paint_mid)
    c.vspan(7, 43, 44, edge)
    c.hspan(2, 6, 45, edge)

    # Right Vertical Stall Line (x=27..29, y=3..44) with entrance T-foot
    c.vspan(27, 5, 42, edge)
    c.vspan(28, 3, 44, paint_hi)
    c.vspan(29, 3, 44, paint_mid)
    c.vspan(30, 3, 44, edge)
    # Bottom-right corner L-tick (x=25..29, y=43..44)
    c.hspan(25, 27, 42, edge)
    c.hspan(25, 29, 43, paint_hi)
    c.hspan(25, 29, 44, paint_mid)
    c.vspan(24, 43, 44, edge)
    c.hspan(25, 29, 45, edge)

    # Subtle weathered asphalt aggregate speckles across painted lines
    for wx, wy in [(8, 3), (15, 4), (22, 3), (2, 14), (3, 24), (2, 35), (28, 12), (29, 27), (28, 37)]:
        c.set(wx, wy, paint_wear)

    # --- 3/4 Rubber & Hazard-Stripe Wheel Stopper / Curb Block (x=7..24, y=9..14) ---
    c.hspan(7, 24, 8, asphalt[0])
    # Top 3/4 beveled face (y=9..11) + Front vertical face (y=12..13)
    c.fill(7, 9, 24, 11, kuro[3])
    c.hspan(8, 23, 9, kuro[4])
    c.fill(7, 12, 24, 13, kuro[1])
    c.vspan(6, 9, 13, asphalt[0])
    c.vspan(25, 9, 13, asphalt[0])
    # Diagonal yellow/amber reflective safety stripes across top + front of wheel chock
    for sx in (9, 14, 19):
        c.fill(sx, 9, sx + 2, 11, orange[5])
        c.hspan(sx, sx + 2, 11, orange[4])
        c.fill(sx, 12, sx + 2, 13, orange[3])
    # Anchor bolt caps
    c.set(12, 10, steel[5])
    c.set(18, 10, steel[5])
    # Grounded 1px contact shadow below wheel stopper
    c.hspan(7, 25, 14, asphalt[0])

    # --- Road-Stenciled Stall Number "08" near entrance (y=32..40) ---
    # Helper to draw crisp road-paint pixel with 4-neighbor dark pavement outline
    glyph_pixels: list[tuple[int, int]] = []
    # Digit '0' (x=10..14, y=32..39) with stencil gap at y=35
    for gx in range(11, 14):
        glyph_pixels.extend([(gx, 32), (gx, 33), (gx, 38), (gx, 39)])
    for gy in (33, 34, 36, 37, 38):  # gy=35 left/right stencil cut or 1px thin
        glyph_pixels.extend([(10, gy), (14, gy)])
    # Digit '8' (x=17..21, y=32..39) with crisp stencil bridge
    for gx in range(18, 21):
        glyph_pixels.extend([(gx, 32), (gx, 35), (gx, 36), (gx, 39)])
    for gy in (33, 34, 37, 38):
        glyph_pixels.extend([(17, gy), (21, gy)])

    for gx, gy in glyph_pixels:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.set(gx + ox, gy + oy, edge)
    for gx, gy in glyph_pixels:
        c.set(gx, gy, paint_hi if gy < 36 else paint_mid)

    return c


# ---------------------------------------------------------------------------
# 4. mc-in-opus-train-cab-console (32x64)
#    운전실 서쪽(앞) 벽의 운전대 - 속도·제동 압력계, 주간 제어기 손잡이, 모니터, 앞 창.
#    동쪽에 운전석(서향 의자).
# ---------------------------------------------------------------------------
def draw_train_cab_console(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 64)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    concrete = R["concrete"]
    glass = R["glass"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    green = R["green"]
    red = R["red"]
    orange = R["orange"]
    white = R["white"]

    # Grounded shadows under West console & East pedestal driver chair (sculpted, non-rectangular!)
    c.fill(2, 57, 20, 61, ink[0])
    c.fill(19, 44, 29, 49, ink[0])
    c.fill(15, 22, 22, 56, kuro[1])  # ribbed rubber operator footmat connecting chair & pedals
    for my in range(24, 55, 3):
        c.hspan(16, 21, my, kuro[2])

    # --- West (Left) Front Cab Nose Bulkhead & Slanted Panoramic Windshield (x=1..11, y=2..59) ---
    # 6px deep 3/4 Top Bulkhead Header Cap (y=2..7, x=2..18)
    c.hspan(3, 17, 2, steel[0])
    c.fill(2, 3, 18, 7, steel[4])
    c.hspan(3, 16, 3, steel[5])
    c.hspan(3, 15, 4, steel[6])
    c.vspan(1, 4, 57, steel[0])
    c.hspan(2, 18, 8, steel[1])

    # Overhead Cab Destination / Radio Box inside upper header (x=8..17, y=5..9)
    c.fill(8, 5, 17, 8, kuro[2])
    c.hspan(9, 13, 6, orange[4])  # amber LED route code
    c.set(15, 6, green[4])

    # Curved/Angled West Front Windshield Frame & Deep Tinted Glass (x=2..8, y=9..50)
    c.fill(2, 9, 8, 50, kuro[1])
    # Tinted cab glass pane (x=3..7, y=11..48) showing cool daylight sky/tunnel reflections
    c.fill(3, 11, 7, 48, glass[2])
    c.vspan(4, 12, 46, glass[3])
    c.vspan(5, 13, 44, glass[4])
    # Diagonal bright glass reflections
    for ry in (14, 15, 28, 29, 40, 41):
        c.set(4, ry, glass[5])
        c.set(5, ry - 1, glass[6])
        c.set(6, ry - 2, white[6])
    # Horizontal mullion bar at y=25 + black windshield wiper blade
    c.hspan(2, 8, 25, kuro[1])
    c.hspan(3, 7, 26, steel[3])
    for wy in range(15, 23):
        c.set(3 + (wy - 15) // 3, wy, kuro[0])

    # --- Wrap-Around Ergonomic Train Control Console (x=6..19, y=9..59) ---
    # Console 3/4 top housing & instrument cowl running North-to-South along West wall:
    # North wing juts East to x=19 (y=9..23), center bay x=7..17 (y=24..39), South master bay x=7..19 (y=40..53)
    c.fill(7, 9, 19, 23, concrete[3])
    c.hspan(8, 18, 9, concrete[5])
    c.vspan(19, 10, 23, steel[1])

    c.fill(7, 24, 17, 39, concrete[3])
    c.vspan(17, 24, 39, steel[2])

    c.fill(7, 40, 19, 52, concrete[4])
    c.hspan(8, 18, 40, concrete[5])
    c.vspan(19, 40, 58, steel[0])

    # 1. North Console Wing: Dual TCMS / Platform CCTV Monitors (y=10..22, x=9..18)
    # Monitor 1 (Track & Speed Telemetry, y=10..15)
    c.fill(9, 10, 17, 15, kuro[1])
    c.fill(10, 11, 16, 14, glass[1])
    c.hspan(11, 15, 12, teal[5])
    c.set(11, 13, green[4])
    c.set(13, 13, orange[4])
    c.set(15, 13, white[6])
    # Monitor 2 (Platform CCTV Grid, y=16..21)
    c.fill(9, 16, 17, 21, kuro[1])
    c.fill(10, 17, 16, 20, glass[3])
    c.vspan(13, 17, 20, kuro[1])
    c.hspan(10, 16, 18, kuro[1])
    c.set(11, 17, glass[6])
    c.set(14, 19, glass[5])
    # Cab intercom handset on cradle (x=17..18, y=21..23)
    c.fill(17, 21, 18, 23, kuro[2])
    c.set(17, 21, red[3])

    # 2. Center Instrument Cluster: Speedometer & Brake Pressure Gauges (y=24..39, x=8..16)
    c.fill(8, 24, 16, 38, kuro[2])
    c.vspan(8, 24, 38, kuro[4])  # 3/4 brow rim over recessed dials
    # Analog Speedometer Dial (x=10..14, y=25..29)
    c.fill(10, 25, 14, 29, white[5])
    c.set(10, 25, kuro[2])
    c.set(14, 25, kuro[2])
    c.set(10, 29, kuro[2])
    c.set(14, 29, kuro[2])
    c.set(12, 27, ink[0])
    c.set(13, 26, red[3])  # red speed needle
    # Dual Air-Brake Pressure Gauge (x=10..14, y=31..35)
    c.fill(10, 31, 14, 35, white[5])
    c.set(10, 31, kuro[2])
    c.set(14, 31, kuro[2])
    c.set(10, 35, kuro[2])
    c.set(14, 35, kuro[2])
    c.set(12, 33, ink[0])
    c.set(11, 32, red[4])
    c.set(13, 34, green[3])
    # Status Pilot LEDs + Red Emergency Stop Mushroom Button (y=36..38)
    c.set(10, 37, green[5])
    c.set(12, 37, green[4])
    c.set(14, 37, orange[5])
    c.fill(15, 25, 16, 26, red[4])  # E-stop mushroom

    # 3. South Master Controller Bay: T-Handle Power/Brake Lever & Pneumatic Brake Handle (y=40..51)
    # Notched throttle quadrant plate (x=9..14, y=42..50)
    c.fill(9, 42, 14, 50, kuro[1])
    c.vspan(11, 43, 49, steel[2])
    c.vspan(12, 43, 49, kuro[0])
    # Iconic T-bar Master Controller Handle (주간 제어기 손잡이, x=9..15, y=44..46)
    c.vspan(12, 45, 48, steel[5])  # chrome shaft
    c.fill(9, 44, 15, 45, kuro[3])
    c.hspan(10, 14, 44, kuro[5])   # top cylindrical T-grip highlight
    c.set(15, 44, orange[4])       # deadman interlock button tip
    # Secondary Red Brake Valve Lever + Door Close Buttons on right (x=15..18, y=41..49)
    c.vspan(16, 41, 43, steel[5])
    c.fill(16, 40, 18, 41, red[4])
    c.set(17, 40, red[5])
    c.set(16, 48, green[4])
    c.set(16, 50, red[3])

    # 4. 3/4 South-Facing Vertical Console Cabinet Front Face (y=52..59, x=2..19)
    # Essential 3/4 vertical front plane showing cabinet height, access door & louver vents!
    c.hspan(2, 19, 52, concrete[5])  # crisp front edge highlight
    c.hspan(2, 19, 53, steel[2])
    c.fill(2, 54, 19, 58, steel[3])
    c.fill(2, 51, 6, 58, steel[2])   # nose corner wrap
    # Service panel & vents on South front face
    c.fill(8, 54, 17, 57, steel[2])
    c.hspan(9, 16, 55, kuro[1])
    c.hspan(9, 16, 57, kuro[1])
    c.hspan(2, 19, 59, steel[0])

    # --- East (Right) Driver's Pedestal Chair facing West (서향 의자, x=19..30, y=22..47) ---
    # Heavy bolted round steel pedestal base on cab floor (x=21..28, y=42..46) + West footrest bar
    c.fill(21, 43, 28, 46, steel[2])
    c.hspan(22, 27, 43, steel[4])
    c.hspan(22, 26, 44, steel[5])
    c.hspan(21, 28, 46, steel[0])
    c.hspan(19, 22, 41, steel[4])  # operator footrest bar extending West
    # Telescoping hydraulic seat column & suspension bellows (x=23..26, y=38..43)
    c.fill(23, 38, 26, 42, kuro[2])
    c.vspan(24, 38, 42, steel[4])

    # North (far) padded armrest extending West (x=20..26, y=25..27)
    c.fill(20, 25, 26, 27, kuro[3])
    c.hspan(21, 25, 25, kuro[5])

    # Deep West-facing contoured seat cushion (x=19..26, y=28..37) with clear dark separation at x=18
    c.vspan(18, 27, 37, kuro[0])
    c.fill(19, 28, 26, 36, navy[3])
    c.hspan(20, 25, 28, navy[4])
    c.vspan(19, 29, 35, blue[4])  # rolled front knee bolster facing West!
    c.hspan(19, 26, 36, navy[1])
    c.hspan(19, 26, 37, kuro[1])

    # South (near) flip-up padded armrest (x=20..27, y=35..38)
    c.fill(20, 35, 27, 37, kuro[3])
    c.hspan(21, 26, 35, kuro[5])
    c.hspan(20, 27, 38, kuro[0])

    # Tall Sculpted Backrest & Headrest on the EAST side (x=25..30, y=22..38) facing West!
    # Rounded 4px deep 3/4 top headrest plane (y=22..25, x=25..29)
    c.hspan(25, 28, 22, navy[0])
    c.fill(25, 23, 29, 26, navy[4])
    c.hspan(26, 28, 23, navy[5])
    c.set(29, 23, navy[0])
    # Backrest side & rear molded shell (x=26..30, y=26..38)
    c.fill(26, 26, 29, 37, navy[2])
    c.vspan(26, 26, 34, blue[4])   # bright West-facing lumbar bolster cushion edge
    c.vspan(28, 26, 37, kuro[3])   # hard rear shell of driver chair
    c.vspan(29, 24, 37, kuro[2])
    c.vspan(30, 25, 37, kuro[0])
    c.hspan(26, 29, 38, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 5. mc-in-opus-museum-velvet-rope (48x16)
#    금장 기둥 3개와 처진 붉은 벨벳 줄.
# ---------------------------------------------------------------------------
def draw_museum_velvet_rope(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 16)
    ink = R["ink"]
    orange = R["orange"]
    cha = R["cha"]
    red = R["red"]
    white = R["white"]

    # Draw the two plush sagging crimson velvet ropes FIRST so brass stanchion rings overlap cleanly
    # Catenary y-profile across 16px span between posts (post centers at x=5, x=23, x=41)
    def draw_velvet_catenary(x_left: int, x_right: int) -> None:
        span = x_right - x_left
        for x in range(x_left, x_right + 1):
            t = (x - x_left) / span  # 0.0 .. 1.0
            sag = 4.2 * (4.0 * t * (1.0 - t))  # 0 at ends -> 4.2px sag in center
            yc = int(round(5.0 + sag))
            # Brass snap-hook clasps at both ends
            if x <= x_left + 1 or x >= x_right - 1:
                c.set(x, yc, orange[5])
                c.set(x, yc + 1, cha[4])
            else:
                # 3px lush cylindrical crimson velvet rope with soft top sheen & deep underside
                c.set(x, yc - 1, red[4] if (x % 3 != 0) else red[5])
                c.set(x, yc, red[2] if t > 0.55 else red[3])
                c.set(x, yc + 1, red[0] if ( yc >= 8 ) else red[1])

    draw_velvet_catenary(7, 21)
    draw_velvet_catenary(25, 39)

    # Draw 3 Polished Brass/Gold Stanchion Posts (centers at cx = 5, 23, 41)
    for cx in (5, 23, 41):
        # Grounded elliptical drop shadow (y=14..15)
        c.hspan(cx - 3, cx + 4, 14, ink[0])
        c.hspan(cx - 2, cx + 3, 15, ink[0])

        # 3/4 Elliptical Domed Brass Weighted Base (8px wide x 4px tall: y=11..14)
        c.hspan(cx - 2, cx + 2, 11, cha[2])
        c.hspan(cx - 3, cx + 3, 12, orange[4])
        c.hspan(cx - 2, cx, 12, orange[5])
        c.set(cx - 1, 12, white[6])  # specular dome gleam
        c.hspan(cx - 3, cx + 3, 13, orange[3])
        c.set(cx - 3, 13, cha[3])
        c.set(cx + 3, 13, orange[1])
        c.hspan(cx - 2, cx + 2, 14, cha[1])

        # Cylindrical Brass Shaft (3px wide: cx-1..cx+1, y=5..11)
        for sy in range(5, 12):
            c.set(cx - 1, sy, orange[5] if sy < 8 else orange[4])
            c.set(cx, sy, cha[6] if sy % 2 == 0 else orange[4])
            c.set(cx + 1, sy, orange[2] if sy < 9 else cha[2])

        # Rope Ring Collar Disc at y=4..5 (5px wide)
        c.hspan(cx - 2, cx + 2, 4, orange[5])
        c.set(cx - 2, 5, cha[4])
        c.set(cx + 2, 5, cha[2])

        # Spherical Crown Finial Ball (y=1..3)
        c.hspan(cx - 1, cx + 1, 1, orange[4])
        c.hspan(cx - 1, cx + 1, 2, orange[5])
        c.set(cx - 1, 1, white[6])  # crisp top-left brass glint
        c.set(cx + 1, 2, orange[3])
        c.hspan(cx - 1, cx + 1, 3, cha[3])

    return c


# ---------------------------------------------------------------------------
# 6. mc-in-opus-arcade-prize-counter (48x32)
#    보라 몸체 유리 진열 카운터 속 경품 공, 위에 곰·토끼 인형과 고무공 더미.
# ---------------------------------------------------------------------------
def draw_arcade_prize_counter(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    navy = R["navy"]
    pink = R["pink"]
    coolwhite = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    cha = R["cha"]
    red = R["red"]
    orange = R["orange"]
    green = R["green"]
    blue = R["blue"]
    teal = R["teal"]
    steel = R["steel"]

    # Grounded contact shadow (y=29..31)
    c.fill(3, 29, 45, 30, ink[0])
    c.hspan(4, 44, 31, ink[0])

    # --- Class A 3/4 Counter Top Surface (y=10..15, x=2..45, 6px deep!) ---
    c.hspan(3, 44, 9, navy[0])
    c.fill(2, 10, 45, 14, navy[4])
    c.hspan(3, 44, 10, navy[5])
    # Illuminated glass top inlay panels on counter surface
    c.fill(5, 11, 22, 13, coolwhite[4])
    c.fill(25, 11, 42, 13, coolwhite[4])
    c.hspan(6, 20, 11, white[6])
    c.hspan(26, 40, 11, white[6])
    # Front bullnose neon-lavender trim & under-lip eave shadow
    c.hspan(2, 45, 15, pink[4])
    c.hspan(2, 45, 16, navy[0])
    c.vspan(1, 10, 28, navy[0])
    c.vspan(46, 10, 28, navy[0])

    # --- Purple Counter Front Body & Lit Glass Showcase Windows (y=17..28, x=2..45) ---
    c.fill(2, 17, 45, 28, navy[2])
    # Purple & plum arcade vertical pillars (left x=2..4, center x=23..24, right x=43..45)
    for px in (2, 23, 43):
        c.vspan(px, 17, 27, navy[3])
        c.vspan(px + 1, 17, 27, pink[2])
    c.hspan(2, 45, 27, pink[1])
    c.hspan(2, 45, 28, navy[0])

    # Two Glass Display Windows filled with colorful Prize Balls / Gachapon Capsules!
    for wx0, wx1 in ((5, 22), (25, 42)):
        c.fill(wx0, 17, wx1, 26, glass[1])
        c.hspan(wx0, wx1, 21, steel[4])  # middle glass shelf inside cabinet
        # Upper shelf inside glass: boxed figures & prize balls
        ball_cols_top = [red[4], orange[5], green[4], pink[4], blue[4], teal[4]]
        for idx, bx in enumerate(range(wx0 + 1, wx1 - 1, 3)):
            col = ball_cols_top[idx % len(ball_cols_top)]
            c.fill(bx, 19, bx + 1, 20, col)
            c.set(bx, 19, white[6])
        # Lower well inside glass: dense pool of colorful prize capsules/balls
        ball_cols_bot = [orange[4], blue[5], red[3], green[5], pink[3], orange[5], teal[5]]
        for idx, bx in enumerate(range(wx0 + 1, wx1, 2)):
            col = ball_cols_bot[(idx + wx0) % len(ball_cols_bot)]
            by = 24 if (idx % 2 == 0) else 23
            c.fill(bx, by, min(wx1 - 1, bx + 1), min(25, by + 1), col)
            c.set(bx, by, white[5])
        # Crisp diagonal glass reflection streaks across showcase pane
        c.set(wx0 + 2, 18, glass[6])
        c.set(wx0 + 3, 17, white[6])
        c.set(wx0 + 1, 19, glass[5])
        c.set(wx1 - 4, 24, glass[5])
        c.set(wx1 - 3, 23, glass[6])

    # --- Protruding Top Prizes: Teddy Bear, Rabbit Plushie, Ticket Scanner & Rubber Ball Pile! ---
    # 1. Left (x=5..14, y=2..13): Chubby Caramel Teddy Bear Plushie (곰 인형)
    c.hspan(5, 14, 13, navy[2])
    # Round bear ears with dark plush outline (y=1..4)
    c.fill(5, 1, 7, 4, cha[1])
    c.fill(5, 2, 7, 4, cha[4])
    c.set(6, 3, cha[6])
    c.fill(12, 1, 14, 4, cha[1])
    c.fill(12, 2, 14, 4, cha[3])
    c.set(13, 3, cha[5])
    # Bear head (x=6..13, y=3..8) with rounded top
    c.hspan(7, 12, 2, cha[1])
    c.fill(6, 3, 13, 8, cha[5])
    c.hspan(7, 12, 3, cha[6])
    c.vspan(6, 4, 7, cha[6])
    c.vspan(13, 4, 7, cha[3])
    # Cute dark eyes & cream snout
    c.set(8, 5, ink[0])
    c.set(11, 5, ink[0])
    c.fill(8, 6, 11, 7, cha[7])
    c.set(9, 6, cha[1])  # nose
    # Red ribbon bowtie + plump seated belly & paws (y=8..12)
    c.hspan(8, 11, 8, red[4])
    c.set(9, 8, red[5])
    c.fill(6, 9, 13, 12, cha[4])
    c.fill(8, 9, 11, 11, cha[6])  # cream tummy patch
    c.fill(5, 10, 6, 12, cha[5])  # left paw
    c.fill(13, 10, 14, 12, cha[3])  # right paw

    # 2. Center-Left (x=16..23, y=1..13): White & Pink Long-Eared Rabbit Plushie (토끼 인형)
    c.hspan(16, 23, 13, navy[2])
    # Tall bunny ears (x=17..18 and x=21..22, y=1..5)
    c.fill(17, 1, 18, 5, white[6])
    c.vspan(18, 2, 4, pink[3])
    c.fill(21, 1, 22, 5, white[5])
    c.vspan(21, 2, 4, pink[3])
    # Round white bunny face (x=16..23, y=5..9, rounded top corners!)
    c.hspan(17, 22, 5, white[6])
    c.fill(16, 6, 23, 9, white[6])
    c.vspan(23, 6, 9, coolwhite[3])
    c.set(18, 7, red[3])   # ruby bunny eye
    c.set(21, 7, red[3])
    c.set(17, 8, pink[4])  # rosy cheeks
    c.set(22, 8, pink[4])
    # Seated bunny body & pink heart belly (y=9..12)
    c.fill(17, 9, 22, 12, white[5])
    c.fill(19, 10, 20, 11, pink[4])
    c.set(16, 11, white[6])
    c.set(23, 11, coolwhite[3])

    # Small Ticket Counter / Scanner Mat in middle (x=24..28, y=10..13)
    c.fill(25, 10, 28, 12, kuro[2])
    c.hspan(25, 27, 10, orange[5])  # ticket stack

    # 3. Right (x=30..43, y=4..13): Open Wire Tray heaped with Bouncy Rubber Balls (고무공 더미)
    c.hspan(30, 43, 13, navy[2])
    # Pyramid cluster of 3pxx3px bouncy rubber balls (back/top layer -> front layer)
    balls = [
        (34, 4, red[4], red[2]),
        (37, 4, blue[4], blue[2]),
        (32, 6, green[4], green[2]),
        (35, 6, orange[5], orange[3]),
        (39, 6, pink[4], pink[2]),
        (30, 8, blue[5], blue[3]),
        (33, 8, red[4], red[2]),
        (37, 8, teal[4], teal[2]),
        (40, 8, orange[4], orange[2]),
    ]
    for bx, by, bhi, bsh in balls:
        c.fill(bx, by, bx + 2, by + 2, bhi)
        c.set(bx + 2, by + 2, bsh)
        c.set(bx + 2, by + 1, bsh)
        c.set(bx, by, white[6])  # shiny rubber specular dot!
    # Clear acrylic/wire retaining rim around ball basket (y=10..12, x=30..43)
    c.hspan(30, 43, 10, white[6])
    c.fill(30, 11, 43, 12, glass[5])
    for gx in range(31, 43, 3):
        c.vspan(gx, 10, 12, steel[4])

    return c


# ---------------------------------------------------------------------------
# 7. mc-in-opus-cafe-maid-stage (48x32)
#    하트 배경과 마이크 스탠드의 분홍 소형 무대.
# ---------------------------------------------------------------------------
def draw_cafe_maid_stage(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    pink = R["pink"]
    red = R["red"]
    white = R["white"]
    cream = R["cream"]
    orange = R["orange"]

    # Grounded shadow following curved/stepped stage silhouette
    c.fill(4, 28, 43, 29, ink[0])
    c.fill(7, 29, 40, 30, ink[0])
    c.fill(18, 30, 29, 31, ink[0])  # center front step shadow

    # --- Flanking Mini PA Stage Speakers on Left & Right Wings (x=3..7 & x=40..44, y=9..18) ---
    for sx0, sx1 in ((3, 7), (40, 44)):
        c.fill(sx0, 9, sx1, 11, kuro[4])   # 3px 3/4 top cap
        c.hspan(sx0 + 1, sx1 - 1, 9, kuro[5])
        c.fill(sx0, 12, sx1, 18, kuro[1])  # front baffle
        c.set(sx0 + 2, 13, steel[4])       # tweeter cone
        c.fill(sx0 + 1, 15, sx1 - 1, 17, kuro[2])
        c.set(sx0 + 2, 16, pink[4])        # cute pink speaker dustcap

    # --- Scalloped Heart-Crested Pink Backdrop Wall (x=8..39, y=1..15) ---
    # Double-arched top silhouette rising to a central heart crest (y=1..4)
    c.hspan(18, 21, 1, pink[1])
    c.hspan(26, 29, 1, pink[1])
    c.fill(16, 2, 31, 4, pink[4])
    c.fill(11, 3, 36, 5, pink[3])
    c.fill(8, 5, 39, 15, pink[2])
    # 3/4 top thickness highlight along backdrop arches
    c.hspan(17, 21, 2, pink[5])
    c.hspan(26, 30, 2, pink[5])
    c.hspan(11, 15, 3, pink[5])
    c.hspan(32, 36, 3, pink[5])
    c.vspan(8, 5, 15, pink[0])
    c.vspan(39, 5, 15, pink[0])

    # Vertical pleated pastel satin curtains on left & right of backdrop
    for cx in (10, 13, 34, 37):
        c.vspan(cx, 5, 14, pink[4])
        c.vspan(cx + 1, 5, 14, white[5])
    # Warm fairy-light garland dots draped across backdrop
    for lx, ly in [(11, 6), (14, 7), (33, 7), (36, 6)]:
        c.set(lx, ly, orange[5])

    # Big Glowing Heart Emblem in Center of Backdrop (x=18..29, y=2..10 — cleanly above mic head!)
    heart_rows = [
        (2, 19, 22), (2, 25, 28),
        (3, 18, 23), (3, 24, 29),
        (4, 18, 29),
        (5, 18, 29),
        (6, 19, 28),
        (7, 20, 27),
        (8, 21, 26),
        (9, 22, 25),
        (10, 23, 24),
    ]
    # White lace glow outline around the heart
    for hy, hx0, hx1 in heart_rows:
        c.hspan(hx0 - 1, hx1 + 1, hy, white[6])
    c.hspan(23, 24, 11, pink[1])
    # Rich crimson-pink heart interior
    for hy, hx0, hx1 in heart_rows:
        col = red[4] if hy <= 4 else (red[3] if hy <= 7 else red[2])
        c.hspan(hx0, hx1, hy, col)
    c.set(20, 3, white[6])  # glossy heart highlight
    c.set(21, 3, pink[5])

    # --- Raised Rounded-Front Pink Stage Deck (Class A 3/4 Platform: y=14..28) ---
    # Deep 3/4 Top Stage Floor (y=14..22, 9px deep!) with tapered front corners
    deck_rows = [
        (14, 4, 43),
        (15, 3, 44),
        (16, 2, 45),
        (17, 2, 45),
        (18, 2, 45),
        (19, 2, 45),
        (20, 3, 44),
        (21, 4, 43),
        (22, 6, 41),
    ]
    for dy, dx0, dx1 in deck_rows:
        c.hspan(dx0 - 1, dx1 + 1, dy, pink[0])
        for x in range(dx0, dx1 + 1):
            # Pastel pink & rose stage diamond tiles (medium value so chrome mic pops!)
            tile_hi = ((x // 4) + ((dy - 14) // 3)) % 2 == 0
            c.set(x, dy, pink[4] if tile_hi else pink[3])
    # Crisp white lace trim & bright front stage lip (y=23..24)
    for dy, dx0, dx1 in [(23, 6, 41)]:
        for x in range(dx0, dx1 + 1):
            c.set(x, dy, white[6] if x % 2 == 0 else cream[4])

    # Stage Vertical Front Riser Skirt (y=24..28) with lace scallop & glowing footlights
    for ry, rx0, rx1 in [(24, 5, 42), (25, 5, 42), (26, 6, 41), (27, 7, 40)]:
        c.hspan(rx0, rx1, ry, pink[2] if ry < 26 else pink[1])
        c.set(rx0 - 1, ry, pink[0])
        c.set(rx1 + 1, ry, pink[0])
    # Scalloped white ruffle fringe hanging at y=24
    for fx in range(7, 41, 3):
        c.set(fx, 24, white[6])
        c.set(fx + 1, 24, white[5])
    # Warm idol stage footlights along riser
    for lx in (10, 15, 32, 37):
        c.set(lx, 22, orange[5])
        c.set(lx, 26, pink[4])

    # Cute Center Front Entry Step jutting South (x=18..29, y=25..30)
    c.fill(18, 25, 29, 27, pink[4])
    c.hspan(19, 28, 25, white[6])
    c.fill(18, 28, 29, 29, pink[1])
    c.vspan(17, 25, 29, pink[0])
    c.vspan(30, 25, 29, pink[0])

    # --- Chrome Vocal Microphone on Stand at Front-Right-Center of Stage (x=23..27, y=11..22) ---
    # Dark silhouette halo on stand + weighted round chrome base on stage deck (y=20..22)
    c.hspan(22, 27, 22, pink[1])
    c.fill(22, 20, 26, 21, steel[1])
    c.hspan(23, 25, 20, steel[5])
    c.set(23, 20, white[6])
    # Upright chrome pole with crisp dark right edge (x=23..25, y=13..19)
    c.vspan(23, 13, 19, steel[1])
    c.vspan(24, 13, 19, white[6])
    c.vspan(25, 13, 19, steel[2])
    # Cute crimson ribbon bow tied to mic stand at y=15!
    c.set(22, 15, red[4])
    c.set(26, 15, red[4])
    # Tilted silver vocal microphone head (y=11..13, x=23..26) cleanly separated from heart above!
    c.fill(22, 11, 26, 13, kuro[1])
    c.fill(24, 11, 25, 12, steel[6])
    c.set(25, 11, white[6])
    c.set(23, 12, kuro[3])

    return c


# ---------------------------------------------------------------------------
# 8. mc-in-opus-cinema-concession (48x32)
#    빨간 줄무늬 매점 카운터 위 노란 팝콘 기계, 음료 디스펜서, 콜라 컵, 계산기.
# ---------------------------------------------------------------------------
def draw_cinema_concession(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    red = R["red"]
    orange = R["orange"]
    cha = R["cha"]
    cream = R["cream"]
    white = R["white"]
    glass = R["glass"]
    green = R["green"]
    blue = R["blue"]

    # Grounded shadow
    c.fill(3, 29, 45, 30, ink[0])
    c.hspan(4, 44, 31, ink[0])

    # --- Class A 3/4 Concession Counter Top Plane (y=11..16, x=2..45, 6px deep!) ---
    c.hspan(3, 44, 10, kuro[1])
    c.fill(2, 11, 45, 15, cream[5])
    c.hspan(3, 44, 11, cream[6])
    c.hspan(2, 45, 16, orange[5])  # polished brass front counter edge molding
    c.hspan(2, 45, 17, red[0])     # under-counter overhang shadow
    c.vspan(1, 11, 28, kuro[0])
    c.vspan(46, 11, 28, kuro[0])

    # --- Red & Cream Vertical-Striped Concession Counter Front (y=18..28, x=2..45) ---
    for x in range(2, 46):
        band = ((x - 2) // 3) % 2
        if band == 0:
            c.vspan(x, 18, 27, red[3] if (x % 3 != 2) else red[2])
            c.set(x, 18, red[4])
        else:
            c.vspan(x, 18, 27, cream[5] if (x % 3 != 2) else cream[4])
            c.set(x, 18, white[6])
    # Brass corner pilasters & bottom kickplate
    c.vspan(2, 18, 27, orange[4])
    c.vspan(45, 18, 27, orange[3])
    c.hspan(2, 45, 27, orange[3])
    c.hspan(2, 45, 28, kuro[1])

    # Central Illuminated Cinema Popcorn Emblem Sign on Counter Front (x=19..28, y=19..25)
    c.fill(18, 19, 29, 25, orange[3])
    c.fill(19, 20, 28, 24, kuro[1])
    # Mini golden popcorn bucket icon inside plaque
    c.hspan(22, 25, 20, orange[5])
    c.hspan(21, 26, 21, cha[7])
    for px in range(22, 26):
        c.vspan(px, 22, 24, red[4] if px % 2 == 0 else white[6])

    # --- 1. Left (x=4..16, y=1..14): Classic Yellow-Gold Glass Popcorn Machine ---
    c.hspan(4, 16, 15, cream[3])  # contact shadow on counter top
    # 3/4 Yellow-Gold Carnival Roof Canopy (y=1..4)
    c.hspan(5, 15, 1, orange[2])
    c.fill(4, 2, 16, 3, orange[5])
    c.hspan(5, 14, 2, cha[7])
    # Scalloped red/gold awning valance at y=4
    for ax in range(4, 17):
        c.set(ax, 4, red[3] if (ax % 2 == 0) else orange[5])
    # Clear Glass Popping Chamber (x=5..15, y=5..13) with yellow corner posts
    c.fill(5, 5, 15, 13, glass[3])
    c.vspan(5, 5, 14, orange[4])
    c.vspan(15, 5, 14, orange[3])
    # Hanging stainless-steel kettle inside top of glass chamber (x=8..12, y=6..8)
    c.vspan(10, 5, 6, steel[4])
    c.fill(8, 6, 12, 8, steel[5])
    c.hspan(8, 12, 6, white[6])
    c.hspan(9, 11, 8, steel[3])
    # Fluffy golden-butter popcorn heaped inside bottom of glass case (y=9..13)!
    pop_map = [
        (9, [7, 8, 10, 11, 13]),
        (10, range(6, 15)),
        (11, range(6, 15)),
        (12, range(6, 15)),
        (13, range(6, 15)),
    ]
    for py, pxs in pop_map:
        for px in pxs:
            tone = orange[5] if ((px + py) % 3 == 0) else (cha[7] if ((px * 2 + py) % 2 == 0) else cha[6])
            c.set(px, py, tone)
    c.set(9, 9, white[6])
    c.set(12, 10, white[6])
    # Glass reflection & yellow base drawer (y=14)
    c.set(6, 6, white[6])
    c.set(7, 5, white[6])
    c.hspan(4, 16, 14, orange[4])

    # --- 2. Center (x=19..28, y=4..14): Multi-Tap Soda Dispenser Tower ---
    c.hspan(19, 28, 15, cream[3])
    # 3/4 Top Lid of Dispenser (y=4..6)
    c.hspan(19, 27, 4, kuro[1])
    c.fill(19, 5, 27, 6, steel[5])
    c.hspan(20, 26, 5, steel[6])
    # Upper Dispenser Head jutting forward over nozzles (y=7..10)
    c.fill(19, 7, 27, 10, kuro[2])
    c.vspan(19, 5, 14, steel[3])
    c.vspan(27, 5, 14, kuro[1])
    # 4 Flavor Tap Buttons (Cola red, Fanta orange, Sprite green, Soda blue)
    c.set(20, 8, red[4])
    c.set(22, 8, orange[5])
    c.set(24, 8, green[4])
    c.set(26, 8, blue[4])
    for tx in (20, 22, 24, 26):
        c.set(tx, 9, white[6])
        c.set(tx, 11, steel[4])  # dispensing nozzles
    # Recessed splash back & drip grate tray (y=11..14)
    c.fill(20, 11, 26, 13, kuro[1])
    c.hspan(19, 28, 14, steel[3])
    for gx in range(20, 28, 2):
        c.set(gx, 14, kuro[2])

    # --- 3. Center-Right (x=29..34, y=9..14): Two Cinema Cola Cups with Lids & Straws ---
    # Back cup (x=32..34, y=8..13) + Front cup (x=29..31, y=9..14)
    for cx, cy in ((32, 8), (29, 9)):
        c.set(cx + 1, cy, red[4])            # red bendy straw
        c.hspan(cx, cx + 2, cy + 1, white[6])  # clear/white dome lid
        c.fill(cx, cy + 2, cx + 2, cy + 4, red[3])
        c.vspan(cx + 1, cy + 2, cy + 4, white[5])  # vertical stripe on cup
        c.hspan(cx, cx + 2, cy + 5, cream[3])

    # --- 4. Right (x=36..44, y=7..14): POS Touch Cash Register ---
    c.hspan(36, 44, 15, cream[3])
    # Cash drawer base (x=36..44, y=11..14)
    c.fill(36, 11, 44, 12, steel[5])  # 3/4 top plane of register drawer
    c.fill(36, 13, 44, 14, steel[3])
    c.set(40, 13, kuro[1])            # key slot
    # Angled POS screen & customer pole display (x=37..43, y=7..11)
    c.fill(37, 7, 42, 10, kuro[1])
    c.hspan(37, 42, 7, steel[4])
    c.fill(38, 8, 41, 9, glass[3])
    c.hspan(38, 40, 8, green[5])      # glowing green total digits
    # Receipt printer paper roll sticking out on right (x=42..43, y=9..11)
    c.fill(42, 9, 43, 10, white[6])

    return c


# ---------------------------------------------------------------------------
# 9. mc-in-opus-konbini-bento (48x32)
#    도시락·샌드위치·주먹밥이 놓인 오픈 냉장 선반.
# ---------------------------------------------------------------------------
def draw_konbini_bento(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    coolwhite = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    green = R["green"]
    foliage = R["foliage"]
    orange = R["orange"]
    red = R["red"]
    pink = R["pink"]
    cha = R["cha"]
    teal = R["teal"]

    # Grounded shadow
    c.fill(3, 29, 45, 30, ink[0])
    c.hspan(4, 44, 31, ink[0])

    # --- 3/4 Top Chiller Canopy Roof (y=1..5, x=4..43 -> stepped open-gondola profile!) ---
    c.hspan(5, 42, 1, steel[1])
    c.fill(4, 2, 43, 5, coolwhite[4])
    c.hspan(5, 42, 2, white[6])
    # Top condenser louver vents proving 3/4 top surface depth
    for vx in (8, 17, 28, 36):
        c.fill(vx, 3, vx + 4, 4, steel[3])
        c.hspan(vx, vx + 4, 3, steel[1])

    # Konbini Fresh-Deli Header Fascia Strip (y=6..8, crisp green/orange/white convenience store branding)
    c.hspan(4, 43, 6, green[4])
    c.hspan(4, 43, 7, white[6])
    c.hspan(4, 43, 8, orange[4])
    # Under-canopy LED light bar at y=9
    c.hspan(5, 42, 9, white[6])

    # --- Stepped Tempered-Glass Side Cheek Walls (flaring forward: x=4 -> x=3 -> x=2 at lower well!) ---
    c.vspan(3, 2, 9, kuro[1])
    c.vspan(2, 9, 17, kuro[1])
    c.vspan(1, 17, 28, kuro[0])
    c.fill(3, 9, 4, 17, glass[5])
    c.fill(2, 17, 4, 24, glass[5])
    c.vspan(2, 17, 24, glass[6])

    c.vspan(44, 2, 9, kuro[1])
    c.vspan(45, 9, 17, kuro[1])
    c.vspan(46, 17, 28, kuro[0])
    c.fill(43, 9, 44, 17, glass[4])
    c.fill(43, 17, 45, 24, glass[4])
    c.vspan(45, 17, 24, glass[5])

    # Illuminated Chilled Open Interior Backwall (x=5..42, y=10..23)
    c.fill(5, 10, 42, 23, glass[2])
    for gx in range(8, 42, 6):
        c.vspan(gx, 10, 22, glass[1])  # perforated cold-air backplate slots

    # --- Tier 1 (Top Shelf, y=10..13): Triangular Onigiri Rice Balls (주먹밥)! ---
    for ox in range(6, 40, 5):
        # Crisp white rice triangle (3px wide top -> 4px wide base) wrapped in dark nori
        c.hspan(ox + 1, ox + 2, 10, white[6])
        c.hspan(ox, ox + 3, 11, white[6])
        c.hspan(ox, ox + 3, 12, coolwhite[4])
        # Dark nori seaweed band at bottom center + colorful flavor sticker dot
        c.fill(ox + 1, 11, ox + 2, 12, foliage[0])
        sticker = red[4] if (ox % 10 == 6) else (orange[5] if (ox % 3 == 0) else green[4])
        c.set(ox + 1, 11, sticker)
    # Shelf 1 white front lip + green konbini price tags (y=13)
    c.hspan(5, 42, 13, coolwhite[5])
    for px in range(7, 41, 5):
        c.hspan(px, px + 1, 13, green[4])

    # --- Tier 2 (Middle Shelf, y=14..18): Triangle Wedge Sandwiches (샌드위치)! ---
    fillings = [red[4], orange[5], green[4], pink[4], orange[4], red[3], green[5]]
    for idx, sx in enumerate(range(6, 40, 5)):
        fil = fillings[idx % len(fillings)]
        # Angled white bread slices with diagonal colorful filling cross-section
        c.fill(sx, 15, sx + 3, 17, cream[6])
        c.set(sx, 15, cha[6])      # crust edge
        c.set(sx + 1, 16, fil)     # colorful sandwich filling diagonal
        c.set(sx + 2, 15, fil)
        c.set(sx + 2, 17, green[4])  # crisp lettuce peek
        c.set(sx + 3, 15, white[6])  # clear plastic pack highlight
    # Shelf 2 front lip + yellow/orange price tags (y=18)
    c.hspan(5, 42, 18, coolwhite[5])
    for px in range(7, 41, 5):
        c.hspan(px, px + 1, 18, orange[4])

    # --- Tier 3 (Deep Bottom Chiller Well, y=19..24): Bento Lunch Boxes (도시락) in 3/4 view! ---
    c.fill(5, 19, 42, 23, glass[1])
    bento_specs = [
        (6, 13, orange[4], green[4]),    # Tonkatsu bento
        (15, 22, red[3], orange[5]),     # Salmon & tamago bento
        (25, 32, cha[5], green[5]),      # Bulgogi/teriyaki bento
        (34, 41, orange[5], red[4]),     # Tempura/curry bento
    ]
    for bx0, bx1, main_col, side_col in bento_specs:
        # Black & crimson-lacquer bento tray viewed from 3/4 above (y=19..23)
        c.fill(bx0, 19, bx1, 23, kuro[1])
        c.hspan(bx0, bx1, 23, red[2])  # red bento tray front rim
        # Left compartment: fluffy white rice + tiny red umeboshi plum dot!
        mid = (bx0 + bx1) // 2
        c.fill(bx0 + 1, 20, mid, 22, white[6])
        c.set(bx0 + 2, 21, red[4])
        # Right compartments: golden fried entree + green veggie side dish
        c.fill(mid + 1, 20, bx1 - 1, 21, main_col)
        c.fill(mid + 1, 22, bx1 - 1, 22, side_col)
        # Clear lid specular glint
        c.set(bx0 + 1, 20, white[6])
        c.set(bx1 - 1, 20, glass[6])

    # --- Front Chiller Bumper & Lower Compressor Skirt (y=24..28, x=2..45) ---
    c.hspan(2, 45, 24, steel[5])   # chrome shopping-basket bumper rail
    c.fill(2, 25, 45, 28, kuro[2])
    c.hspan(3, 44, 25, kuro[3])
    # Air intake grille slots & glowing cyan digital thermometer ("04°C")
    for lx in range(6, 34, 7):
        c.hspan(lx, lx + 4, 26, kuro[0])
        c.hspan(lx, lx + 4, 27, kuro[1])
    c.fill(37, 26, 41, 27, kuro[0])
    c.hspan(38, 40, 26, teal[5])   # digital temp readout
    c.hspan(2, 45, 28, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 10. mc-in-opus-lab-bench (48x32)
#     현미경·플라스크·시험관 꽂이가 놓인 검은 상판 실험대.
# ---------------------------------------------------------------------------
def draw_lab_bench(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    coolwhite = R["coolwhite"]
    white = R["white"]
    tile = R["tile"]
    glass = R["glass"]
    teal = R["teal"]
    green = R["green"]
    pink = R["pink"]
    red = R["red"]
    orange = R["orange"]
    blue = R["blue"]
    cedar = R["cedar"]

    # Grounded shadows ONLY under Left Drawer Pedestal (x=3..16) & Right Cabinet (x=31..44)
    # leaving transparent floor under the Center Open Kneehole Bay (x=17..30)!
    c.fill(3, 29, 17, 30, ink[0])
    c.fill(31, 29, 45, 30, ink[0])
    c.hspan(17, 30, 25, ink[0])  # subtle rear stretcher bar shadow

    # --- Under-Bench Structure (y=17..29): Pedestal + Open Kneehole + Sink Cabinet ---
    # 1. Center Open Kneehole Bay (x=17..30) — Rear steel cross-brace & inner legs
    c.fill(17, 17, 30, 19, kuro[0])      # deep shadow cast under bench overhang
    c.fill(17, 23, 30, 24, steel[2])     # rear horizontal steel stretcher bar
    c.hspan(17, 30, 23, steel[3])
    c.vspan(17, 18, 28, steel[2])
    c.vspan(30, 18, 28, steel[2])

    # 2. Left 3-Drawer Steel Lab Pedestal (x=3..16, y=17..29)
    c.fill(3, 17, 16, 28, coolwhite[3])
    c.vspan(3, 17, 28, steel[1])
    c.vspan(16, 17, 28, steel[1])
    c.hspan(4, 15, 17, steel[1])  # benchtop eave shadow
    for dy in (20, 24):
        c.hspan(4, 15, dy, tile[3])  # drawer seams
    for hy in (19, 22, 26):
        c.hspan(8, 12, hy, steel[5])  # brushed drawer pulls
    # Orange chemical hazard diamond sticker on top drawer
    c.set(5, 18, orange[5])
    c.set(5, 19, orange[4])
    c.hspan(3, 16, 28, steel[0])
    c.hspan(4, 6, 29, steel[2])      # leveling foot
    c.hspan(13, 15, 29, steel[2])

    # 3. Right Double-Door Reagent/Sink Cabinet (x=31..44, y=17..29)
    c.fill(31, 17, 44, 28, coolwhite[3])
    c.vspan(31, 17, 28, steel[1])
    c.vspan(44, 17, 28, steel[1])
    c.hspan(32, 43, 17, steel[1])
    c.vspan(37, 18, 27, tile[2])     # center door split seam
    c.vspan(38, 18, 27, coolwhite[4])
    c.vspan(36, 21, 23, steel[5])    # left door handle
    c.vspan(39, 21, 23, steel[5])    # right door handle
    # Blue safety placard on right door
    c.fill(41, 19, 42, 20, blue[4])
    c.hspan(31, 44, 28, steel[0])
    c.hspan(32, 34, 29, steel[2])
    c.hspan(41, 43, 29, steel[2])

    # --- Black Phenolic Resin Lab Benchtop (검은 상판, Class A 7px deep 3/4 Plane: y=9..16, x=2..45) ---
    c.hspan(3, 44, 9, kuro[0])
    c.fill(2, 10, 45, 14, kuro[2])
    c.hspan(3, 43, 10, kuro[3])
    # Subtle chemical-resistant matte sheen band
    c.hspan(4, 36, 11, kuro[3])
    # Recessed black lab sink basin on far right of benchtop (x=38..43, y=11..14)
    c.fill(38, 11, 43, 14, kuro[0])
    c.hspan(38, 43, 11, kuro[1])
    c.set(41, 13, steel[3])  # sink drain
    # Crisp 1px front bullnose highlight & dark drip edge (overhangs cabinets by 1px on left/right!)
    c.hspan(2, 45, 15, kuro[4])
    c.hspan(2, 45, 16, kuro[0])
    c.vspan(1, 10, 16, kuro[0])
    c.vspan(46, 10, 16, kuro[0])

    # --- Lab Apparatus on the Black Benchtop (protruding to y=2 for non-boxy skyline!) ---
    # 1. Left (x=5..12, y=2..13): Optical Compound Microscope (현미경)
    c.hspan(5, 12, 14, kuro[1])  # base shadow on black slab
    # Heavy white horseshoe base (x=5..11, y=12..13)
    c.fill(5, 12, 11, 13, coolwhite[4])
    c.hspan(6, 10, 12, white[6])
    c.set(8, 12, teal[5])        # illuminator mirror/LED glow under stage
    # Curved white C-arm spine on left (x=5..7, y=5..11)
    c.vspan(5, 6, 11, white[6])
    c.vspan(6, 5, 11, coolwhite[3])
    c.set(6, 10, steel[4])       # coarse focus knob
    # Black horizontal specimen stage (x=7..11, y=9) + glass slide
    c.hspan(6, 11, 9, kuro[1])
    c.hspan(8, 10, 9, glass[6])
    # Objective lens nosepiece (x=8..9, y=6..8) + angled black binocular eyepiece (y=2..5)
    c.fill(7, 5, 9, 6, coolwhite[5])
    c.set(8, 7, steel[5])
    c.set(9, 7, steel[3])
    c.set(9, 4, kuro[1])
    c.set(10, 3, kuro[2])
    c.set(11, 2, kuro[4])
    c.set(10, 2, kuro[1])

    # 2. Center-Left (x=15..26, y=4..14): Erlenmeyer Conical Flask & Round Boiling Flask (플라스크)
    # Tall Conical Erlenmeyer Flask with Glowing Emerald-Cyan Reagent (x=15..20, y=4..13)
    c.hspan(17, 18, 4, white[6])    # flared glass lip
    c.fill(17, 5, 18, 7, glass[5])  # narrow neck
    c.hspan(16, 19, 8, glass[5])    # upper cone
    c.hspan(16, 19, 9, glass[4])
    c.hspan(15, 20, 10, teal[5])    # bright liquid meniscus
    c.fill(15, 11, 20, 12, teal[4])
    c.hspan(15, 20, 13, teal[2])
    c.set(16, 11, white[6])         # specular glass highlight
    c.set(17, 10, white[6])

    # Round-Bottom Flask on Cork Ring with Magenta/Ruby Solution (x=22..26, y=6..13)
    c.hspan(24, 24, 6, white[6])
    c.vspan(24, 7, 8, glass[5])
    c.fill(22, 9, 26, 12, pink[3])
    c.hspan(23, 25, 9, glass[5])    # air space at top of bulb
    c.hspan(22, 26, 10, pink[5])    # liquid surface
    c.set(23, 10, white[6])
    c.hspan(23, 25, 13, cedar[3])   # cork stand ring

    # 3. Center-Right (x=28..36, y=6..13): Test-Tube Rack with 4 Colorful Test Tubes (시험관 꽂이)
    # Rack end posts & bottom/mid bars (cedar/steel lab rack)
    c.vspan(28, 8, 13, cedar[4])
    c.vspan(36, 8, 13, cedar[2])
    c.hspan(28, 36, 9, cedar[5])
    c.hspan(28, 36, 13, cedar[3])
    # 4 upright glass test tubes at x=29, 31, 33, 35
    tube_liquids = [(29, blue[4]), (31, orange[5]), (33, green[4]), (35, red[4])]
    for tx, lcol in tube_liquids:
        c.set(tx, 6, white[6])      # glass tube rim
        c.vspan(tx, 7, 9, glass[5])
        c.vspan(tx, 10, 12, lcol)

    # 4. Far Right (x=40..44, y=5..12): Chrome Gooseneck Lab Faucet over Sink Basin
    c.vspan(43, 6, 11, steel[5])
    c.vspan(44, 6, 11, steel[3])
    c.hspan(41, 43, 5, white[6])    # high swan-neck arch
    c.vspan(40, 6, 8, steel[5])     # downward nozzle spout over sink
    c.set(44, 10, blue[4])          # cold water tap wing

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()

    builders = [
        ("mc-in-opus-arcade-racing-cabinet", (32, 48), draw_arcade_racing_cabinet),
        ("mc-in-opus-manga-booth", (32, 48), draw_manga_booth),
        ("mc-in-opus-park-stall-lines", (32, 48), draw_park_stall_lines),
        ("mc-in-opus-train-cab-console", (32, 64), draw_train_cab_console),
        ("mc-in-opus-museum-velvet-rope", (48, 16), draw_museum_velvet_rope),
        ("mc-in-opus-arcade-prize-counter", (48, 32), draw_arcade_prize_counter),
        ("mc-in-opus-cafe-maid-stage", (48, 32), draw_cafe_maid_stage),
        ("mc-in-opus-cinema-concession", (48, 32), draw_cinema_concession),
        ("mc-in-opus-konbini-bento", (48, 32), draw_konbini_bento),
        ("mc-in-opus-lab-bench", (48, 32), draw_lab_bench),
    ]

    for item_id, expected_size, fn in builders:
        canvas = fn(ramps)
        assert (canvas.w, canvas.h) == expected_size, f"Size mismatch for {item_id}"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
