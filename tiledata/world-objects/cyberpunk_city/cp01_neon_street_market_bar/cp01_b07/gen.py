#!/usr/bin/env python3
"""1-Pass 3/4 pixel-art object generator for cp01_b07 (Cyberpunk Neon Fashion & Cyber Tattoo Shop).

Generates 10 locked-palette sprites in `pieces/` and `preview_4x.png` (5x2 grid, 4x NEAREST + 1x inset).
Palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"


def load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED = load_ramps(PALETTE_PATH)

# Convenient semantic aliases (all guaranteed in fable-city.json)
OUTLINE = R["kuro"][0]       # #14121f deep obsidian-indigo outline
OUTLINE_ALT = R["ink"][0]    # #1a1226 deep violet-ink outline
INK1 = R["ink"][1]           # #2b203f
INK2 = R["ink"][2]           # #3d2f52

KURO = R["kuro"]             # 0..7 matte black -> titanium
STEEL = R["steel"]           # 0..6 dark steel -> chrome
ASPH = R["asphalt"]          # 0..5 matte rubber / dark fabric
CWHITE = R["coolwhite"]      # 0..5 cool metallic white
WHITE = R["white"]           # 0..6 bright specular white (6 = #fcfaf4)

CYAN = R["glass"]            # 0..6 deep glass -> bright electric cyan (#c4e0e4)
TEAL = R["teal"]             # 0..5 deep teal -> cyber mint (#a4dcc0)
BLUE = R["blue"]             # 0..5 holo blue
NAVY = R["navy"]             # 0..5 deep cyber navy/indigo

PINK = R["pink"]             # 0..5 deep plum -> hot neon pink (#f4c8cc)
RED = R["red"]               # 0..5 crimson laser
MAPLE = R["maple"]           # 0..5 deep wine

ORANGE = R["orange"]         # 0..5 cyber amber
YELLOW = R["yellow"]         # 0..5 bright gold-amber LED
LIME = R["foliage"]          # 0..6 acid cyber lime (5=#73b83e, 6=#a4d468)
MIDORI = R["midori"]         # 0..7 tactical olive-teal


class Canvas:
    """Strict binary-alpha, locked-palette pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, rgb: tuple[int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.px[y][x] = (0, 0, 0, 0)
            else:
                assert rgb in ALLOWED and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
                self.px[y][x] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, rgb)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int],
        fill: tuple[int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def hline(self, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, rgb)

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, rgb)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def outline_auto(self, border: tuple[int, int, int] = OUTLINE) -> None:
        """Add 4-neighbor crisp 1px outer outline where transparent touches opaque."""
        to_set: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x][3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny][nx][3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.set(x, y, border)

    def save(self, path: Path) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w01-fsh-rack.png — 48x32 (3x2, Class A)
# LED 테크웨어 재킷 의류 행거
# ---------------------------------------------------------------------------
def gen_fsh_rack() -> Canvas:
    c = Canvas(48, 32)

    # Rolling 3/4 bottom base frame + dark slatted deck (y: 23..30)
    c.box(4, 24, 43, 28, OUTLINE, KURO[1])
    c.hline(5, 42, 24, STEEL[3])          # back top rail of base
    c.rect(6, 25, 41, 27, ASPH[1])        # slatted bottom shoe/box platform
    for sx in range(8, 41, 4):
        c.vline(sx, 25, 27, KURO[2])
    c.hline(5, 42, 28, STEEL[2])          # front base pipe
    c.hline(5, 42, 29, OUTLINE)
    # Cyan underglow strip under front base
    for ux in range(9, 39, 2):
        c.set(ux, 28, CYAN[4])
    # Small folded tech-pouches / shoe box on bottom rack
    c.box(9, 23, 16, 27, OUTLINE, KURO[2])
    c.hline(10, 15, 24, STEEL[4])
    c.hline(11, 14, 25, CYAN[5])
    c.box(31, 23, 38, 27, OUTLINE, PINK[1])
    c.hline(32, 37, 24, PINK[4])

    # 4 caster wheels
    for wx in (5, 41):
        c.rect(wx, 29, wx + 1, 30, OUTLINE)
        c.set(wx, 29, STEEL[3])
    for wx in (7, 39):
        c.set(wx, 24, STEEL[2])

    # Vertical matte-black & chrome side posts (3/4 front + rear depth posts)
    for px in (4, 42):
        c.vline(px, 5, 28, OUTLINE)
        c.vline(px + 1, 5, 28, KURO[2])
    c.vline(6, 3, 24, STEEL[2])
    c.vline(41, 3, 24, KURO[1])

    # Top 3/4 U-pipe assembly (back rail y=3, front rail y=6)
    c.hline(5, 42, 2, OUTLINE)
    c.hline(6, 41, 3, STEEL[5])           # top-left lit chrome back bar
    c.hline(6, 41, 4, KURO[2])
    c.hline(4, 43, 5, STEEL[6])           # front chrome hanging rail top
    c.hline(4, 43, 6, STEEL[3])
    c.set(5, 4, STEEL[4])
    c.set(42, 4, STEEL[3])

    # Small holo brand sign mounted center-top (x: 17..30, y: 1..4)
    c.box(17, 1, 30, 4, OUTLINE, INK1)
    c.hline(18, 29, 2, CYAN[5])
    for gx in (19, 21, 24, 26, 28):
        c.set(gx, 3, PINK[5])

    # Helper to draw a 3/4 hanging techwear jacket with visible top shoulders & glowing collar
    def draw_jacket(
        x0: int,
        w: int,
        h: int,
        body: list[tuple[int, int, int]],
        neon: tuple[int, int, int],
        neon_dim: tuple[int, int, int],
        accent: tuple[int, int, int],
    ) -> None:
        x1 = x0 + w - 1
        xm = x0 + w // 2
        # Hanger hook on front bar (y=5..6)
        c.set(xm, 5, WHITE[5])
        c.set(xm, 6, STEEL[4])
        # High standing LED tech collar (y=7..9, 3/4 visible top ring)
        c.box(xm - 2, 7, xm + 2, 9, OUTLINE, neon_dim)
        c.hline(xm - 1, xm + 1, 7, neon)
        c.set(xm - 1, 8, WHITE[6])
        c.set(xm, 8, neon)
        # 3/4 Top shoulder plane (y=9..12) — distinct lighter top face!
        c.rect(x0 + 1, 9, x1 - 1, 11, body[3])
        c.hline(x0 + 1, xm, 9, body[4])   # top-left shoulder highlight
        c.vline(x0, 10, 9 + h, OUTLINE)
        c.vline(x1, 10, 9 + h, OUTLINE)
        # Jacket body front + sleeve folds (y=12 .. 9+h)
        y_bot = 9 + h
        c.rect(x0 + 1, 12, x1 - 1, y_bot - 1, body[1])
        # Left lit sleeve & chest plane
        c.rect(x0 + 1, 12, x0 + 2, y_bot - 2, body[3])
        c.rect(x0 + 3, 12, xm, y_bot - 1, body[2])
        # Right shaded sleeve
        c.vline(x1 - 1, 12, y_bot - 2, body[0])
        # Asymmetrical tech zipper + neon EL-wire piping
        c.vline(xm, 10, y_bot - 1, OUTLINE)
        c.vline(xm - 1, 10, 16, neon)
        c.hline(x0 + 2, x1 - 2, 17, accent)  # tactical chest strap/pocket flap
        c.hline(x0 + 1, x1 - 1, y_bot - 1, neon_dim)
        c.set(x0 + 2, y_bot - 1, neon)
        c.hline(x0 + 1, x1 - 1, y_bot, OUTLINE)

    # 4 distinct cyberpunk techwear jackets across the rack
    draw_jacket(6, 9, 15, [KURO[1], KURO[2], KURO[3], KURO[4], KURO[5]], CYAN[6], CYAN[4], TEAL[4])
    draw_jacket(15, 9, 14, [NAVY[0], NAVY[1], NAVY[2], NAVY[3], NAVY[4]], PINK[5], PINK[3], STEEL[5])
    draw_jacket(24, 9, 15, [STEEL[2], CWHITE[1], CWHITE[3], CWHITE[4], CWHITE[5]], YELLOW[5], ORANGE[4], KURO[2])
    draw_jacket(33, 8, 14, [INK1, KURO[1], KURO[2], KURO[3], STEEL[4]], TEAL[5], TEAL[3], PINK[4])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w01-fsh-mann.png — 32x48 (2x3, Class A)
# 크롬 마네킹 네온 스트리트웨어 디스플레이
# ---------------------------------------------------------------------------
def gen_fsh_mann() -> Canvas:
    c = Canvas(32, 48)

    # 3/4 Illuminated display pedestal (x: 4..27, y: 32..46)
    # Visible 3/4 Top plane (y: 32..38, 7px deep!)
    c.box(4, 33, 27, 38, OUTLINE, KURO[2])
    c.hline(6, 25, 32, OUTLINE)
    c.hline(6, 25, 33, STEEL[4])
    # Inset glowing neon cyan ring on pedestal top
    c.box(6, 34, 25, 37, CYAN[5], KURO[1])
    c.hline(7, 20, 34, CYAN[6])
    c.set(7, 34, WHITE[6])
    # Pedestal front elevation (y: 39..46)
    c.box(4, 39, 27, 45, OUTLINE, KURO[1])
    c.rect(5, 39, 12, 44, KURO[2])        # left lit bevel plane
    c.vline(5, 39, 44, STEEL[3])
    # Neon magenta front brand light strip
    c.hline(8, 23, 42, PINK[4])
    c.hline(10, 19, 42, PINK[5])
    c.hline(9, 22, 43, PINK[2])
    # Recessed plinth base + cyan floor bounce
    c.hline(5, 26, 46, OUTLINE)
    c.hline(8, 23, 45, CYAN[3])

    # Mannequin legs & chunky cyber platform boots (y: 27..36)
    for lx in (11, 18):
        c.rect(lx, 27, lx + 2, 32, KURO[2])
        c.vline(lx, 27, 32, OUTLINE)
        c.vline(lx + 3, 27, 32, OUTLINE)
        c.vline(lx + 1, 27, 31, STEEL[3])
        # Boot with glowing cyan sole
        c.box(lx - 1, 32, lx + 3, 36, OUTLINE, KURO[3])
        c.hline(lx, lx + 2, 33, STEEL[5])
        c.hline(lx, lx + 2, 35, CYAN[6])

    # High-collar neon streetwear trench coat & chrome torso (y: 10..29)
    # Flared high cyber collar back/top (y: 9..13)
    c.box(10, 9, 21, 13, OUTLINE, INK1)
    c.hline(11, 20, 10, PINK[5])          # glowing neon inner collar rim

    # Broad structured 3/4 shoulders (top surface y: 11..14)
    c.box(7, 11, 24, 15, OUTLINE, KURO[3])
    c.hline(8, 23, 12, KURO[4])
    c.hline(8, 13, 12, CYAN[6])           # left shoulder LED epaulet
    c.hline(18, 23, 12, CYAN[5])          # right shoulder LED epaulet

    # Coat body + open front showing chrome mannequin chest/abs (y: 14..28)
    c.box(8, 14, 23, 28, OUTLINE, KURO[1])
    # Left & right coat panels
    c.rect(9, 14, 12, 27, KURO[3])
    c.rect(19, 14, 22, 27, KURO[2])
    # Glowing cyan vertical coat lapels & bottom hem
    c.vline(12, 13, 27, CYAN[6])
    c.vline(19, 13, 27, CYAN[5])
    c.hline(9, 12, 27, PINK[5])
    c.hline(19, 22, 27, PINK[4])
    # Exposed specular chrome torso & cyber rib-plates (x: 13..18, y: 13..24)
    c.rect(13, 13, 18, 23, STEEL[4])
    c.vline(14, 13, 22, STEEL[6])
    c.set(14, 14, WHITE[6])
    c.hline(13, 18, 16, STEEL[2])
    c.hline(13, 18, 19, STEEL[2])
    # Glowing amber tech-belt buckle (y: 21..22)
    c.rect(13, 21, 18, 22, ORANGE[4])
    c.rect(14, 21, 16, 22, YELLOW[5])
    c.rect(13, 23, 18, 26, ASPH[1])

    # Sleeves & articulated chrome hands
    c.box(6, 14, 8, 23, OUTLINE, KURO[3])
    c.vline(7, 15, 22, CYAN[4])
    c.rect(6, 23, 8, 25, STEEL[5])        # left chrome hand
    c.set(6, 23, OUTLINE)
    c.box(23, 14, 25, 23, OUTLINE, KURO[2])
    c.vline(24, 15, 22, CYAN[3])
    c.rect(23, 23, 25, 25, STEEL[4])      # right chrome hand
    c.set(25, 23, OUTLINE)

    # Sculpted Chrome Head + Wrap-around Neon Visor (x: 12..19, y: 3..11)
    c.box(12, 3, 19, 10, OUTLINE, STEEL[4])
    # Visible 3/4 top of cranium (y: 4..5)
    c.hline(13, 18, 4, CWHITE[5])
    c.hline(13, 16, 5, WHITE[6])
    c.vline(13, 5, 9, STEEL[6])
    c.vline(18, 5, 9, STEEL[2])
    # Glowing wrap-around hot-magenta cyber visor (y: 6..7)
    c.rect(11, 6, 20, 7, OUTLINE)
    c.hline(12, 19, 6, PINK[5])
    c.hline(12, 19, 7, PINK[4])
    c.hline(13, 15, 6, WHITE[6])          # visor specular glint
    # Chrome neck joint
    c.rect(14, 10, 17, 12, STEEL[3])
    c.vline(15, 10, 12, STEEL[5])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w01-fsh-shoe.png — 48x48 (3x3, Class A)
# 발광 하이탑 스니커즈 유리 진열벽
# ---------------------------------------------------------------------------
def gen_fsh_shoe() -> Canvas:
    c = Canvas(48, 48)

    # 3/4 Visible Top Roof Plane of Display Wall (x: 2..45, y: 2..10 — 9px deep!)
    c.box(3, 2, 44, 10, OUTLINE, KURO[3])
    c.rect(4, 3, 43, 9, STEEL[3])
    c.hline(4, 43, 3, STEEL[5])           # top-left bright bevel
    c.vline(4, 3, 9, STEEL[5])
    # Recessed roof LED driver channel + 3/4 marquee header bar
    c.box(7, 4, 40, 6, KURO[1], KURO[2])
    c.hline(9, 38, 5, CYAN[5])
    # Front-top glowing sneaker header sign (y: 7..10)
    c.box(2, 8, 45, 11, OUTLINE, KURO[1])
    c.hline(3, 44, 9, STEEL[4])
    c.hline(6, 18, 10, CYAN[6])
    c.hline(21, 26, 10, YELLOW[5])
    c.hline(29, 41, 10, PINK[5])

    # Main Cabinet Body (x: 2..45, y: 11..40)
    c.box(2, 11, 45, 40, OUTLINE, KURO[1])
    # Left & right structural pilasters with neon vertical pips
    c.rect(3, 12, 4, 39, STEEL[3])
    c.rect(43, 12, 44, 39, KURO[2])
    for py in (15, 21, 30, 36):
        c.set(3, py, CYAN[6])
        c.set(44, py, PINK[5])

    # Helper to draw one backlit acrylic cubby + futuristic high-top sneaker
    def draw_cubby(
        x0: int,
        y0: int,
        bg_dark: tuple[int, int, int],
        bg_mid: tuple[int, int, int],
        bg_glow: tuple[int, int, int],
        upper: tuple[int, int, int],
        upper_hi: tuple[int, int, int],
        sole_neon: tuple[int, int, int],
        trim_neon: tuple[int, int, int],
    ) -> None:
        # Cubby interior size: 12x13 (x0..x0+11, y0..y0+12)
        c.box(x0, y0, x0 + 11, y0 + 12, KURO[2], bg_mid)
        # Top overhead LED diffuser bar inside cubby
        c.hline(x0 + 1, x0 + 10, y0 + 1, WHITE[6])
        c.hline(x0 + 1, x0 + 10, y0 + 2, bg_glow)
        # 3/4 Cubby interior floor deck (bottom 3px)
        c.rect(x0 + 1, y0 + 9, x0 + 10, y0 + 11, bg_dark)
        c.hline(x0 + 1, x0 + 10, y0 + 9, STEEL[4])

        # High-top futuristic sneaker facing right (x0+2 .. x0+9, y0+4 .. y0+10)
        sx = x0 + 2
        sy = y0 + 4
        # High-top ankle collar (left side of shoe, sx..sx+3, sy..sy+4)
        c.rect(sx, sy, sx + 3, sy + 4, upper)
        c.hline(sx, sx + 2, sy, upper_hi)
        c.hline(sx, sx + 3, sy + 1, trim_neon)  # glowing ankle power-strap
        # Vamp & toe box extending right (sx+3..sx+7, sy+2..sy+4)
        c.rect(sx + 3, sy + 2, sx + 7, sy + 4, upper)
        c.hline(sx + 4, sx + 6, sy + 2, upper_hi)
        c.set(sx + 3, sy + 1, WHITE[6])         # tongue highlight
        # Chunky glowing neon cyber-sole (sx..sx+7, sy+5..sy+6)
        c.hline(sx, sx + 7, sy + 5, sole_neon)
        c.hline(sx + 1, sx + 6, sy + 5, WHITE[6] if sole_neon == CYAN[6] else sole_neon)
        c.set(sx + 1, sy + 5, sole_neon)
        c.set(sx + 5, sy + 5, sole_neon)
        c.hline(sx, sx + 7, sy + 6, OUTLINE)

        # Crisp acrylic glass diagonal sheen at top-left corner of door
        c.set(x0 + 1, y0 + 4, bg_glow)
        c.set(x0 + 2, y0 + 3, WHITE[5])

    # 3x2 grid of backlit sneaker cubbies
    # Row 1 (y=12..24)
    draw_cubby(5, 12, CYAN[1], CYAN[2], CYAN[5], CWHITE[3], WHITE[6], CYAN[6], PINK[5])
    draw_cubby(18, 12, PINK[0], PINK[1], PINK[4], KURO[2], STEEL[5], PINK[5], CYAN[6])
    draw_cubby(31, 12, TEAL[0], TEAL[1], TEAL[4], STEEL[3], CWHITE[5], LIME[6], YELLOW[5])

    # Horizontal shelf divider (y=25..26)
    c.rect(3, 25, 44, 26, STEEL[3])
    c.hline(5, 42, 25, STEEL[5])

    # Row 2 (y=27..39)
    draw_cubby(5, 27, NAVY[0], BLUE[1], BLUE[4], NAVY[2], BLUE[5], YELLOW[5], ORANGE[4])
    draw_cubby(18, 27, INK1, INK2, CYAN[5], CWHITE[4], WHITE[6], ORANGE[5], CYAN[6])
    draw_cubby(31, 27, CYAN[0], TEAL[1], TEAL[4], KURO[2], TEAL[5], TEAL[5], PINK[5])

    # Vertical steel mullions between cubbies
    c.vline(17, 12, 39, STEEL[4])
    c.vline(30, 12, 39, STEEL[4])

    # Protruding 3/4 Lower Plinth Drawer Base (x: 1..46, y: 40..46)
    c.box(1, 40, 46, 46, OUTLINE, KURO[2])
    c.hline(2, 45, 41, STEEL[5])          # protruding 3/4 base top lip catching bounce light
    c.vline(17, 41, 45, OUTLINE)
    c.vline(30, 41, 45, OUTLINE)
    # Drawer handle LED pulls
    for hx in (8, 21, 34):
        c.hline(hx, hx + 5, 43, CYAN[5])
    c.hline(3, 44, 45, KURO[0])
    for ux in range(5, 43, 3):
        c.set(ux, 45, PINK[4])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w01-fsh-visr.png — 32x32 (2x2, Class A)
# 사이버 고글·AR 선글라스 회전 진열대
# ---------------------------------------------------------------------------
def gen_fsh_visr() -> Canvas:
    c = Canvas(32, 32)

    # 3/4 Turntable Countertop Base (x: 4..27, y: 22..30)
    c.box(4, 22, 27, 29, OUTLINE, KURO[2])
    # Visible 3/4 top deck of base (y: 22..25)
    c.rect(5, 23, 26, 25, STEEL[3])
    c.hline(5, 26, 23, STEEL[5])
    c.hline(8, 23, 24, CYAN[5])           # glowing turntable ring
    # Front bevel panel of base (y: 26..29)
    c.hline(5, 26, 26, OUTLINE)
    c.rect(5, 27, 26, 28, KURO[1])
    c.set(8, 27, CYAN[6])                 # power LED
    c.set(10, 27, PINK[5])                # spin mode LED
    c.set(12, 27, YELLOW[5])              # light toggle LED
    c.hline(17, 23, 27, STEEL[4])         # brand badge
    # Rubber feet
    c.rect(6, 29, 8, 30, OUTLINE)
    c.rect(23, 29, 25, 30, OUTLINE)

    # Glass Display Case Body (x: 6..25, y: 7..24)
    c.box(6, 7, 25, 24, OUTLINE, CYAN[0])
    # Subtle 3/4 side glass panels (left x:7..8 lighter, right x:23..24 deeper)
    c.rect(7, 8, 8, 23, CYAN[2])
    c.rect(9, 8, 22, 23, CYAN[1])
    c.rect(23, 8, 24, 23, NAVY[0])
    # Cyan acrylic vertical corner mullions
    c.vline(7, 8, 23, CYAN[5])
    c.vline(24, 8, 23, CYAN[4])
    c.hline(7, 24, 24, CYAN[5])

    # Central chrome rotating spindle (x: 15..16, y: 8..23)
    c.vline(15, 8, 23, STEEL[5])
    c.vline(16, 8, 23, STEEL[2])

    # Tier 1 (y: 9..11): Hot Magenta Wrap-Around Cyber Visor
    c.box(9, 9, 22, 11, OUTLINE, PINK[4])
    c.hline(10, 21, 10, PINK[5])
    c.hline(11, 14, 10, WHITE[6])

    # Tier 2 (y: 14..16): Dual-Lens Electric Cyan AR Goggles
    c.box(9, 14, 14, 16, OUTLINE, CYAN[5])
    c.hline(10, 13, 15, CYAN[6])
    c.set(11, 15, WHITE[6])
    c.hline(14, 17, 15, STEEL[5])         # nose bridge
    c.box(17, 14, 22, 16, OUTLINE, CYAN[5])
    c.hline(18, 21, 15, TEAL[5])

    # Tier 3 (y: 19..21): Neon Amber Blade Smart-Glasses
    c.box(9, 19, 22, 21, OUTLINE, ORANGE[4])
    c.hline(10, 14, 20, YELLOW[5])
    c.hline(17, 21, 20, YELLOW[5])
    c.set(11, 20, WHITE[6])

    # Diagonal glass specular reflection pixels
    c.line(9, 12, 11, 10, CWHITE[5])
    c.line(20, 18, 22, 16, CYAN[5])

    # 3/4 Visible Top Cap with Inset Skylight Ring (x: 5..26, y: 2..7 — 6px deep!)
    c.box(5, 2, 26, 7, OUTLINE, KURO[2])
    c.rect(6, 3, 25, 6, STEEL[4])
    c.hline(6, 25, 3, CWHITE[4])          # top-left lit edge
    c.box(8, 4, 23, 6, KURO[1], PINK[4])
    c.hline(9, 22, 4, CYAN[6])            # inset skylight LED strip
    c.hline(6, 25, 7, OUTLINE)

    return c


# ---------------------------------------------------------------------------
# 5. cp-w01-fsh-mirr.png — 32x48 (2x3, Class A)
# 스마트 AR 피팅 미러 부스
# ---------------------------------------------------------------------------
def gen_fsh_mirr() -> Canvas:
    c = Canvas(32, 48)

    # Protruding 3/4 Step-On Fitting Platform (x: 2..29, y: 37..46)
    c.box(2, 37, 29, 43, OUTLINE, KURO[2])
    c.rect(3, 38, 28, 42, ASPH[1])
    c.hline(3, 28, 38, STEEL[3])
    # Glowing cyan body-scan ring on platform floor
    c.box(8, 39, 23, 42, CYAN[5], KURO[1])
    c.hline(10, 21, 39, CYAN[6])
    c.set(13, 40, TEAL[4])
    c.set(18, 40, TEAL[4])
    # Platform front 3D rim (y: 44..46)
    c.box(2, 43, 29, 46, OUTLINE, KURO[1])
    c.hline(3, 28, 44, STEEL[3])
    for lx in range(5, 27, 3):
        c.set(lx, 45, CYAN[5] if lx % 2 else PINK[5])

    # Smart Mirror Kiosk Body with explicit 3/4 left side depth (x: 4..27, y: 9..39)
    # Left 3/4 side casing (x: 4..6)
    c.box(4, 8, 7, 39, OUTLINE, STEEL[3])
    c.vline(5, 9, 38, STEEL[4])
    c.vline(6, 9, 38, KURO[2])
    for sy in range(12, 37, 5):
        c.set(5, sy, CYAN[5])

    # Main Front Mirror Frame (x: 7..27, y: 9..39)
    c.box(7, 9, 27, 39, OUTLINE, KURO[1])
    # Glowing dual-neon smart bezel (outer pink, inner electric cyan)
    c.box(8, 10, 26, 38, PINK[4])
    c.vline(8, 10, 38, PINK[5])
    c.hline(8, 26, 10, PINK[5])
    c.box(9, 11, 25, 37, CYAN[6], CYAN[0])

    # Reflective AR Mirror Screen Interior (x: 10..24, y: 12..36)
    c.rect(10, 12, 24, 36, NAVY[0])
    # Subtle mirror glass diagonal sheen bands
    c.line(10, 18, 16, 12, CYAN[1])
    c.line(10, 19, 17, 12, CYAN[2])
    c.line(17, 36, 24, 29, CYAN[1])

    # Holographic Outfit Telemetry Silhouette (center x: 14..20, y: 16..31)
    # Holo head/visor target
    c.box(16, 15, 18, 17, CYAN[5], TEAL[2])
    c.set(17, 16, WHITE[6])
    # Holo wireframe tech-jacket torso
    c.box(14, 18, 20, 25, TEAL[5], CYAN[1])
    c.hline(15, 19, 18, WHITE[6])
    c.vline(17, 18, 25, CYAN[6])
    c.line(14, 19, 12, 23, TEAL[4])       # holo left sleeve wireframe
    c.line(20, 19, 22, 23, TEAL[4])       # holo right sleeve wireframe
    # Holo pants scan lines
    c.vline(15, 26, 31, TEAL[4])
    c.vline(19, 26, 31, TEAL[4])
    c.hline(13, 21, 22, YELLOW[5])        # active laser scan line across torso!

    # Floating AR HUD widgets on mirror edges
    # Top-left swatch bars
    c.hline(11, 13, 13, PINK[5])
    c.hline(11, 12, 15, YELLOW[5])
    # Right-side sizing & telemetry bars
    c.hline(22, 23, 14, CYAN[6])
    c.hline(21, 23, 16, PINK[5])
    c.hline(22, 23, 27, YELLOW[5])
    c.hline(21, 23, 29, TEAL[5])
    # Bottom touch carousel icons
    for tx, col in ((12, CYAN[6]), (15, PINK[5]), (18, YELLOW[5]), (21, TEAL[5])):
        c.rect(tx, 34, tx + 1, 35, col)

    # 3/4 Overhead Canopy & 3D Depth-Scanner Hood (x: 3..28, y: 1..9 — 8px deep!)
    c.box(3, 1, 28, 6, OUTLINE, STEEL[3])
    c.rect(4, 2, 27, 5, STEEL[4])
    c.hline(4, 26, 2, CWHITE[5])          # top-left hood highlight
    # Cooling vents on top surface
    for vx in (7, 9, 11, 22, 24):
        c.hline(vx, vx, 4, KURO[1])
    # Overhanging front sensor brow (y: 6..9)
    c.box(3, 6, 28, 9, OUTLINE, KURO[2])
    c.hline(4, 27, 7, STEEL[5])
    # 3D body-tracking camera array in center of brow
    c.rect(13, 7, 21, 8, KURO[0])
    c.set(15, 7, RED[4])
    c.set(17, 7, WHITE[6])
    c.set(19, 7, CYAN[6])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w01-fsh-tatt.png — 48x32 (3x2, Class A)
# 발광 LED 타투·피부 회로 시술 의자 + 잉크 트롤리
# ---------------------------------------------------------------------------
def gen_fsh_tatt() -> Canvas:
    c = Canvas(48, 32)

    # --- PART A: Reclining Cyber-Tattoo Chair (x: 2..31, y: 2..29) ---
    # Heavy hydraulic steel floor base (x: 7..25, y: 24..29)
    c.box(7, 24, 25, 29, OUTLINE, KURO[2])
    c.rect(8, 25, 24, 27, STEEL[3])
    c.hline(8, 24, 25, STEEL[5])
    c.hline(10, 22, 28, CYAN[5])          # sterile cyan base LED strip
    # Hydraulic central piston (x: 14..18, y: 20..25)
    c.box(14, 20, 18, 25, OUTLINE, STEEL[4])
    c.vline(15, 21, 24, CWHITE[4])

    # Back armrest (3/4 depth behind cushion, x: 10..21, y: 9..11)
    c.box(10, 9, 21, 11, OUTLINE, KURO[3])
    c.hline(11, 20, 10, CYAN[4])

    # Reclined Headrest & Upper Backrest (angled left-top, x: 2..12, y: 8..18)
    # 3/4 Top cushion surface of headrest (x: 2..8, y: 8..13)
    c.box(2, 8, 8, 15, OUTLINE, KURO[2])
    c.rect(3, 9, 7, 12, KURO[4])          # top leather plane
    c.rect(4, 10, 6, 11, KURO[1])         # ergonomic head cradle recess
    c.hline(3, 7, 13, PINK[5])            # magenta LED piping seam
    # Contoured Torso Backrest (x: 8..16, y: 11..19)
    c.box(8, 11, 16, 19, OUTLINE, KURO[2])
    c.rect(9, 12, 15, 16, KURO[3])        # visible 3/4 top face of cushion
    c.hline(9, 15, 12, KURO[4])
    c.vline(11, 12, 16, KURO[1])          # quilted rib seam
    c.vline(13, 12, 16, KURO[1])
    c.hline(9, 15, 17, CYAN[5])           # glowing cyan side piping

    # Main Seat Bed (x: 15..24, y: 13..21)
    c.box(15, 13, 24, 21, OUTLINE, KURO[1])
    c.rect(16, 14, 23, 18, KURO[3])       # 3/4 top seat plane
    c.hline(16, 22, 14, KURO[4])
    c.vline(19, 14, 18, KURO[2])
    c.hline(16, 23, 19, CYAN[6])          # bright cyan edge trim
    c.hline(16, 23, 20, STEEL[2])

    # Angled Leg-Rest Extension (right-front, x: 24..31, y: 15..25)
    c.box(24, 15, 30, 23, OUTLINE, KURO[2])
    c.rect(25, 16, 29, 20, KURO[3])
    c.hline(25, 28, 16, KURO[4])
    c.hline(25, 29, 21, PINK[4])
    # Chrome footrest stirrup at end (x: 28..31, y: 22..25)
    c.box(28, 22, 31, 25, OUTLINE, STEEL[4])
    c.hline(29, 30, 23, CWHITE[5])

    # Foreground Armrest (3/4 front depth! x: 11..22, y: 18..22)
    c.box(11, 18, 22, 21, OUTLINE, KURO[3])
    c.hline(12, 21, 19, KURO[5])          # padded top of front armrest
    c.vline(13, 21, 23, STEEL[4])         # armrest chrome bracket

    # Overhead Articulated Cyber-Laser Tattoo Servo Arm (x: 12..23, y: 2..12)
    c.vline(13, 4, 11, OUTLINE)
    c.vline(14, 3, 11, STEEL[5])          # vertical spine mount
    c.hline(14, 20, 3, OUTLINE)
    c.hline(14, 21, 4, CWHITE[5])         # upper chrome boom
    c.hline(15, 21, 5, STEEL[3])
    c.rect(19, 3, 20, 5, CYAN[6])         # servo joint LED
    # Laser needle emitter head poised over seat
    c.box(20, 5, 23, 9, OUTLINE, KURO[2])
    c.vline(21, 6, 8, STEEL[5])
    c.set(21, 9, PINK[5])                 # glowing laser tip!
    c.set(22, 9, RED[4])
    c.set(21, 10, WHITE[6])               # precision laser focal spark

    # --- PART B: Glowing Ink-Cartridge Tech Trolley (x: 33..46, y: 6..29) ---
    # 4 vertical steel frame legs
    for lx in (34, 45):
        c.vline(lx, 9, 28, OUTLINE)
    c.vline(35, 14, 28, STEEL[4])
    c.vline(44, 14, 28, STEEL[2])
    # Caster wheels
    c.rect(34, 28, 35, 29, OUTLINE)
    c.rect(44, 28, 45, 29, OUTLINE)

    # Bottom supply shelf (y: 23..27)
    c.box(34, 23, 45, 27, OUTLINE, KURO[2])
    c.hline(35, 44, 24, STEEL[3])
    c.rect(36, 24, 39, 26, CWHITE[3])     # sterile gauze pack
    c.rect(41, 24, 43, 26, CYAN[4])       # sanitizer bottle

    # Middle Digital Power Module (y: 16..21)
    c.box(34, 16, 45, 21, OUTLINE, KURO[1])
    c.hline(35, 44, 17, STEEL[4])
    c.rect(36, 18, 40, 19, TEAL[5])       # glowing voltage readout
    c.set(42, 18, PINK[5])
    c.set(43, 18, YELLOW[5])

    # 3/4 Top Tray with Glowing Cyber-Ink Vials (x: 33..46, y: 6..14)
    c.box(33, 8, 46, 14, OUTLINE, STEEL[3])
    c.rect(34, 9, 45, 12, KURO[2])        # recessed tray interior
    c.hline(34, 45, 8, CWHITE[4])         # top tray rim
    c.hline(34, 45, 13, STEEL[4])         # front tray lip

    # 4 Luminous Tattoo Ink Cartridges standing upright (y: 5..11)
    vials = [
        (35, CYAN[6], CYAN[4]),
        (38, PINK[5], PINK[3]),
        (41, LIME[6], LIME[4]),
        (43, YELLOW[5], ORANGE[4]),
    ]
    for vx, v_hi, v_lo in vials:
        c.set(vx, 5, OUTLINE)
        c.set(vx + 1, 5, STEEL[5])        # bottle cap
        c.vline(vx, 6, 10, v_hi)
        c.vline(vx + 1, 6, 10, v_lo)
        c.set(vx, 7, WHITE[6])            # glass specular glint

    return c


# ---------------------------------------------------------------------------
# 7. cp-w01-fsh-hair.png — 32x48 (2x3, Class A)
# 사이버 헤어·염색 캡슐 미용 의자
# ---------------------------------------------------------------------------
def gen_fsh_hair() -> Canvas:
    c = Canvas(32, 48)

    # Rear Structural Chrome Mast connecting base to overhead halo dome
    c.box(14, 16, 17, 38, OUTLINE, STEEL[3])
    c.vline(15, 16, 38, CWHITE[4])

    # 3/4 Hydraulic Disc Base & Chrome U-Footrest (y: 38..46)
    c.box(7, 39, 24, 44, OUTLINE, STEEL[3])
    c.rect(8, 40, 23, 42, STEEL[4])
    c.hline(8, 22, 40, CWHITE[5])         # visible 3/4 disc top highlight
    c.hline(8, 23, 43, CYAN[6])           # neon cyan disc rim
    # Hydraulic column
    c.box(13, 36, 18, 40, OUTLINE, STEEL[4])
    c.vline(14, 37, 39, WHITE[6])
    # Protruding chrome footrest bar in front (x: 10..21, y: 43..46)
    c.vline(11, 42, 45, STEEL[5])
    c.vline(20, 42, 45, STEEL[4])
    c.box(10, 44, 21, 46, OUTLINE, CWHITE[4])

    # Futuristic Capsule Salon Chair (x: 5..26, y: 19..37)
    # Outer white/chrome molded capsule shell
    c.box(5, 20, 26, 36, OUTLINE, CWHITE[3])
    c.hline(7, 24, 19, OUTLINE)
    # Inner dark-plum / obsidian quilted upholstery backrest (x: 8..23, y: 20..29)
    c.box(8, 20, 23, 29, KURO[1], PINK[0])
    c.rect(9, 21, 22, 27, KURO[2])
    c.vline(13, 21, 27, KURO[1])
    c.vline(18, 21, 27, KURO[1])
    c.hline(10, 21, 21, KURO[4])          # backrest top rim

    # Curved 3/4 Wrap-Around Armrests (left x: 5..8, right x: 23..26, y: 23..35)
    c.box(5, 23, 8, 35, OUTLINE, CWHITE[4])
    c.rect(6, 24, 7, 29, WHITE[6])        # 3/4 top plane of left armrest!
    c.vline(6, 30, 34, PINK[5])           # side neon magenta accent strip
    c.box(23, 23, 26, 35, OUTLINE, CWHITE[2])
    c.rect(24, 24, 25, 29, CWHITE[4])     # 3/4 top plane of right armrest!
    c.vline(25, 30, 34, PINK[4])

    # Deep 3/4 Seat Cushion Top Plane + Front Apron (x: 8..23, y: 28..36)
    c.rect(9, 28, 22, 32, KURO[3])        # visible seat top surface
    c.hline(9, 21, 28, KURO[4])
    c.hline(9, 22, 33, CYAN[5])           # glowing seat front piping
    c.rect(8, 34, 23, 35, STEEL[3])       # lower capsule shell apron

    # Overhead Glowing Hair-Coloring Halo Dome (x: 5..26, y: 2..18)
    # Top mast bracket (x: 13..18, y: 2..4)
    c.box(13, 2, 18, 4, OUTLINE, STEEL[4])
    c.hline(14, 17, 3, CYAN[6])
    # Sculpted 3/4 Hemispherical Dome Shell (y: 4..13)
    c.box(7, 4, 24, 12, OUTLINE, CWHITE[3])
    c.box(5, 7, 26, 15, OUTLINE, CWHITE[3])
    c.rect(8, 5, 23, 11, CWHITE[4])       # smooth dome upper surface
    c.rect(9, 5, 16, 8, WHITE[6])         # bright top-left specular dome highlight!
    c.rect(19, 6, 24, 11, STEEL[4])       # right-side shaded curvature
    # Cyber chrome band & status LEDs across dome equator (y: 10..11)
    c.hline(6, 25, 10, KURO[2])
    for lx, col in ((9, CYAN[6]), (12, PINK[5]), (15, YELLOW[5]), (18, PINK[5]), (22, CYAN[6])):
        c.set(lx, 10, col)

    # Tilted 3/4 Glowing Ion-Coloring Halo Ring at Dome Opening (y: 12..17)
    c.box(5, 12, 26, 17, OUTLINE, PINK[4])
    c.hline(6, 25, 12, CYAN[6])           # outer cyan halo ring
    c.hline(7, 24, 13, WHITE[6])          # intense neon core
    # Recessed dark ionized interior visible from 3/4 angle (y: 14..16)
    c.rect(7, 14, 24, 16, INK1)
    c.hline(8, 23, 14, PINK[5])           # inner magenta UV dye emitters
    for ex in range(9, 23, 3):
        c.set(ex, 15, CYAN[5])
    c.hline(7, 24, 17, OUTLINE)

    return c


# ---------------------------------------------------------------------------
# 8. cp-w01-fsh-bag.png — 48x32 (3x2, Class A)
# 방수 테크 백팩·슬링백 진열 테이블
# ---------------------------------------------------------------------------
def gen_fsh_bag() -> Canvas:
    c = Canvas(48, 32)

    # Minimalist Steel Display Table (x: 2..45, y: 11..30)
    # 4 Square steel legs + lower slatted shelf (y: 21..30)
    for lx in (3, 43):
        c.rect(lx, 21, lx + 1, 29, OUTLINE)
        c.vline(lx + 1, 22, 29, STEEL[4] if lx < 20 else STEEL[2])
        c.hline(lx, lx + 1, 30, OUTLINE)
    # Rear legs peeking inside frame
    c.vline(7, 22, 26, KURO[2])
    c.vline(40, 22, 26, KURO[2])

    # Lower slatted steel shelf (x: 5..42, y: 24..28)
    c.box(5, 24, 42, 27, OUTLINE, KURO[2])
    c.hline(6, 41, 25, STEEL[3])
    # Rolled waterproof dry-packs & storage pouches on lower shelf
    c.box(9, 23, 17, 26, OUTLINE, TEAL[2])
    c.hline(10, 16, 24, TEAL[5])
    c.box(21, 23, 29, 26, OUTLINE, KURO[3])
    c.hline(22, 28, 24, ORANGE[4])
    c.box(32, 23, 39, 26, OUTLINE, PINK[2])
    c.hline(33, 38, 24, PINK[5])

    # Crisp 3/4 Tabletop (x: 2..45, y: 11..21 — 10px deep top plane + 2px front edge!)
    c.box(2, 11, 45, 20, OUTLINE, STEEL[3])
    c.rect(3, 12, 44, 19, KURO[3])        # dark brushed gunmetal deck
    c.hline(3, 44, 12, STEEL[5])          # top-left bevel highlight
    c.vline(3, 12, 19, STEEL[5])
    # Front tabletop edge with continuous neon cyan LED channel (y: 20..22)
    c.box(2, 20, 45, 22, OUTLINE, KURO[1])
    c.hline(3, 44, 20, STEEL[5])
    c.hline(4, 43, 21, CYAN[6])

    # --- Backpack 1 (Left, x: 5..16, y: 3..18): Matte Carbon Hardshell Tech Pack ---
    c.hline(7, 15, 18, KURO[1])           # contact shadow on table
    c.hline(9, 12, 3, OUTLINE)            # top carry handle
    c.box(6, 4, 15, 17, OUTLINE, KURO[2])
    # 3/4 Top angled hardshell lid (y: 5..8)
    c.rect(7, 5, 14, 8, KURO[4])
    c.hline(7, 12, 5, STEEL[5])
    # Faceted front shell with glowing neon cyan vertical light strip & fidlock buckles
    c.rect(7, 9, 10, 16, KURO[3])
    c.vline(11, 6, 16, CYAN[6])           # signature LED spine strip
    c.hline(7, 14, 12, KURO[1])
    c.set(8, 12, CWHITE[5])               # silver fidlock buckle
    c.set(13, 12, CWHITE[5])
    # Side pocket
    c.rect(5, 10, 6, 16, OUTLINE)
    c.vline(6, 11, 15, KURO[3])

    # --- Backpack 2 (Center, x: 18..29, y: 4..18): Tactical Modular MOLLE Pack ---
    c.hline(19, 29, 18, KURO[1])
    c.hline(22, 25, 4, OUTLINE)
    c.box(19, 5, 28, 17, OUTLINE, MIDORI[2])
    # 3/4 Top roll-top lid (y: 6..9)
    c.rect(20, 6, 27, 8, MIDORI[4])
    c.hline(20, 25, 6, MIDORI[5])
    # Front MOLLE webbing + neon amber hazard straps
    c.rect(20, 9, 27, 16, MIDORI[2])
    c.vline(21, 7, 16, ORANGE[5])         # left amber compression strap
    c.vline(26, 7, 16, ORANGE[4])         # right amber compression strap
    c.set(21, 11, YELLOW[5])              # glowing buckle
    c.set(26, 11, YELLOW[5])
    c.box(21, 12, 26, 16, OUTLINE, KURO[2])  # front utility pouch
    c.hline(22, 25, 13, YELLOW[5])

    # Tiny glowing holo price stand in front of center bag (x: 29..31, y: 16..18)
    c.rect(29, 16, 31, 18, OUTLINE)
    c.set(30, 17, CYAN[6])

    # --- Sling Bags (Right, x: 32..43, y: 7..18): Pair of Cyber Cross-Body Slings ---
    # Back upright metallic silver-grey sling bag (x: 32..39, y: 7..16)
    c.box(32, 7, 39, 16, OUTLINE, STEEL[4])
    c.hline(33, 38, 8, CWHITE[5])         # 3/4 top curve
    c.line(33, 9, 38, 14, PINK[5])        # diagonal neon magenta waterproof zip!
    c.set(35, 11, WHITE[6])
    # Foreground deep-navy sleek sling bag resting angled (x: 36..43, y: 10..18)
    c.box(36, 10, 43, 18, OUTLINE, NAVY[2])
    c.hline(37, 42, 11, BLUE[4])          # 3/4 top face
    c.hline(37, 42, 14, CYAN[6])          # glowing cyan zipper seam
    c.hline(38, 41, 16, PINK[5])          # brand patch

    return c


# ---------------------------------------------------------------------------
# 9. cp-w01-fsh-cnt.png — 48x32 (3x2, Class A)
# 부티크 네온 아크릴 계산 카운터
# ---------------------------------------------------------------------------
def gen_fsh_cnt() -> Canvas:
    c = Canvas(48, 32)

    # Boutique Counter Body (x: 2..45, y: 9..30)
    # Recessed dark steel toe-kick plinth at bottom (y: 28..30)
    c.box(3, 28, 44, 30, OUTLINE, KURO[1])
    for px in range(6, 43, 4):
        c.set(px, 29, PINK[3])            # floor neon bounce dots

    # Translucent Pink-Rimmed Acrylic Front Facade (x: 2..45, y: 18..28)
    c.box(2, 18, 45, 28, OUTLINE, PINK[1])
    # Hot-pink neon outer acrylic border + 3 illuminated display bays
    c.hline(3, 44, 18, PINK[5])
    c.hline(3, 44, 27, PINK[4])
    c.vline(3, 18, 27, PINK[5])
    c.vline(44, 18, 27, PINK[4])
    c.vline(16, 19, 27, PINK[4])
    c.vline(31, 19, 27, PINK[4])

    # Translucent dark-plum acrylic panels with glossy diagonal reflections
    for bx0, bx1 in ((4, 15), (17, 30), (32, 43)):
        c.rect(bx0, 19, bx1, 26, PINK[0])
        c.hline(bx0, bx1, 19, PINK[2])
        c.line(bx0 + 1, 25, bx0 + 5, 20, PINK[3])
        c.line(bx0 + 2, 25, bx0 + 6, 20, PINK[2])

    # Center Bay Glowing Cyan Holo-Brand Plaque (x: 19..28, y: 21..25)
    c.box(19, 21, 28, 25, KURO[1], INK1)
    c.hline(20, 27, 22, CYAN[6])
    c.hline(21, 26, 23, WHITE[6])
    c.hline(20, 27, 24, TEAL[4])

    # 3/4 Countertop — Obsidian Glass Deck with Hot-Pink Acrylic Rim (x: 2..45, y: 9..17)
    c.box(2, 9, 45, 17, OUTLINE, KURO[1])
    c.box(3, 10, 44, 16, PINK[4], KURO[2])
    c.hline(3, 44, 10, PINK[5])           # back/top neon pink rim
    c.vline(3, 10, 16, PINK[5])           # left neon pink rim
    c.set(3, 10, WHITE[6])                # corner specular
    c.hline(3, 44, 16, PINK[5])           # front countertop neon rim
    c.rect(4, 11, 43, 15, KURO[1])        # glossy obsidian countertop surface

    # --- Countertop Prop 1: Holographic POS Register (x: 7..20, y: 3..14) ---
    # Angled dark terminal base on counter (x: 8..19, y: 10..14)
    c.box(8, 10, 19, 14, OUTLINE, KURO[3])
    c.hline(9, 18, 11, STEEL[5])
    c.hline(10, 17, 13, CYAN[5])
    # Floating Translucent Cyan & Amber Hologram Screen (x: 7..20, y: 3..10)
    c.box(7, 3, 20, 10, CYAN[5], CYAN[1])
    c.hline(8, 19, 3, CYAN[6])
    c.set(8, 3, WHITE[6])
    # Holo chart / checkout receipt lines
    c.hline(9, 14, 5, WHITE[6])
    c.hline(9, 12, 7, YELLOW[5])
    c.hline(9, 15, 8, TEAL[5])
    c.rect(16, 5, 18, 8, PINK[5])         # QR payment holo square
    c.set(17, 6, WHITE[6])

    # NFC Contactless Payment Pad (x: 22..26, y: 12..15)
    c.box(22, 12, 26, 15, OUTLINE, KURO[3])
    c.hline(23, 25, 13, TEAL[5])
    c.set(24, 14, WHITE[6])

    # --- Countertop Prop 2: Two Boutique Shopping Bags (x: 29..42, y: 2..15) ---
    # Bag A: Tall matte-black luxury tech bag (x: 29..36, y: 4..14)
    c.vline(31, 2, 4, PINK[5])            # corded handle
    c.vline(34, 2, 4, PINK[5])
    c.hline(32, 33, 2, PINK[5])
    c.box(29, 4, 36, 14, OUTLINE, KURO[2])
    c.rect(30, 5, 35, 6, PINK[3])         # visible 3/4 open bag top gusset!
    c.vline(30, 7, 13, KURO[3])
    c.rect(32, 9, 34, 11, PINK[5])        # glowing boutique emblem

    # Bag B: Smaller glossy cyan-white gift bag overlapping front-right (x: 35..42, y: 6..15)
    c.vline(37, 5, 6, CYAN[6])
    c.vline(40, 5, 6, CYAN[6])
    c.hline(38, 39, 4, CYAN[6])
    c.box(35, 6, 42, 15, OUTLINE, CYAN[5])
    c.hline(36, 41, 7, WHITE[6])          # 3/4 top fold highlight
    c.rect(36, 8, 41, 14, CYAN[4])
    c.vline(36, 8, 14, CYAN[6])
    c.hline(37, 40, 11, PINK[5])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w01-fsh-catw.png — 64x16 (4x1, Class C, decal=true)
# 쇼룸 LED 런웨이 매트 스트립(바닥)
# ---------------------------------------------------------------------------
def gen_fsh_catw() -> Canvas:
    c = Canvas(64, 16)

    # Flush walkable showroom floor runner (x: 1..62, y: 1..14)
    # Chamfered dark anodized aluminum outer frame
    c.rect(2, 1, 61, 14, OUTLINE)
    c.vline(1, 2, 13, OUTLINE)
    c.vline(62, 2, 13, OUTLINE)

    # Brushed steel bevel lip (top y=2, flush 1px front lip y=13)
    c.hline(2, 61, 2, STEEL[3])
    c.hline(2, 61, 13, KURO[2])
    c.vline(2, 2, 13, STEEL[4])           # left metallic end-cap
    c.vline(61, 2, 13, STEEL[2])          # right metallic end-cap

    # Bright White-Cyan LED Strip Lights along both edges (y=3..4 and y=11..12)
    c.hline(3, 60, 3, CYAN[6])
    c.hline(3, 60, 4, CYAN[4])
    c.hline(3, 60, 11, CYAN[4])
    c.hline(3, 60, 12, CYAN[6])
    # Specular white LED diode nodes spaced cleanly along strips
    for lx in range(4, 60, 4):
        c.set(lx, 3, WHITE[6])
        c.set(lx + 1, 3, CWHITE[5])
        c.set(lx, 12, WHITE[6])
        c.set(lx + 1, 12, CWHITE[5])

    # Walkable Low-Contrast Dark Carbon-Weave Runner Core (x: 3..60, y: 5..10)
    for y in range(5, 11):
        for x in range(3, 61):
            col = KURO[1] if ((x + y) % 2 == 0) else ASPH[1]
            c.set(x, y, col)

    # Subtle vertical panel seam lines dividing the 4-tile modular mat
    for sx in (16, 32, 48):
        c.vline(sx, 5, 10, KURO[0])
        c.vline(sx + 1, 5, 10, KURO[2])

    # Recessed LED Runway Chevron Inlays (`>` arrows centered in each 16px segment)
    for cx in (9, 24, 40, 55):
        # Soft cyan-teal runway guide chevron
        c.set(cx - 1, 6, TEAL[3])
        c.set(cx, 7, CYAN[5])
        c.set(cx + 1, 7, CYAN[6])
        c.set(cx + 1, 8, CYAN[6])
        c.set(cx, 8, CYAN[5])
        c.set(cx - 1, 9, TEAL[3])

    # Tiny magenta threshold pip markers at left & right ends
    c.vline(4, 7, 8, PINK[5])
    c.vline(59, 7, 8, PINK[5])

    return c


# ---------------------------------------------------------------------------
# Build all 10 pieces & 5x2 preview_4x.png (4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, callable]] = [
    ("cp-w01-fsh-rack.png", 48, 32, gen_fsh_rack),
    ("cp-w01-fsh-mann.png", 32, 48, gen_fsh_mann),
    ("cp-w01-fsh-shoe.png", 48, 48, gen_fsh_shoe),
    ("cp-w01-fsh-visr.png", 32, 32, gen_fsh_visr),
    ("cp-w01-fsh-mirr.png", 32, 48, gen_fsh_mirr),
    ("cp-w01-fsh-tatt.png", 48, 32, gen_fsh_tatt),
    ("cp-w01-fsh-hair.png", 32, 48, gen_fsh_hair),
    ("cp-w01-fsh-bag.png",  48, 32, gen_fsh_bag),
    ("cp-w01-fsh-cnt.png",  48, 32, gen_fsh_cnt),
    ("cp-w01-fsh-catw.png", 64, 16, gen_fsh_catw),
]


def build_preview_4x(rendered: list[tuple[str, Image.Image]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 280, 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (filename, im) in enumerate(rendered):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        w, h = im.size

        # Card frame & subtle checkerboard stage
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(sy0, sy1, 12):
            for cx in range(sx0, sx1, 12):
                shade = (32, 30, 48, 255) if ((cx // 12 + cy // 12) % 2 == 0) else (38, 36, 56, 255)
                draw.rectangle([cx, cy, min(cx + 11, sx1), min(cy + 11, sy1)], fill=shade)
        draw.rectangle([sx0, sy0, sx1, sy1], outline=(84, 144, 168, 255))

        # Label
        stem = filename.removesuffix(".png")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {stem} ({w}x{h})", fill=(238, 242, 242, 255))

        # 4x NEAREST centered
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in bottom-right of cell
        ix1, iy1 = sx1 - 6, sy1 - 6
        ix0, iy0 = ix1 - w - 8, iy1 - h - 8
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(20, 18, 31, 255), outline=(196, 112, 136, 255))
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []
    for filename, exp_w, exp_h, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (exp_w, exp_h), f"Size mismatch on {filename}"
        im = canvas.save(PIECES_DIR / filename)
        rendered.append((filename, im))
    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Generated {len(rendered)} pieces -> {PIECES_DIR}")
    print(f"Generated 4x preview -> {preview_path}")


if __name__ == "__main__":
    main()
