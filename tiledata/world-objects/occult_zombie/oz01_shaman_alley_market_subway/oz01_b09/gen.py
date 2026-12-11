#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b09.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b09
Title: 폐가·저주받은 한옥·오컬트 지하실 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult haunted hanok & cellar RPG top-down
             (distinct top plane + front vertical face, moody overcast top-left light,
              non-black colored dark outlines, grounded contact shadows; Class C flat decal)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w01-hnt-cab — 48x48px (3x3, Class A)
# 먼지·거미줄 쌓인 자개 고가구 장롱 — Eerie antique Korean mother-of-pearl
# wardrobe with one cracked door slightly ajar.
# ---------------------------------------------------------------------------
def make_hnt_cab() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    cha = R["cha"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    cwh = R["coolwhite"]
    kin = R["kinari"]
    yel = R["yellow"]
    red = R["red"]

    # Grounded bottom contact shadow (y=42..46)
    c.ellipse(23.5, 44.5, 19.5, 2.5, ink[0])
    c.rect(7, 42, 40, 45, ink[0])

    # Carved traditional Korean bracket feet (마대/족대, y=40..45)
    c.rect(7, 40, 40, 43, dwd[0])
    # Left & right corner feet
    c.rect(7, 41, 12, 44, dwd[0])
    c.rect(8, 41, 11, 43, dwd[2])
    c.px(8, 41, wod[3])
    c.rect(35, 41, 40, 44, dwd[0])
    c.rect(36, 41, 39, 43, dwd[1])
    # Scalloped apron cutout under center
    c.rect(14, 43, 33, 44, ink[0])
    c.hline(13, 34, 41, dwd[2])
    c.px(23, 41, cha[4])  # small brass apron ornament
    c.px(24, 41, cha[5])

    # --- 3/4 Top Horizontal Crown / Roof Plane (y=3..10, x=6..41) ---
    c.rect(6, 4, 41, 10, dwd[0])
    # Foreshortened dusty lacquered top surface (y=4..9)
    for y in range(4, 10):
        c.hline(8, 39, y, dwd[2] if y <= 6 else dwd[1])
    # Top-left rim light & front cornice lip
    c.hline(7, 40, 4, wod[2])
    c.hline(8, 30, 5, dwd[3])
    c.hline(6, 41, 9, wod[3])
    c.hline(6, 41, 10, dwd[0])
    # Thick grey dust patches settled on top plane
    c.hline(10, 18, 5, kin[1])
    c.hline(12, 16, 6, kin[2])
    c.hline(25, 34, 6, kin[1])
    c.hline(28, 33, 7, kin[2])
    c.px(21, 5, kin[1])
    # Old forgotten dusty ceramic medicine/ash jar tucked on top-left (x=10..14, y=1..6)
    c.rect(10, 2, 14, 6, dwd[0])
    c.rect(11, 3, 13, 5, kin[2])
    c.px(11, 3, kin[4])
    c.hline(11, 13, 2, red[2])  # faded red cloth stopper

    # --- Main Lacquered Wardrobe Front Body (x=7..40, y=11..40) ---
    c.rect(7, 11, 40, 40, dwd[0])
    c.rect(8, 11, 39, 39, kur[0])
    # Outer vertical stiles with lacquered highlight on left
    c.vline(8, 11, 39, dwd[3])
    c.vline(9, 11, 39, dwd[2])
    c.vline(38, 11, 39, dwd[1])
    c.vline(39, 11, 39, dwd[2])

    # --- Lower Chest Drawers (서랍 3칸, y=34..39) ---
    c.hline(8, 39, 34, dwd[3])
    c.hline(8, 39, 39, dwd[0])
    for dx0, dx1 in ((9, 18), (19, 28), (29, 38)):
        c.rect(dx0, 35, dx1, 38, dwd[1])
        c.hline(dx0, dx1, 35, dwd[2])
        c.vline(dx1, 35, 38, dwd[0])
        # Brass bat/ring drawer pull
        mx = (dx0 + dx1) // 2
        c.px(mx, 36, cha[6])
        c.px(mx + 1, 36, cha[4])
        c.px(mx, 37, cha[3])
    # Tiny mother-of-pearl flecks on drawer fronts
    c.px(11, 36, tel[4])
    c.px(21, 37, gls[5])
    c.px(36, 36, pnk[4])

    # --- Left Door (Closed, x=9..22, y=12..33) ---
    c.rect(9, 12, 22, 33, dwd[0])
    c.rect(10, 13, 21, 32, kur[0])
    c.frame(10, 13, 21, 32, dwd[2])
    # Glossy diagonal lacquer sheen
    c.line(11, 14, 15, 18, kur[1])
    c.line(11, 15, 14, 18, kur[1])

    # Iridescent Mother-of-Pearl (자개/나전칠기) Crane, Pine & Cloud Inlay on Left Door
    # Upper cloud & flying crane (y=15..21)
    c.px(12, 15, gls[5])
    c.px(13, 15, cwh[5])
    c.px(14, 16, tel[4])
    # Crane wings & neck
    c.px(16, 16, cwh[5])
    c.px(17, 17, gls[6])
    c.px(18, 17, tel[5])
    c.px(19, 16, pnk[4])
    c.px(17, 18, cwh[4])
    c.px(16, 19, tel[3])
    # Pine tree & plum blossoms below (y=22..30)
    c.vline(13, 25, 30, tel[3])
    c.px(14, 24, tel[4])
    c.px(12, 24, gls[5])
    c.px(15, 23, tel[5])
    c.px(16, 24, pnk[4])
    c.px(18, 26, gls[6])
    c.px(19, 25, pnk[5])
    c.px(17, 27, tel[4])
    c.px(14, 29, gls[4])
    c.px(15, 30, tel[4])
    # Jagged vertical crack splitting the left lacquer panel
    c.line(15, 14, 16, 20, dwd[0])
    c.line(16, 20, 14, 27, dwd[0])
    c.px(17, 21, wod[3])

    # --- Eerie Dark Gap Behind Ajar Right Door (x=23..25, y=12..33) ---
    c.rect(23, 12, 25, 33, ink[0])
    # Ghostly pale fingers & eerie red glint peeking from inside the dark gap!
    c.px(24, 18, red[3])
    c.px(24, 24, kin[3])
    c.px(24, 25, kin[4])
    c.px(23, 25, kin[2])

    # --- Right Door (Slightly Ajar & Projected Forward 1-2px, x=26..38, y=13..35) ---
    c.rect(25, 13, 38, 35, dwd[0])
    c.rect(26, 14, 37, 34, kur[0])
    c.frame(26, 14, 37, 34, dwd[2])
    c.vline(26, 14, 34, wod[3])  # ajar inner door edge catching top-left light!
    # Top edge thickness of the swung-forward right door
    c.hline(25, 38, 12, dwd[3])
    # Mother-of-pearl inlay on right door (pine, moon & crane, fractured)
    c.px(34, 16, cwh[5])
    c.px(35, 16, gls[6])
    c.px(34, 17, tel[5])
    c.px(35, 17, pnk[4])  # pearl full moon
    c.px(30, 19, gls[5])
    c.px(31, 19, cwh[5])
    c.px(32, 20, tel[4])
    c.px(29, 20, pnk[4])
    # Lower bamboo/plum pearl inlay
    c.vline(34, 25, 32, tel[3])
    c.px(33, 24, tel[5])
    c.px(35, 24, gls[5])
    c.px(31, 27, pnk[4])
    c.px(32, 28, cwh[4])
    c.px(30, 30, tel[4])
    c.px(33, 31, gls[5])
    # Crack across right door panel
    c.line(28, 16, 33, 23, dwd[0])
    c.line(33, 23, 31, 29, dwd[0])
    c.px(32, 22, dwd[3])

    # Brass Round Butterfly Lock Plate (경첩/앞바탕) split by ajar door
    # Left half on closed door (x=20..22, y=21..24)
    c.rect(20, 21, 22, 24, cha[4])
    c.px(21, 22, cha[6])
    c.px(22, 23, cha[3])
    # Right half on ajar door (shifted down 1px at x=26..28, y=22..25)
    c.rect(26, 22, 28, 25, cha[4])
    c.px(26, 23, cha[6])
    c.px(27, 24, cha[3])
    # Brass corner hinges
    for hy in (15, 30):
        c.px(9, hy, cha[4])
        c.px(10, hy, cha[5])
        c.px(38, hy + 1, cha[4])
        c.px(37, hy + 1, cha[3])

    # Torn Yellow Sealing Talisman (부적) broken across the ajar doors (y=15..20)
    # Left torn half on left door
    c.rect(19, 15, 22, 18, yel[3])
    c.px(20, 16, red[2])
    c.px(21, 17, red[2])
    # Right dangling half on ajar right door
    c.rect(26, 16, 28, 20, yel[4])
    c.px(27, 17, red[2])
    c.px(27, 19, red[1])

    # --- Cobwebs (거미줄) Draped Across Top-Right Corner & Bottom-Left Foot ---
    # Top-right cobweb spanning crown to side wall (x=33..42, y=4..17)
    c.line(34, 4, 41, 15, kin[2])
    c.line(37, 4, 41, 11, cwh[3])
    c.line(32, 8, 40, 12, kin[2])
    c.px(38, 7, cwh[4])
    c.px(36, 9, cwh[3])
    c.px(39, 9, kin[3])
    c.px(40, 13, kin[2])
    # Bottom-left dusty cobweb spanning foot to floor (x=6..12, y=38..43)
    c.line(7, 38, 12, 43, kin[1])
    c.line(7, 40, 10, 43, kin[2])
    c.px(8, 40, cwh[2])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-hnt-mir — 32x48px (2x3, Class A)
# 금 가고 얼룩진 대형 전신 거울 — Tarnished wood-framed standing mirror
# spider-webbed with dark cracks.
# ---------------------------------------------------------------------------
def make_hnt_mir() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    gls = R["glass"]
    til = R["tile"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    cha = R["cha"]
    kin = R["kinari"]
    yel = R["yellow"]
    red = R["red"]
    brk = R["brick"]
    mos = R["moss"]

    # Grounded bottom shadow (y=42..46)
    c.ellipse(15.5, 44.5, 12.5, 2.3, ink[0])

    # --- Trestle Side Posts & Splayed 3/4 Feet (x=4..27, y=16..45) ---
    # Lower cross-stretcher bar connecting posts (y=39..41)
    c.rect(6, 39, 25, 41, dwd[0])
    c.hline(7, 24, 39, wod[2])
    c.hline(7, 24, 40, dwd[2])

    # Left & right vertical trestle posts
    for px0, lit in ((5, True), (25, False)):
        c.rect(px0, 16, px0 + 1, 42, dwd[0])
        c.vline(px0, 17, 41, wod[3] if lit else dwd[2])
        c.vline(px0 + 1, 17, 41, dwd[2] if lit else dwd[1])
        # Turned post finial knob at y=15..16
        c.rect(px0, 14, px0 + 1, 16, dwd[0])
        c.px(px0, 15, wod[4] if lit else wod[2])
        # Splayed 3/4 front & back feet (y=41..45)
        c.rect(px0 - 1, 41, px0 + 2, 43, dwd[0])
        c.px(px0 - 1, 42, wod[2])  # back foot
        c.rect(px0, 43, px0 + 1, 45, dwd[0])  # front projecting foot
        c.px(px0, 43, wod[3] if lit else dwd[2])
        c.px(px0, 44, dwd[2])

    # Brass side tilt-pivot screws at y=22
    c.px(4, 22, cha[5])
    c.px(5, 22, cha[6])
    c.px(26, 22, cha[4])
    c.px(27, 22, cha[3])

    # --- Standing Mirror Arched Wooden Frame (x=7..24, y=3..38) ---
    # 3/4 top arched crown crest with visible top thickness plane (y=2..7)
    c.rect(10, 2, 21, 5, dwd[0])
    c.rect(8, 4, 23, 7, dwd[0])
    # Top thickness surface (lit from top-left + dusty film)
    c.hline(11, 20, 3, wod[4])
    c.hline(9, 22, 4, wod[3])
    c.hline(12, 17, 3, kin[2])  # settled dust on crown
    # Front carved scroll motif on crown header (y=5..6)
    c.hline(9, 22, 5, dwd[3])
    c.hline(9, 22, 6, dwd[1])
    c.px(15, 5, cha[5])
    c.px(16, 5, cha[4])
    c.px(13, 5, wod[4])
    c.px(18, 5, wod[3])

    # Main mirror box frame (x=7..24, y=7..38)
    c.rect(7, 7, 24, 38, dwd[0])
    c.frame(8, 7, 23, 37, dwd[3])
    c.vline(8, 7, 37, wod[3])   # left outer bevel lit
    c.hline(8, 23, 37, dwd[1])  # bottom frame rail
    c.frame(9, 8, 22, 36, dwd[1])
    # Damp mildew / rot tarnish on lower frame
    c.px(8, 34, mos[1])
    c.px(8, 35, mos[0])
    c.px(23, 35, mos[0])
    c.px(22, 36, mos[1])

    # --- Tarnished & Stained Mirror Glass (x=10..21, y=9..35) ---
    for y in range(9, 36):
        for x in range(10, 22):
            # Moody cold dark blue-teal vertical gradient
            if y < 15:
                col = gls[2] if (x + y) < 28 else gls[1]
            elif y < 26:
                col = til[1] if x < 16 else gls[1]
            else:
                col = gls[0] if x > 14 else til[0]
            c.px(x, y, col)

    # Inner shadow cast by top & left wood molding onto mirror glass
    c.hline(10, 21, 9, ink[0])
    c.vline(10, 9, 35, ink[1])

    # Eerie blurred ghostly pale face & dark shoulders reflection inside glass (x=12..18, y=13..26)
    c.rect(13, 19, 17, 25, til[0])  # dark slumped shoulders silhouette
    c.rect(12, 21, 18, 26, ink[1])
    c.rect(14, 14, 16, 18, til[3])  # pale cold face blur
    c.px(15, 14, gls[4])
    c.px(14, 16, ink[0])            # hollow left eye socket
    c.px(16, 16, ink[0])            # hollow right eye socket
    c.px(15, 18, ink[1])            # silent open mouth

    # Mercury desilvering rot & dark crimson stain along glass edges
    c.px(11, 10, kur[2])
    c.px(11, 11, kur[1])
    c.px(20, 10, kur[1])
    c.px(21, 11, kur[0])
    c.rect(10, 32, 12, 35, kur[1])
    c.px(13, 34, kur[2])
    c.px(20, 33, brk[1])  # eerie dried dark-red smudge near bottom-right corner
    c.px(21, 34, brk[0])
    c.px(19, 35, brk[1])

    # --- Spider-Web Cracks Radiating from Impact Point (17, 21) ---
    # Concentric web rings fragments
    c.px(16, 19, gls[5])
    c.px(18, 19, ink[0])
    c.px(19, 21, gls[5])
    c.px(17, 23, ink[0])
    c.px(15, 22, gls[4])
    # Primary dark radial fracture lines + sharp bright glass edge highlights
    c.line(17, 21, 11, 12, ink[0])
    c.line(16, 21, 11, 13, gls[5])
    c.line(17, 21, 21, 13, ink[0])
    c.px(19, 16, gls[6])
    c.px(20, 14, gls[5])
    c.line(17, 21, 21, 25, ink[0])
    c.px(19, 24, gls[5])
    c.line(17, 21, 11, 29, ink[0])
    c.line(17, 22, 12, 29, gls[4])
    c.line(17, 21, 18, 34, ink[0])
    c.px(18, 28, gls[5])
    c.px(17, 31, gls[4])
    # Bright shattered impact center
    c.px(17, 21, cwh[5])
    c.px(18, 21, gls[6])
    c.px(17, 20, ink[0])

    # Crooked Faded Yellow Sealing Talisman stuck on top-right frame corner (x=19..23, y=7..13)
    c.rect(19, 7, 22, 12, yel[3])
    c.vline(19, 7, 11, yel[4])
    c.px(22, 12, dwd[1])  # curled corner
    c.px(20, 8, red[2])
    c.px(21, 9, red[1])
    c.px(20, 10, red[2])
    c.px(21, 11, red[2])

    # Cobweb between lower mirror frame and left trestle leg (x=6..11, y=36..40)
    c.line(7, 36, 11, 40, kin[2])
    c.px(7, 38, cwh[3])
    c.px(9, 38, kin[1])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-hnt-tv — 32x32px (2x2, Class A)
# 치직거리는 노이즈 켜진 구형 브라운관 TV — Old chunky CRT television on a
# low cabinet glowing eerie pale static white.
# ---------------------------------------------------------------------------
def make_hnt_tv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    til = R["tile"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    red = R["red"]
    kin = R["kinari"]

    # Ground shadow + eerie cold pale static glow spilled onto floor in front (y=27..30)
    c.ellipse(15.5, 28.5, 12.5, 2.2, ink[0])
    c.hline(9, 19, 29, gls[1])
    c.hline(11, 17, 29, gls[2])
    c.hline(12, 16, 30, gls[1])

    # Trailing unplugged/frayed antenna cable on floor right (x=25..29, y=26..28)
    c.px(25, 26, kur[1])
    c.px(26, 27, kur[2])
    c.px(27, 28, kur[1])
    c.px(28, 28, stl[4])

    # --- Low Wooden TV Stand / Cabinet (TV 다이, x=4..26, y=19..28) ---
    # Short cabinet legs (y=27..29)
    c.rect(5, 27, 7, 29, dwd[0])
    c.px(6, 28, dwd[2])
    c.rect(23, 27, 25, 29, dwd[0])
    c.px(24, 28, dwd[1])

    # 3/4 Top shelf ledge visible around CRT footprint (x=4..26, y=19..21)
    c.rect(4, 19, 26, 27, dwd[0])
    c.hline(5, 25, 19, wod[3])
    c.hline(5, 25, 20, wod[4])
    # Cold static light reflected onto front-center cabinet lip!
    c.hline(8, 19, 20, gls[4])
    c.hline(10, 17, 20, cwh[4])

    # Cabinet front body with twin smoked-glass/wood doors (y=21..26)
    c.rect(5, 21, 25, 26, dwd[1])
    c.vline(5, 21, 26, wod[2])
    # Left compartment (x=6..14): old VHS player / cassette stack
    c.rect(6, 22, 14, 25, ink[0])
    c.rect(7, 23, 13, 24, kur[2])
    c.px(8, 23, red[3])     # tiny dim VCR standby dot
    c.px(11, 23, cwh[3])    # VHS label spine
    c.px(12, 23, cwh[2])
    # Center divider & right wooden door (x=16..24)
    c.vline(15, 21, 26, dwd[2])
    c.rect(16, 22, 24, 25, dwd[2])
    c.frame(16, 22, 24, 25, dwd[0])
    c.px(17, 23, cha[5])    # tiny brass door knob

    # --- Rabbit-Ear V-Antenna on Top (안테나, y=1..6) ---
    c.line(15, 5, 9, 1, stl[3])
    c.px(9, 1, stl[5])
    # Right antenna rod bent crookedly
    c.line(16, 5, 20, 2, stl[3])
    c.line(20, 2, 23, 3, stl[4])
    c.px(23, 3, stl[6])
    # Antenna base pod (x=14..17, y=5..6)
    c.rect(14, 5, 17, 6, kur[0])
    c.hline(14, 16, 5, kur[3])

    # --- Chunky 3/4 CRT Television Housing (x=5..25, y=5..20) ---
    # Rear cathode-ray tube hump peeking at back-top (x=9..21, y=5..7)
    c.rect(9, 5, 21, 7, ink[0])
    c.hline(10, 20, 6, kur[2])
    # 3/4 Top plane of TV casing (x=6..24, y=6..9)
    c.rect(5, 7, 25, 20, ink[0])
    c.rect(6, 7, 24, 9, kur[3])
    c.hline(6, 23, 7, kur[4])  # top-left overcast highlight
    # Top ventilation grille slots + dust patch
    for vx in (8, 10, 12, 19, 21):
        c.px(vx, 8, ink[0])
    c.hline(20, 23, 7, kin[2])  # dust on right top corner

    # Front bezel & faux-wood side cheeks (x=6..24, y=9..19)
    c.rect(6, 9, 24, 19, kur[1])
    c.vline(6, 9, 19, wod[3])   # vintage woodgrain side trim left
    c.vline(24, 9, 19, wod[1])  # vintage woodgrain side trim right
    c.hline(7, 23, 9, kur[4])   # upper bezel edge

    # Right control panel: rotary VHF/UHF channel dials, speaker grille & red LED (x=21..23, y=10..18)
    c.rect(21, 10, 23, 18, kur[0])
    # Upper VHF dial
    c.rect(21, 11, 22, 12, stl[3])
    c.px(21, 11, stl[5])
    # Lower UHF dial
    c.rect(21, 14, 22, 15, stl[2])
    c.px(22, 14, stl[4])
    # Speaker dots & glowing power indicator
    c.px(21, 17, kur[2])
    c.px(23, 17, kur[2])
    c.px(22, 18, red[4])  # red power LED

    # --- Glowing Static-Snow 4:3 CRT Glass Screen (x=7..19, y=10..18) ---
    # Inner recessed bezel catching bright pale static spill
    c.frame(7, 10, 19, 18, gls[4])
    c.hline(8, 18, 18, cwh[4])
    c.vline(7, 10, 18, gls[5])

    # deterministic static snow matrix + eerie dark ghostly silhouette/ring in center!
    static_rows = [
        [5, 3, 6, 4, 5, 2, 6, 5, 3, 6, 4],
        [3, 6, 4, 5, 1, 0, 1, 4, 6, 3, 5],
        [6, 4, 5, 1, 0, 2, 0, 1, 5, 6, 4],
        [4, 5, 2, 0, 3, 0, 3, 0, 2, 4, 6],
        [5, 6, 4, 1, 0, 0, 0, 1, 6, 3, 5],
        [3, 4, 6, 3, 1, 0, 1, 3, 5, 6, 4],
        [6, 5, 3, 6, 4, 2, 5, 6, 4, 5, 3],
    ]
    for dy, row in enumerate(static_rows):
        sy = 11 + dy
        for dx, lvl in enumerate(row):
            sx = 8 + dx
            if lvl == 6:
                col = wht[6]
            elif lvl == 5:
                col = cwh[5]
            elif lvl == 4:
                col = gls[6]
            elif lvl == 3:
                col = cwh[3]
            elif lvl == 2:
                col = gls[4]
            elif lvl == 1:
                col = til[2]
            else:
                # Eerie dark static void / Ring-like silhouette / shadowy face inside snow!
                col = til[0] if (dx + dy) % 2 == 0 else gls[1]
            c.px(sx, sy, col)

    # Rounded dark CRT corner vignette pixels + bright horizontal scanline bar
    for cx_p, cy_p in ((8, 11), (18, 11), (8, 17), (18, 17)):
        c.px(cx_p, cy_p, gls[3])
    c.hline(9, 17, 13, wht[6])  # bright rolling horizontal sync glitch bar!
    c.px(12, 13, til[1])
    c.px(14, 13, til[1])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-hnt-doll — 32x32px (2x2, Class A)
# 섬뜩한 인형·부적 붙은 봉인 나무 상자 — Chain-wrapped dark cedar box
# plastered with faded red-inked yellow sealing talismans.
# ---------------------------------------------------------------------------
def make_hnt_doll() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    wod = R["wood"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    red = R["red"]
    brk = R["brick"]
    kin = R["kinari"]
    cha = R["cha"]
    aka = R["aka"]
    nav = R["navy"]

    # Grounded contact shadow (y=26..30)
    c.ellipse(15.5, 28.2, 13.0, 2.5, ink[0])

    # --- Heavy Dark Cedar Sealing Chest / Box (x=4..27, y=9..28) ---
    c.rect(4, 9, 27, 27, dwd[0])

    # 3/4 Top Lid Plane (x=5..26, y=9..15)
    for y in range(10, 16):
        tone = ced[2] if y in (10, 11, 13, 14) else dwd[2]  # horizontal cedar plank seams
        c.hline(5, 26, y, tone)
    c.hline(5, 25, 10, ced[3])  # top-left rim light on cedar lid
    c.hline(5, 26, 15, ced[4])  # front lid bevel edge
    c.hline(4, 27, 16, dwd[0])  # deep shadow under lid lip

    # Front Vertical Cedar Face (x=5..26, y=17..26)
    for y in range(17, 27):
        tone = wod[2] if y not in (20, 24) else dwd[1]
        c.hline(5, 26, y, tone)
    # Dark moisture & ominous dried-blood seepage stain along bottom-right seam
    c.rect(18, 23, 25, 26, dwd[1])
    c.px(20, 24, brk[1])
    c.px(21, 25, brk[0])
    c.px(22, 25, brk[1])

    # Iron Corner Brackets reinforcing the cedar box
    for bx in (5, 25):
        c.rect(bx, 10, bx + 1, 11, stl[2])
        c.rect(bx, 15, bx + 1, 17, stl[3])
        c.rect(bx, 25, bx + 1, 26, stl[1])
    c.px(5, 15, stl[4])

    # --- Plastered Yellow Korean Sealing Talismans (부적) ---
    # 1) Front-left vertical talisman crossing lid seam (x=7..10, y=15..23)
    c.rect(7, 15, 10, 23, yel[3])
    c.vline(7, 15, 22, yel[4])
    c.px(10, 23, dwd[1])  # torn corner
    for ty in (16, 18, 20, 22):
        c.px(8, ty, red[2])
        c.px(9, ty - 1 if ty > 16 else ty, red[1])

    # 2) Front-right angled/overlapping talismans (x=20..24, y=16..23)
    c.rect(20, 16, 23, 22, yel[4])
    c.rect(22, 18, 24, 23, yel[2])
    c.px(21, 17, red[2])
    c.px(21, 19, red[1])
    c.px(22, 20, red[2])
    c.px(23, 21, red[1])

    # 3) Flat talisman pasted across 3/4 top lid right side (x=18..23, y=11..13)
    c.rect(18, 11, 23, 13, yel[4])
    c.hline(19, 22, 12, red[2])
    c.px(20, 11, red[1])

    # 4) Fallen peeled talisman on ground front-left (x=3..6, y=27..28)
    c.rect(3, 27, 6, 28, yel[2])
    c.px(4, 27, red[2])

    # --- Heavy Rusted Iron Chains & Padlock Cinched Around Box ---
    # Left & right vertical/diagonal chain wraps across top plane & front face
    # Chain 1: top-back (11,9) -> front lip (13,16) -> bottom (13,27)
    c.line(11, 9, 13, 15, stl[2])
    for cy in range(10, 16, 2):
        c.px(12, cy, stl[4])
    for cy in range(16, 27):
        c.px(13, cy, stl[1] if cy % 2 == 0 else stl[4])
        c.px(14, cy, ink[0] if cy % 2 == 0 else stl[2])
    # Chain 2: top-back (21,9) -> front lip (18,16) -> bottom (18,27)
    c.line(21, 9, 18, 15, stl[2])
    for cy in range(10, 16, 2):
        c.px(19, cy, stl[4])
    for cy in range(16, 27):
        c.px(18, cy, stl[4] if cy % 2 == 0 else stl[1])
        c.px(19, cy, stl[2] if cy % 2 == 0 else ink[0])
    # Horizontal cross-chain across front face (y=19..20)
    for cx_p in range(5, 27):
        c.px(cx_p, 19, stl[3] if cx_p % 2 == 0 else stl[1])
        c.px(cx_p, 20, ink[0] if cx_p % 2 == 0 else aka[2])  # rust underside

    # Heavy rusted padlock clamping the chains at front center (x=14..17, y=19..24)
    c.frame(15, 18, 16, 20, stl[4])
    c.rect(14, 20, 17, 24, ink[0])
    c.rect(15, 20, 16, 23, cha[4])
    c.px(15, 20, cha[6])
    c.px(16, 22, aka[2])  # keyhole & rust

    # --- Eerie Cursed Korean Doll Bound Atop Left Side of Lid (x=6..15, y=2..14) ---
    # Seated tattered red/navy hanbok skirt & torso (x=7..14, y=9..14)
    c.rect(7, 9, 14, 14, ink[0])
    c.rect(8, 10, 13, 13, brk[2])  # faded crimson chima skirt
    c.px(9, 11, brk[3])
    c.px(10, 10, nav[2])           # dark navy jeogori top
    c.px(11, 10, nav[3])
    # Pale porcelain/cloth hands resting limp on lid
    c.px(7, 12, kin[4])
    c.px(14, 12, kin[3])
    # Red shamanic binding thread + iron chain link across doll's torso
    c.hline(8, 13, 12, red[3])
    c.px(10, 12, stl[4])

    # Doll head: dark bobbed hair + cracked pale face + hollow eerie eyes (x=7..14, y=2..9)
    c.rect(7, 2, 14, 9, ink[0])
    c.rect(8, 3, 13, 5, kur[0])    # dark straight bangs
    c.px(9, 3, kur[2])             # cold sheen on hair
    c.vline(8, 5, 8, kur[0])       # side hair locks
    c.vline(13, 5, 8, kur[0])
    # Pale cracked porcelain face (x=9..12, y=5..8)
    c.rect(9, 5, 12, 8, kin[4])
    c.px(9, 5, kin[5])
    # Hollow dark eyes (one weeping a tiny red tear / blood glint!)
    c.px(9, 6, ink[0])
    c.px(12, 6, ink[0])
    c.px(12, 7, red[2])            # eerie red tear streak
    c.px(10, 5, kur[2])            # hairline porcelain crack across forehead
    c.px(10, 6, kur[1])
    # Tiny paper forehead talisman strip on doll
    c.vline(11, 3, 5, yel[4])
    c.px(11, 4, red[2])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-hnt-alt — 48x48px (3x3, Class A)
# 지하실 금지된 강령술 촛불·원진 제단 — Dim cellar table strewn with melted
# black candles, skull, and tattered occult grimoire.
# ---------------------------------------------------------------------------
def make_hnt_alt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    red = R["red"]
    brk = R["brick"]
    mpl = R["maple"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    kin = R["kinari"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    stl = R["steel"]

    # Grounded cellar floor contact shadow (y=41..46)
    c.ellipse(23.5, 43.8, 20.5, 2.8, ink[0])

    # --- Heavy Dark Wood Cellar Ritual Table Legs & Lower Stretcher (y=26..44) ---
    # Back inner legs (darker depth cues at x=9..11 and x=36..38)
    c.rect(9, 28, 11, 40, ink[0])
    c.vline(10, 29, 39, dwd[1])
    c.rect(36, 28, 38, 40, ink[0])
    c.vline(37, 29, 39, dwd[1])

    # Lower wooden cross-shelf between legs (x=8..39, y=35..38)
    c.rect(8, 35, 39, 38, dwd[0])
    c.hline(9, 38, 36, dwd[2])
    c.hline(9, 38, 37, dwd[1])
    # Ritual ash jar & bone bundle tucked under altar shelf
    c.rect(13, 32, 17, 36, ink[0])
    c.rect(14, 33, 16, 35, stl[2])
    c.px(14, 33, stl[4])
    c.hline(29, 33, 35, kin[2])  # old pale bone on lower shelf

    # Front sturdy turned wooden legs (left x=5..8, right x=39..42, y=26..44)
    for lx in (5, 39):
        c.rect(lx, 26, lx + 3, 44, dwd[0])
        c.vline(lx + 1, 27, 43, wod[3] if lx == 5 else wod[2])
        c.vline(lx + 2, 27, 43, dwd[2] if lx == 5 else dwd[1])
        # Turned leg ring notches
        c.hline(lx + 1, lx + 2, 31, dwd[0])
        c.hline(lx + 1, lx + 2, 39, dwd[0])

    # Front wooden apron under tabletop (x=8..39, y=26..30)
    c.rect(8, 26, 39, 30, dwd[0])
    c.rect(9, 27, 38, 29, dwd[2])
    c.hline(9, 38, 29, dwd[1])

    # --- 3/4 Tabletop Plane (x=4..43, y=13..26) ---
    c.rect(4, 13, 43, 26, dwd[0])
    for y in range(14, 25):
        plank = wod[2] if y in (14, 15, 18, 19, 22, 23) else dwd[2]
        c.hline(5, 42, y, plank)
    # Plank seams & top-left rim light
    c.hline(5, 42, 14, wod[3])
    c.hline(5, 42, 17, dwd[1])
    c.hline(5, 42, 21, dwd[1])
    c.hline(4, 43, 25, wod[3])  # front table thickness bevel

    # --- Tattered Dark Crimson Ritual Runner Cloth (x=15..32, y=14..38) ---
    # Cloth across 3/4 tabletop
    c.rect(16, 14, 31, 25, brk[0])
    c.rect(17, 14, 30, 25, brk[2])
    c.vline(17, 14, 25, red[2])
    c.vline(30, 14, 25, red[1])
    # Hanging tattered front banner draping over table edge (x=16..31, y=25..37)
    c.rect(16, 25, 31, 35, ink[0])
    c.rect(17, 25, 30, 34, brk[1])
    c.hline(17, 30, 25, red[2])  # cloth fold highlight at table lip
    # Jagged torn bottom fringe (y=34..37)
    for fx, fh in ((17, 36), (19, 35), (21, 37), (23, 35), (25, 37), (28, 36), (30, 35)):
        c.vline(fx, 34, fh, brk[0])
        c.px(fx, fh - 1, brk[2])
    # Pale embroidered occult eye/pentagram sigil on hanging cloth front (y=28..33)
    c.frame(21, 28, 26, 32, cha[5])
    c.px(23, 30, yel[5])
    c.px(24, 30, red[3])
    c.px(22, 29, cha[6])
    c.px(25, 31, cha[6])

    # Chalk & crimson ritual circle inscribed across tabletop center (cx=23.5, cy=19.0)
    c.ellipse_ring(23.5, 19.0, 11.0, 4.5, 9.6, 3.5, cwh[3])
    c.line(15, 18, 31, 20, red[2])
    c.line(17, 21, 29, 16, red[2])

    # --- Weathered Human Skull at Center-Back of Altar (x=20..27, y=7..16) ---
    c.rect(20, 8, 27, 15, ink[0])
    c.ellipse(23.5, 10.5, 3.6, 3.2, ink[0])
    c.ellipse(23.5, 10.5, 2.7, 2.3, kin[4])
    c.hline(22, 24, 9, crm[5])   # top-left cranium highlight
    # Cheekbones & jaw teeth
    c.rect(21, 12, 26, 14, kin[3])
    c.hline(22, 25, 15, kin[2])  # teeth row
    c.px(23, 15, ink[1])
    c.px(25, 15, ink[1])
    # Dark eye sockets (one glowing with an eerie crimson spirit pinpoint!) & nasal hole
    c.rect(21, 11, 22, 12, ink[0])
    c.rect(25, 11, 26, 12, ink[0])
    c.px(25, 11, red[3])         # eerie red ember inside right eye socket
    c.px(23, 13, ink[0])         # nasal cavity
    # Crimson blood/cinnabar mark painted on skull forehead
    c.px(23, 9, red[2])
    c.px(23, 10, red[3])

    # --- Open Tattered Occult Grimoire (주술 고서, x=9..20, y=17..24) ---
    c.rect(9, 18, 20, 24, dwd[0])  # dark leather cover
    # Left & right yellowed parchment pages
    c.rect(10, 18, 14, 22, yel[4])
    c.rect(15, 18, 19, 22, yel[3])
    c.vline(14, 18, 23, dwd[2])    # book spine crease
    c.hline(10, 14, 23, yel[2])    # page block thickness
    c.hline(15, 19, 23, yel[1])
    # Red pentagram diagram & black ink lines on open pages
    c.px(11, 19, red[2])
    c.px(12, 20, red[3])
    c.px(13, 19, red[2])
    c.px(12, 21, red[1])
    c.hline(16, 18, 19, ink[1])
    c.hline(16, 18, 21, ink[1])
    # Dangling crimson bookmark ribbon over table front edge
    c.vline(14, 23, 28, red[2])
    c.px(14, 28, red[3])

    # --- Sacrificial Brass Bowl & Ritual Dagger on Right (x=27..35, y=18..23) ---
    c.ellipse(30.5, 20.5, 3.2, 2.0, ink[0])
    c.ellipse(30.5, 20.0, 2.3, 1.2, cha[5])
    c.hline(29, 31, 20, red[1])    # dark ritual blood/ink inside bowl
    c.px(30, 20, red[3])
    # Ritual dagger beside bowl
    c.line(33, 22, 37, 19, stl[5])
    c.px(32, 23, cha[5])           # brass hilt
    c.px(35, 20, red[2])           # bloodstain on blade

    # --- Melted Black Wax Candles & Dripping Wax Icicles ---
    # Helper for black wax candle clusters (x, base_y, height)
    candles = [
        (8, 18, 7),    # front-left tall black candle
        (11, 16, 9),   # back-left tallest black candle
        (14, 17, 5),   # left stub candle
        (34, 16, 9),   # back-right tall black candle
        (37, 18, 6),   # mid-right black candle
        (39, 22, 5),   # front-right corner stub candle
    ]
    for cx_p, by, ch in candles:
        ty = by - ch
        # Pooled melted black wax puddle at base
        c.hline(cx_p - 2, cx_p + 2, by, kur[1])
        c.hline(cx_p - 1, cx_p + 1, by + 1, kur[0])
        # Black wax body
        c.rect(cx_p - 1, ty, cx_p + 1, by, ink[0])
        c.vline(cx_p - 1, ty + 1, by - 1, kur[3])  # cold wax rim highlight
        c.vline(cx_p, ty + 1, by - 1, kur[1])
        c.px(cx_p, ty, kur[4])                     # concave wax cup rim
        # Eerie flickering flame (white-yellow core + sickly orange-red tip)
        c.px(cx_p, ty - 1, yel[5])
        c.px(cx_p, ty - 2, aka[6])
        c.px(cx_p, ty - 3, aka[4])
        c.px(cx_p - 1, ty - 1, cha[5])             # subtle warm glow halo pixel

    # Melted black wax drips hanging off front table edge (x=8, 9, 38, 39, y=25..29)
    c.vline(8, 25, 28, kur[2])
    c.vline(9, 25, 27, kur[1])
    c.vline(39, 25, 29, kur[2])
    c.vline(38, 25, 27, kur[1])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-hnt-clk — 32x48px (2x3, Class A)
# 멈춰 선 낡은 괘종시계(유리 파손) — Tall weathered pendulum grandfather
# clock frozen at midnight with cracked glass.
# ---------------------------------------------------------------------------
def make_hnt_clk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    kin = R["kinari"]
    kur = R["kuro"]
    mos = R["moss"]

    # Grounded shadow + shattered glass shards glinting on floor in front (y=43..46)
    c.ellipse(15.5, 44.5, 11.5, 2.3, ink[0])
    c.px(9, 45, gls[6])
    c.px(10, 45, gls[4])
    c.px(19, 46, cwh[5])
    c.px(21, 45, gls[5])

    # --- Lower Base Plinth & Bracket Feet (x=7..24, y=36..44) ---
    c.rect(7, 36, 24, 43, dwd[0])
    # Bracket feet left & right
    c.rect(7, 42, 10, 44, dwd[0])
    c.px(8, 43, wod[2])
    c.rect(21, 42, 24, 44, dwd[0])
    c.px(22, 43, dwd[2])
    c.rect(11, 43, 20, 44, ink[0])  # recessed shadow between feet
    # Molded base cabinet panel
    c.hline(7, 24, 36, wod[3])      # 3/4 plinth top ledge
    c.rect(8, 37, 23, 42, dwd[2])
    c.vline(8, 37, 42, wod[3])
    c.frame(10, 38, 21, 41, dwd[0])
    c.rect(11, 39, 20, 40, wod[2])
    c.px(9, 41, mos[1])             # damp rot at bottom-left corner
    c.px(22, 41, mos[0])

    # --- Top Crown Finials & 3/4 Stepped Hood Roof (x=7..24, y=1..19) ---
    # Three turned wooden spires/finials at left (8), center (15..16), right (23)
    for fx in (8, 23):
        c.vline(fx, 3, 5, dwd[0])
        c.px(fx, 4, wod[4] if fx == 8 else wod[2])
    c.rect(15, 1, 16, 5, dwd[0])
    c.px(15, 2, cha[6])             # tarnished brass center finial spire
    c.px(15, 3, wod[4])
    c.px(16, 3, dwd[2])

    # 3/4 Top Hood Plane (x=7..24, y=4..8)
    c.rect(7, 5, 24, 19, dwd[0])
    c.rect(8, 5, 23, 7, wod[3])
    c.hline(8, 22, 5, ced[4])       # top-left crown edge highlight
    c.hline(10, 15, 6, kin[2])      # dust layer accumulated on top hood
    c.hline(18, 22, 6, kin[1])
    c.hline(7, 24, 8, wod[4])       # stepped cornice overhang lip

    # Hood Side Columns & Dial Housing (x=8..23, y=9..18)
    c.rect(8, 9, 23, 18, dwd[2])
    c.vline(8, 9, 18, wod[3])       # left turned hood column
    c.vline(9, 9, 18, dwd[1])
    c.vline(22, 9, 18, dwd[1])      # right hood column
    c.vline(23, 9, 18, dwd[2])

    # Brass spandrel dial plate (x=10..21, y=9..18)
    c.rect(10, 9, 21, 18, dwd[0])
    for sx, sy in ((11, 10), (20, 10), (11, 17), (20, 17)):
        c.px(sx, sy, cha[5])

    # Circular Aged Clock Face (cx=15.5, cy=13.5, r=4.3)
    c.ellipse(15.5, 13.5, 4.4, 4.3, yel[4])
    c.ellipse(15.5, 13.5, 3.4, 3.3, crm[5])
    # Cardinal hour ticks (12, 3, 6, 9)
    c.px(15, 10, ink[1])
    c.px(16, 10, ink[1])
    c.px(19, 13, ink[1])
    c.px(15, 17, ink[1])
    c.px(12, 13, ink[1])
    # FROZEN AT MIDNIGHT (12:00) — both hour & minute hands locked straight up!
    c.vline(15, 10, 14, ink[0])
    c.vline(16, 11, 13, ink[0])
    c.px(15, 14, cha[6])            # brass center pin
    # Diagonal crack across clock dial glass
    c.line(12, 11, 19, 16, gls[5])
    c.px(14, 12, ink[1])
    c.px(18, 15, cwh[5])

    # --- Tall Waist Cabinet with Shattered Glass Door (x=8..23, y=19..35) ---
    c.hline(7, 24, 19, wod[3])      # hood-to-waist molding ledge
    c.rect(8, 20, 23, 35, dwd[0])
    c.vline(8, 20, 35, wod[3])      # left waist stile
    c.vline(9, 20, 35, dwd[2])
    c.vline(22, 20, 35, dwd[1])     # right waist stile
    c.vline(23, 20, 35, dwd[2])
    c.px(21, 27, cha[5])            # small brass waist door latch

    # Deep dark clock interior behind broken glass (x=10..21, y=21..34)
    c.rect(10, 21, 21, 34, ink[0])
    c.vline(11, 21, 34, kur[0])

    # Hanging brass chain weights inside dark case
    c.vline(13, 21, 27, cha[3])
    c.rect(13, 27, 14, 30, cha[4])  # left brass weight cylinder
    c.px(13, 28, cha[6])
    c.vline(19, 21, 25, cha[3])
    c.rect(18, 25, 19, 28, cha[3])  # right brass weight cylinder
    c.px(18, 26, cha[5])

    # Stopped Brass Pendulum (frozen off-center to the right, cx=16.5, cy=31.5)
    c.line(15, 21, 17, 30, cha[4])
    c.ellipse(16.5, 31.5, 2.2, 2.2, cha[5])
    c.px(16, 31, cha[7])            # specular glint on brass bob
    c.px(17, 32, cha[3])

    # --- Jagged Shattered Glass Shards Remaining in Waist Door Frame ---
    # Upper-left jagged shard triangle (x=10..16, y=21..25)
    c.rect(10, 21, 15, 22, gls[2])
    c.rect(10, 23, 13, 24, gls[3])
    c.px(10, 25, gls[2])
    c.line(15, 21, 11, 25, cwh[5])  # razor-sharp broken glass fracture edge!
    c.px(13, 22, gls[5])

    # Upper-right shard corner (x=18..21, y=21..23)
    c.rect(19, 21, 21, 22, gls[2])
    c.line(18, 21, 21, 24, gls[5])

    # Lower-right & bottom jagged glass teeth (x=11..21, y=31..34)
    c.rect(18, 32, 21, 34, gls[2])
    c.line(17, 34, 21, 30, cwh[5])
    c.px(19, 33, gls[5])
    c.px(11, 33, gls[3])
    c.px(11, 34, gls[4])
    c.px(12, 34, cwh[4])
    c.px(14, 34, gls[5])

    # Cobweb draped off top-right finial to hood shoulder (x=21..26, y=3..9)
    c.line(23, 3, 26, 8, kin[2])
    c.px(24, 5, cwh[3])
    c.px(25, 7, kin[1])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-hnt-well — 48x48px (3x3, Class A)
# 폐가 마당 뚜껑 덮인 음산한 옛 우물 — Mossy stone courtyard well sealed
# with rotting planks and a heavy rusted padlock.
# ---------------------------------------------------------------------------
def make_hnt_well() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stn = R["stone"]
    flg = R["flagstone"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mos = R["moss"]
    mid = R["midori"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]
    yel = R["yellow"]
    red = R["red"]

    # Grounded damp courtyard shadow & mossy base puddle (y=36..45)
    c.ellipse(23.5, 39.5, 20.0, 5.5, ink[0])
    c.ellipse(23.5, 38.5, 18.2, 4.5, mos[0])

    # --- Cylindrical Stacked Stone Well Wall (돌우물, cx=23.5, x=6..41, y=19..42) ---
    cx, top_cy, bot_cy = 23.5, 19.5, 34.5
    rx, ry = 17.5, 7.8

    # Fill curved stone cylinder body between top_cy and bot_cy
    for y in range(int(top_cy), int(bot_cy + ry) + 2):
        for x in range(6, 42):
            dx = (x - cx) / rx
            # Inside vertical cylinder walls and above elliptical bottom curve
            in_bot = False
            if y <= bot_cy:
                in_bot = abs(dx) <= 1.0
            else:
                dy = (y - bot_cy) / ry
                in_bot = (dx * dx + dy * dy) <= 1.0
            if not in_bot:
                continue

            # Outer silhouette dark outline
            on_edge = abs(dx) > 0.93
            if y > bot_cy:
                dy_out = (y - bot_cy) / max(ry - 1.0, 0.1)
                dx_out = (x - cx) / max(rx - 1.0, 0.1)
                if dx_out * dx_out + dy_out * dy_out >= 1.0:
                    on_edge = True
            if on_edge:
                c.px(x, y, ink[0])
                continue

            # Stacked fieldstone block mortar grid (staggered courses every 5px)
            course = (y - int(top_cy)) // 5
            mortar_h = ((y - int(top_cy)) % 5) == 0
            brick_w = 7
            offset = (course % 2) * 3
            mortar_v = ((x + offset) % brick_w) == 0

            if mortar_h or mortar_v:
                c.px(x, y, stn[0] if dx < 0.3 else ink[0])
            else:
                # Top-left overcast lighting across cylinder curvature + stone variation
                b_hash = ((x + offset) // brick_w + course * 3) % 3
                if dx < -0.45:
                    col = stn[4] if b_hash != 0 else flg[4]
                elif dx < 0.15:
                    col = stn[3] if b_hash != 1 else flg[3]
                elif dx < 0.60:
                    col = stn[2] if b_hash != 2 else flg[2]
                else:
                    col = stn[1]
                c.px(x, y, col)

    # Creeping damp moss patches across wet stone masonry
    moss_patches = [
        (9, 28, 3, 4),
        (13, 34, 4, 4),
        (20, 37, 5, 3),
        (31, 31, 4, 5),
        (36, 26, 3, 4),
    ]
    for mx, my, mw, mh in moss_patches:
        for yy in range(my, my + mh):
            for xx in range(mx, mx + mw):
                if c.get_alpha(xx, yy) == 255 and (xx + yy) % 2 == 0:
                    c.px(xx, yy, mos[3] if xx < 22 else mos[1])
                elif c.get_alpha(xx, yy) == 255 and yy == my:
                    c.px(xx, yy, mid[2])

    # --- 3/4 Top Elliptical Stone Rim & Pitch-Dark Well Abyss (cy=19.5) ---
    c.ellipse(cx, top_cy, rx, ry, ink[0])
    c.ellipse(cx, top_cy, rx - 1.0, ry - 0.8, stn[3])
    # Individual curved rim coping stones + top-left highlight
    c.ellipse_ring(cx - 0.5, top_cy - 0.3, rx - 1.2, ry - 1.0, rx - 3.8, ry - 2.6, stn[4])
    for ang_deg in range(0, 360, 36):
        rad = math.radians(ang_deg)
        x0 = int(round(cx + (rx - 4.0) * math.cos(rad)))
        y0 = int(round(top_cy + (ry - 2.6) * math.sin(rad)))
        x1 = int(round(cx + (rx - 1.0) * math.cos(rad)))
        y1 = int(round(top_cy + (ry - 0.8) * math.sin(rad)))
        c.line(x0, y0, x1, y1, stn[1])
    # Moss on stone rim
    c.rect(8, 18, 10, 20, mos[3])
    c.rect(36, 20, 38, 22, mos[2])

    # Pitch-black abyssal shaft inside well rim
    c.ellipse(cx, top_cy + 0.5, rx - 4.2, ry - 2.8, ink[0])
    # Eerie cold ghostly mist / pale reflection deep inside the cracks!
    c.px(21, 19, gls[2])
    c.px(22, 19, gls[3])
    c.px(26, 21, gls[1])

    # --- Rotting Wooden Planks Sealing the Well Mouth (x=6..41, y=11..27) ---
    # 5 horizontal weathered cedar/wood planks laid across the stone rim, with gaps & rot holes
    plank_specs = [
        (11, 13, 11, 36),  # back plank
        (14, 16, 8, 39),   # upper-mid plank
        (17, 19, 6, 41),   # center plank (split/rotted gap in middle!)
        (21, 23, 7, 40),   # lower-mid plank
        (24, 26, 10, 37),  # front plank overhanging rim
    ]
    for py0, py1, px0, px1 in plank_specs:
        c.rect(px0, py0, px1, py1 + 1, dwd[0])
        for yy in range(py0, py1 + 1):
            for xx in range(px0 + 1, px1):
                # Splintered rot hole on center plank exposing abyss & eerie glint!
                if py0 == 17 and 20 <= xx <= 24:
                    c.px(xx, yy, ink[0])
                    if xx == 22 and yy == 18:
                        c.px(xx, yy, gls[4])  # eerie cold eye/water glint through rot hole!
                    continue
                grain = ced[3] if (yy == py0 and xx < 28) else (wod[3] if (xx + yy) % 5 != 0 else dwd[2])
                if xx > 31:
                    grain = wod[2] if yy == py0 else dwd[1]
                c.px(xx, yy, grain)
        # Mossy rotting plank ends
        c.px(px0 + 1, py1, mos[2])
        c.px(px1 - 2, py1, mos[1])

    # Two perpendicular cross-battens nailed vertically across planks (x=14..16 and x=31..33)
    for bx in (14, 31):
        c.rect(bx, 11, bx + 2, 27, dwd[0])
        c.vline(bx + 1, 12, 26, ced[3] if bx == 14 else wod[2])
        for ny in (13, 16, 18, 22, 25):
            c.px(bx + 1, ny, aka[2])  # rusted iron nail head

    # --- Heavy Rusted Iron Chain & Padlock Sealing the Lid ---
    # Criss-crossing heavy chain binding planks down to front stone iron ring
    c.line(13, 14, 23, 26, stl[2])
    c.line(34, 14, 24, 26, stl[2])
    for cx_p, cy_p in ((15, 16), (18, 20), (21, 23), (32, 16), (29, 20), (26, 23)):
        c.px(cx_p, cy_p, stl[4])
        c.px(cx_p, cy_p + 1, aka[2])  # rust on chain links

    # Heavy rusted iron padlock hanging over front stone lip (x=21..26, y=25..32)
    c.frame(22, 25, 25, 27, stl[4])
    c.rect(21, 27, 26, 32, ink[0])
    c.rect(22, 28, 25, 31, aka[3])    # rusted iron lock body
    c.px(22, 28, cha[5])              # brass/rust highlight
    c.px(23, 28, cha[6])
    c.px(23, 30, ink[0])              # dark keyhole
    c.px(24, 31, aka[2])

    # Faded torn yellow talisman plastered beside the padlock on front stone/plank (x=27..30, y=24..29)
    c.rect(27, 24, 30, 29, yel[3])
    c.vline(27, 24, 28, yel[4])
    c.px(28, 25, red[2])
    c.px(29, 26, red[1])
    c.px(28, 28, red[2])

    # Coiled frayed well rope / rusted tin bail resting by bottom-right stones (x=36..43, y=36..41)
    c.ellipse(39.5, 39.0, 3.5, 2.0, ink[0])
    c.ellipse_ring(39.5, 38.8, 2.8, 1.4, 1.3, 0.5, yel[2])
    c.px(38, 38, yel[3])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-hnt-scr — 48x32px (3x2, Class A)
# 찢어지고 얼룩진 낡은 한지 병풍 — Faded torn paper folding screen casting
# crooked eerie shadows.
# ---------------------------------------------------------------------------
def make_hnt_scr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    kin = R["kinari"]
    crm = R["cream"]
    yel = R["yellow"]
    til = R["tile"]
    kur = R["kuro"]
    stn = R["stone"]
    red = R["red"]
    brk = R["brick"]
    sol = R["soil"]
    cha = R["cha"]

    # Zig-zagging crooked eerie floor shadow cast by the 4 accordion panels (y=24..30)
    c.line(4, 26, 14, 29, ink[0])
    c.line(14, 29, 23, 26, ink[0])
    c.line(23, 26, 33, 29, ink[0])
    c.line(33, 29, 43, 26, ink[0])
    for sx in range(4, 44):
        # Compute accordion bottom y along W-zig-zag: vertices at x=5(25), 14(28), 23(25), 33(28), 42(25)
        if sx <= 14:
            by = 25 + int(round((sx - 5) * 3.0 / 9.0))
        elif sx <= 23:
            by = 28 - int(round((sx - 14) * 3.0 / 9.0))
        elif sx <= 33:
            by = 25 + int(round((sx - 23) * 3.0 / 10.0))
        else:
            by = 28 - int(round((sx - 33) * 3.0 / 9.0))
        c.vline(sx, by, min(30, by + 2), ink[0])
    # Extra crooked shadow spikes cast backward-right
    c.rect(11, 28, 17, 30, ink[0])
    c.rect(30, 28, 36, 30, ink[0])

    # --- 4 Zig-Zag Accordion Folding Panels (4폭 한지 병풍) ---
    # Vertices (x, top_y, bot_y):
    # V0=(5, 3, 24), V1=(14, 6, 27), V2=(23, 3, 24), V3=(33, 6, 27), V4=(42, 3, 24)
    panels = [
        (5, 14, 3, 6, True),     # Panel 1: angled forward-right (lit)
        (14, 23, 6, 3, False),   # Panel 2: angled backward-right (shaded fold)
        (23, 33, 3, 6, True),    # Panel 3: angled forward-right (lit)
        (33, 42, 6, 3, False),   # Panel 4: angled backward-right (shaded fold)
    ]

    for p_idx, (x0, x1, ty0, ty1, is_lit) in enumerate(panels):
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            top_y = int(round(ty0 + (ty1 - ty0) * t))
            bot_y = top_y + 21

            # Outer wood rail top & bottom + short wooden foot peg at vertices
            c.px(x, top_y, wod[3] if is_lit else dwd[2])
            c.px(x, top_y + 1, dwd[0])
            c.px(x, bot_y, dwd[0])
            if x in (x0, x1):
                c.vline(x, top_y, bot_y + 1, dwd[0])
                if x in (5, 23):
                    c.vline(x, top_y + 1, bot_y - 1, wod[2])
                continue

            # Faded navy/teal silk brocade mounting bands (표구, top 2px & bottom 2px)
            brocade = til[2] if is_lit else til[1]
            c.px(x, top_y + 2, brocade)
            c.px(x, top_y + 3, til[1] if is_lit else til[0])
            c.px(x, bot_y - 2, til[1] if is_lit else til[0])
            c.px(x, bot_y - 1, brocade)

            # Aged Hanji paper surface between brocade bands
            for y in range(top_y + 4, bot_y - 2):
                if is_lit:
                    paper = kin[3] if (x + y) % 7 != 0 else yel[3]
                else:
                    paper = kin[1] if (x + y) % 6 != 0 else yel[1]
                c.px(x, y, paper)

    # Brass hinge clasps along fold joints
    for hx, hy in ((14, 10), (14, 22), (23, 7), (23, 19), (33, 10), (33, 22)):
        c.px(hx, hy, cha[4])

    # --- Traditional Faded Ink-Wash Painting (수묵 산수·매화) + Haunting Damage ---
    # Panel 1 (x=6..13): gnarled ink pine & eerie tall shadowy figure stain!
    c.line(7, 19, 10, 13, kur[2])
    c.line(10, 13, 12, 14, kur[3])
    c.px(8, 12, stn[2])
    c.px(7, 10, red[2])             # tiny vermilion artist seal (낙관)
    # Damp mildew stain at bottom of Panel 1
    c.rect(8, 20, 12, 22, sol[2])
    c.px(10, 21, sol[1])

    # Panel 2 (x=15..22): HUGE jagged rip exposing wooden lattice ribs (살) & darkness behind!
    for y in range(11, 19):
        for x in range(16, 22):
            if (x - 18) * (x - 18) + (y - 14) * (y - 14) <= 9:
                c.px(x, y, ink[0])
    # Exposed thin wooden screen lattice grid inside the torn hole!
    c.hline(16, 21, 14, wod[2])
    c.vline(19, 11, 17, wod[1])
    # Tattered curling hanji paper flaps hanging around tear perimeter
    c.px(16, 12, kin[4])
    c.px(17, 17, crm[4])
    c.px(20, 16, kin[3])

    # Panel 3 (x=24..32): faded bamboo strokes + ominous dark crimson splatter & slash tear!
    c.vline(26, 10, 20, stn[2])
    c.line(26, 13, 28, 11, stn[3])
    c.line(26, 16, 29, 15, stn[3])
    # Diagonal claw/knife slash tear through Panel 3
    c.line(27, 12, 31, 19, ink[0])
    c.line(28, 12, 31, 18, kin[4])  # bright torn paper edge
    # Dark dried crimson blood/cinnabar splatter across Panel 3
    c.px(29, 13, brk[1])
    c.px(30, 14, red[2])
    c.px(29, 14, brk[2])
    c.px(31, 15, brk[1])
    c.px(28, 17, red[1])
    c.px(30, 20, brk[1])

    # Panel 4 (x=34..41): faded mountain mist, red seal, and torn upper-right corner
    c.line(35, 18, 38, 13, kur[2])
    c.line(38, 13, 40, 16, kur[2])
    c.px(40, 10, red[1])            # faded red artist seal
    # Torn missing paper chunk in lower Panel 4 exposing lattice bar
    c.rect(36, 18, 39, 20, ink[0])
    c.hline(36, 39, 19, dwd[2])
    c.px(36, 18, kin[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-hnt-chr — 32x32px (2x2, Class A)
# 혼자 흔들릴 듯한 낡은 나무 흔들의자 — Creaky dark-wood rocking chair
# draped with a dusty tattered knit shawl.
# ---------------------------------------------------------------------------
def make_hnt_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kin = R["kinari"]
    brk = R["brick"]
    red = R["red"]
    cwh = R["coolwhite"]
    cha = R["cha"]

    # Grounded shadow beneath curved rocker runners (y=26..30)
    c.ellipse(15.5, 28.3, 11.5, 2.2, ink[0])

    # --- Curved Wooden Rocker Runners (썰매 다리, y=24..29) ---
    # Left rocker runner (x=6..13, curved bow touching ground at x=8..11, y=28..29)
    for rx_p, ry_p in ((6, 26), (7, 27), (8, 28), (9, 28), (10, 28), (11, 28), (12, 27), (13, 26)):
        c.px(rx_p, ry_p, wod[3] if rx_p <= 10 else wod[2])
        c.px(rx_p, ry_p + 1, dwd[0])
    # Right rocker runner (x=18..25, curved bow touching ground at x=20..23, y=28..29)
    for rx_p, ry_p in ((18, 26), (19, 27), (20, 28), (21, 28), (22, 28), (23, 28), (24, 27), (25, 26)):
        c.px(rx_p, ry_p, wod[2] if rx_p <= 21 else dwd[2])
        c.px(rx_p, ry_p + 1, dwd[0])

    # --- Turned Chair Legs & Cross-Stretchers (y=19..27) ---
    # Back legs (x=10, x=20)
    c.vline(10, 19, 27, dwd[1])
    c.vline(20, 19, 27, dwd[1])
    # Front legs (x=8..9, x=22..23)
    c.rect(8, 19, 9, 27, dwd[0])
    c.vline(8, 20, 26, wod[3])
    c.rect(22, 19, 23, 27, dwd[0])
    c.vline(22, 20, 26, wod[2])
    # Front & side cross-stretcher rungs
    c.hline(9, 22, 24, dwd[0])
    c.hline(10, 21, 23, wod[2])

    # --- Tall Spindle Backrest Frame (등받이, x=9..22, y=3..17) ---
    # Arched top crest rail with 3/4 top edge highlight (y=3..6)
    c.rect(10, 3, 21, 5, dwd[0])
    c.rect(9, 4, 22, 6, dwd[0])
    c.hline(11, 20, 3, ced[4])  # 3/4 top crest thickness highlight
    c.hline(10, 21, 4, wod[3])
    c.hline(10, 21, 5, dwd[2])
    c.px(15, 4, cha[5])         # subtle antique carved medallion dot

    # Left & right backrest posts
    c.rect(9, 5, 10, 17, dwd[0])
    c.vline(9, 5, 16, wod[3])
    c.rect(21, 5, 22, 17, dwd[0])
    c.vline(21, 5, 16, wod[2])

    # Vertical wooden spindles (one snapped/broken spindle at x=18 for haunted decay!)
    for sx in (12, 14, 16):
        c.vline(sx, 6, 16, wod[2])
    c.vline(18, 6, 10, wod[2])  # broken top half of spindle
    c.vline(18, 14, 16, dwd[2]) # snapped bottom stub
    c.vline(19, 6, 16, dwd[2])

    # --- 3/4 Contoured Wooden Seat Plane (x=7..24, y=16..20) ---
    c.rect(7, 16, 24, 20, dwd[0])
    c.rect(8, 16, 23, 18, wod[3])
    c.hline(9, 22, 16, ced[3])  # back-top seat plane
    c.hline(8, 23, 19, wod[4])  # rolled front seat lip catching top-left light

    # --- Curved Wooden Armrests (팔걸이, left x=6..9, right x=22..25, y=12..18) ---
    # Right armrest (fully visible)
    c.rect(22, 12, 25, 14, dwd[0])
    c.hline(22, 24, 12, wod[4])
    c.hline(22, 24, 13, wod[2])
    c.vline(23, 14, 17, wod[2])  # front armrest support spindle
    c.vline(24, 14, 17, dwd[0])
    # Left armrest
    c.rect(6, 12, 9, 14, dwd[0])
    c.hline(7, 9, 12, ced[4])
    c.vline(7, 14, 17, wod[3])
    c.vline(8, 14, 17, dwd[0])

    # --- Dusty Tattered Knit Shawl Draped Over Backrest, Seat & Left Arm (낡은 뜨개 숄) ---
    # Draped across upper-left backrest (x=9..16, y=4..15)
    c.rect(9, 5, 15, 15, brk[0])
    for yy in range(5, 16):
        for xx in range(10, 15):
            # Dusty faded maroon & grey-cream knit weave texture
            if (xx + yy) % 3 == 0:
                col = kin[2] if xx < 13 else kin[1]
            else:
                col = brk[3] if xx <= 11 else brk[2]
            c.px(xx, yy, col)
    c.hline(10, 14, 5, kin[3])   # dusty top fold on crest rail

    # Shawl cascading over seat & hanging down left armrest (x=6..14, y=13..23)
    c.rect(6, 13, 13, 21, brk[0])
    for yy in range(14, 21):
        for xx in range(7, 13):
            if (xx + yy) % 2 == 0:
                col = brk[3] if xx <= 9 else brk[2]
            else:
                col = kin[2] if yy < 18 else red[1]
            c.px(xx, yy, col)
    # Tattered holes & dangling yarn fringe tassels (y=21..24)
    c.px(9, 18, dwd[0])          # moth-eaten hole in shawl
    for fx, fy in ((7, 23), (9, 24), (11, 22), (12, 23)):
        c.vline(fx, 21, fy, kin[2] if fx % 2 == 1 else brk[2])

    # Cobweb stretched under right armrest & rocker runner (x=20..24, y=15..27)
    c.line(21, 14, 23, 17, kin[2])
    c.line(20, 24, 24, 27, kin[2])
    c.px(22, 25, cwh[3])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-hnt-sig — 48x48px (3x3, Class C, decal)
# 지하실 바닥 분필·붉은 먹 강령진(바닥) — Walkable eerie occult summoning
# circle drawn in chalk and dark crimson on cellar floor.
# ---------------------------------------------------------------------------
def make_hnt_sig() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    wht = R["white"]
    kin = R["kinari"]
    red = R["red"]
    brk = R["brick"]
    mpl = R["maple"]
    yel = R["yellow"]

    # Flat walkable Class C floor decal (NO 3D box drop shadow; slightly 3/4 foreshortened
    # elliptical geometry cx=23.5, cy=24.0, rx=20.5, ry=18.0 so it lies flat on RPG floor tiles)
    cx, cy = 23.5, 24.0
    rx_out, ry_out = 20.5, 18.0
    rx_mid, ry_mid = 15.8, 13.8

    # Subtle smudged dark ash & dried-blood backing under outer chalk bands for crisp tile contrast
    c.ellipse_ring(cx, cy, rx_out + 0.8, ry_out + 0.8, rx_out - 1.6, ry_out - 1.4, kur[1])
    c.ellipse_ring(cx, cy, rx_mid + 0.7, ry_mid + 0.7, rx_mid - 1.5, ry_mid - 1.3, brk[0])

    # Outer & Middle Rough Hand-Drawn Chalk Circles (broken/smudged segments for organic chalk feel)
    for y in range(2, 46):
        for x in range(1, 47):
            dxo = (x - cx) / rx_out
            dyo = (y - cy) / ry_out
            do = dxo * dxo + dyo * dyo
            if 0.88 <= do <= 1.03:
                # Hand-drawn chalk variation with occasional smudge breaks
                if (x * 5 + y * 3) % 13 == 0:
                    c.px(x, y, kin[2])
                elif (x + y) % 3 == 0:
                    c.px(x, y, wht[5])
                else:
                    c.px(x, y, cwh[4])

            dxm = (x - cx) / rx_mid
            dym = (y - cy) / ry_mid
            dm = dxm * dxm + dym * dym
            if 0.86 <= dm <= 1.03:
                if (x * 3 + y * 7) % 11 == 0:
                    c.px(x, y, red[2])  # crimson smudge bleeding across inner chalk ring
                else:
                    c.px(x, y, cwh[3] if (x + y) % 2 == 0 else wht[5])

    # --- 8 Korean Shamanic / Bagua Talismanic Glyph Ticks Between the Two Chalk Rings ---
    for i in range(8):
        ang = math.radians(i * 45.0 - 90.0)
        gx = int(round(cx + 18.1 * math.cos(ang)))
        gy = int(round(cy + 15.9 * math.sin(ang)))
        col_main = red[3] if i % 2 == 0 else yel[4]
        col_sub = brk[1] if i % 2 == 0 else kin[2]
        c.px(gx, gy, col_main)
        c.px(gx + (1 if i in (0, 4) else 0), gy + (1 if i in (2, 6) else 0), col_sub)
        if i % 2 == 0:
            c.px(gx - 1, gy, red[2])
            c.px(gx + 1, gy, red[2])
        else:
            c.px(gx, gy - 1, cwh[4])
            c.px(gx, gy + 1, cwh[3])

    # --- Inscribed Dark Crimson 5-Pointed Inverted/Upright Occult Pentagram (붉은 먹/주사 오망성) ---
    pts: list[tuple[int, int]] = []
    for k in range(5):
        # Inverted occult star (bottom point at +90 deg, eerie summoning orientation)
        ang = math.radians(90.0 + k * 72.0)
        px_v = int(round(cx + (rx_mid - 0.8) * math.cos(ang)))
        py_v = int(round(cy + (ry_mid - 0.8) * math.sin(ang)))
        pts.append((px_v, py_v))

    # Draw dark blood under-stroke first, then bright cinnabar crimson core stroke
    star_edges = [(0, 2), (2, 4), (4, 1), (1, 3), (3, 0)]
    for a, b in star_edges:
        x0, y0 = pts[a]
        x1, y1 = pts[b]
        c.line(x0 + 1, y0, x1 + 1, y1, brk[0])
        c.line(x0, y0 + 1, x1, y1 + 1, mpl[1])
    for a, b in star_edges:
        x0, y0 = pts[a]
        x1, y1 = pts[b]
        c.line(x0, y0, x1, y1, red[2])

    # Highlight crimson intersections & inner pentagon nodes
    for a, b in star_edges:
        mx = (pts[a][0] + pts[b][0]) // 2
        my = (pts[a][1] + pts[b][1]) // 2
        c.px(mx, my, red[3])

    # --- Central Binding Eye / Occult Core Seal (cx=23.5, cy=24.0) ---
    c.ellipse_ring(cx, cy, 5.2, 4.4, 3.6, 3.0, red[3])
    c.ellipse(cx, cy, 2.5, 1.8, brk[0])
    # Chalk occult eye & vertical crimson pupil slash in center
    c.hline(22, 25, 24, cwh[5])
    c.vline(23, 22, 26, red[3])
    c.vline(24, 23, 25, red[4])
    c.px(23, 24, wht[6])

    # --- Flat Burnt Ash / Wax Residue Spots & Crimson Ink Splatter at the 5 Star Vertices ---
    for idx, (vx, vy) in enumerate(pts):
        # Dark scorched ash & flat melted wax residue spot where ritual candles sat
        c.ellipse(vx, vy, 1.8, 1.5, ink[1])
        c.px(vx, vy, cwh[5])        # chalk node center
        c.px(vx - 1, vy, red[3])    # crimson drip
        if idx in (0, 2, 3):
            # Flat crimson ink splatter droplets nearby on cellar floor
            sx = vx + (3 if vx < 24 else -3)
            sy = vy + (2 if vy < 24 else -2)
            c.px(sx, sy, red[2])
            c.px(sx + 1, sy, brk[1])

    # Extra smudged chalk rune marks flanking center
    c.px(16, 24, cwh[4])
    c.px(15, 23, kin[3])
    c.px(31, 24, cwh[4])
    c.px(32, 25, kin[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-hnt-cab", 3, 3, "Class A", make_hnt_cab),
    ("oz-w01-hnt-mir", 2, 3, "Class A", make_hnt_mir),
    ("oz-w01-hnt-tv", 2, 2, "Class A", make_hnt_tv),
    ("oz-w01-hnt-doll", 2, 2, "Class A", make_hnt_doll),
    ("oz-w01-hnt-alt", 3, 3, "Class A", make_hnt_alt),
    ("oz-w01-hnt-clk", 2, 3, "Class A", make_hnt_clk),
    ("oz-w01-hnt-well", 3, 3, "Class A", make_hnt_well),
    ("oz-w01-hnt-scr", 3, 2, "Class A", make_hnt_scr),
    ("oz-w01-hnt-chr", 2, 2, "Class A", make_hnt_chr),
    ("oz-w01-hnt-sig", 3, 3, "Class C (decal)", make_hnt_sig),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b09 Haunted Hanok & Occult Cellar (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
