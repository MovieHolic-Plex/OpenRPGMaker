#!/usr/bin/env python3
"""OGv2 Pirate Isles Ship Deck Batch 3: Seamless Deck Terrain + 4 Set-Piece Props.

Pure 1-Pass Carbon Medium procedural pixel-art generator locked strictly to
`harness/object-gen-v2/palettes/pirate-isles.json`:
  1. pi-ship-deck-terrain.png   (64x64, 4x4t) - 100% opaque low-contrast seamless deck planking
  2. pi-ship-capstan-bell.png   (32x32, 2x2t) - 3/4 oak anchor capstan & brass ship's bell belfry
  3. pi-ship-rules-post.png     (16x32, 1x2t) - Oak timber post w/ Pirate Code parchment, wax seal & dirk
  4. pi-ship-rigging-shroud.png (32x48, 2x3t) - 3/4 oak channel deadeyes & taut hemp ratline shroud ladder
  5. pi-ship-deck-lantern.png   (16x32, 1x2t) - Iron-banded oak bollard, coiled hawser & gimbaled storm lantern

Also renders `tiledata/pirate-isles/ship-deck-ogv2/sheet_b3_4x.png` for visual QA.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
OUT_DIR = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "sheet_b3_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], thick: int = 1
    ) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.p(x0, y0, c)
            else:
                r = thick // 2
                self.rect(x0 - r, y0 - r, x0 + (thick - 1 - r), y0 + (thick - 1 - r), c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)


def _hsh(a: int, b: int, seed: int = 17) -> int:
    n = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0x7FFFFFFF


# ==============================================================================
# 1. pi-ship-deck-terrain.png (64x64 = 4x4 tiles, --terrain low-contrast master)
# ==============================================================================
def build_ship_deck_terrain() -> Canvas:
    """Warm weathered teak/oak galleon deck planking (4px planks = 4 per 16px tile).

    Locked strictly to neighboring shades in `floorwood`, `wood`, `cedar`:
      - joint_deep = floorwood[1] #503637 (L=36.33) - deep pitch-caulked butt-joint
      - joint_mid  = cedar[1]     #513e43 (L=38.61) - weathered caulk & treenail peg
      - seam_caulk = wood[3]      #594242 (L=40.41) - horizontal pitch-caulked seam
      - teak_body  = floorwood[2] #6e5048 (L=46.09) - warm golden-brown teak plank face
      - cedar_body = cedar[2]     #6d5857 (L=48.12) - sea-salt weathered plank face
      - oak_lit    = wood[4]      #715954 (L=48.68) - sunlit oak top plank bevel
    Total OKLab span = 48.68 - 36.33 = 12.35 (<= 18.0), mean adj |dL| ~ 2.25 (<= 2.8).
    """
    cv = Canvas(64, 64)
    joint_deep = R["floorwood"][1] # L=36.33
    joint_mid = R["cedar"][1]      # L=38.61
    seam_caulk = R["wood"][3]      # L=40.41
    teak_body = R["floorwood"][2]  # L=46.09
    cedar_body = R["cedar"][2]     # L=48.12
    oak_lit = R["wood"][4]         # L=48.68

    # Staggered butt-joint positions inside each 16x16 sub-tile (kept in u=3..12 so
    # treenails at u-2 / u+2 never touch u=0 or u=15 sub-tile borders!).
    # Row 0 (ty=0) puts a crisp staggered butt-joint in every 4px plank of every 16x16
    # sub-tile so each 16x16 tile in row 0 also tiles seamlessly & crisply on its own!
    # Rows 1..3 stagger joints every 16-32px across the 64px width for long galleon planks.
    row0_joints = [
        (4, 11, 6, 12),
        (5, 12, 3, 9),
        (3, 10, 7, 12),
        (6, 11, 4, 10),
    ]
    lower_joints: dict[tuple[int, int, int], int] = {
        # ty=1 (planks every 24-32px)
        (0, 1, 0): 5,  (2, 1, 0): 7,
        (1, 1, 1): 11, (3, 1, 1): 10,
        (0, 1, 2): 8,  (2, 1, 2): 4,
        (1, 1, 3): 6,  (3, 1, 3): 12,
        # ty=2
        (0, 2, 0): 10, (2, 2, 0): 9,
        (1, 2, 1): 4,  (3, 2, 1): 6,
        (0, 2, 2): 12, (2, 2, 2): 11,
        (1, 2, 3): 7,  (3, 2, 3): 5,
        # ty=3
        (1, 3, 0): 5,  (3, 3, 0): 8,
        (0, 3, 1): 11, (2, 3, 1): 10,
        (1, 3, 2): 4,  (3, 3, 2): 12,
        (0, 3, 3): 6,  (2, 3, 3): 9,
    }

    for ty in range(4):
        for tx in range(4):
            for p_idx in range(4):
                py0 = ty * 16 + p_idx * 4
                jx = (
                    row0_joints[tx][p_idx]
                    if ty == 0
                    else lower_joints.get((tx, ty, p_idx), -1)
                )

                # Canonical plank tone at u=0 and u=15 is locked per p_idx so ALL 16
                # sub-tiles wrap seamlessly at every 16px boundary AND 64px edge.
                canon_top = oak_lit if (p_idx % 2 == 0) else cedar_body
                canon_mid = teak_body
                canon_seam = seam_caulk

                for u in range(16):
                    x = tx * 16 + u
                    seg = 0 if (jx < 0 or u < jx) else 1
                    seg_hash = _hsh(tx * 2 + seg, ty * 4 + p_idx, 31)
                    top_c = oak_lit if (seg_hash % 3 != 0) else cedar_body
                    body_c = teak_body if (seg_hash % 3 != 0) else cedar_body
                    body_low = teak_body

                    for vv in range(4):
                        y = py0 + vv
                        if u in (0, 15):
                            if vv == 0:
                                c = canon_top
                            elif vv in (1, 2):
                                c = canon_mid
                            else:
                                c = canon_seam
                            cv.p(x, y, c)
                            continue

                        if vv == 3:
                            # Pitch-caulked horizontal plank seam
                            if u == jx:
                                c = joint_deep
                            elif jx > 0 and u == jx - 1:
                                c = joint_mid
                            else:
                                c = seam_caulk
                        elif u == jx:
                            # Crisp vertical caulked butt-joint
                            c = joint_deep if vv == 2 else joint_mid
                        elif jx > 0 and u == jx - 1:
                            # Slight shadow chamfer at plank end
                            c = seam_caulk if vv == 2 else teak_body
                        elif jx > 0 and u == jx + 1:
                            # Fresh lit edge of next plank
                            c = oak_lit if vv in (0, 1) else cedar_body
                        elif jx > 0 and vv == 1 and u in (jx - 2, jx + 2):
                            # Flanking wooden treenail pegs beside butt-joint
                            c = seam_caulk if u == jx - 2 else teak_body
                        else:
                            # Main horizontal plank face + subtle elongated wood grain streaks
                            if vv == 0:
                                c = top_c
                            elif vv == 1:
                                c = body_c
                            else:
                                g_pos = 2 + (seg_hash % 8)
                                if u in (g_pos, g_pos + 1, g_pos + 2) and (
                                    jx < 0 or abs(u - jx) >= 3
                                ):
                                    c = seam_caulk if u == g_pos + 1 else cedar_body
                                else:
                                    c = body_low
                        cv.p(x, y, c)

    return cv


# ==============================================================================
# 2. pi-ship-capstan-bell.png (32x32 = 2x2 tiles)
# ==============================================================================
def build_capstan_bell() -> Canvas:
    """Left: 3/4 dark-oak anchor capstan w/ iron bands, hemp cable & 4 capstan bars.
    Right: curved oak A-frame deck belfry w/ gleaming brass ship's bell & pull-rope.
    """
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # --- Ground contact shadows (100% opaque darkwood[1]) ---
    cv.ellipse(9.5, 26.5, 6.8, 3.0, dw[1])
    cv.rect(18, 26, 30, 29, dw[1])
    cv.p(18, 26, CLEAR)
    cv.p(30, 26, CLEAR)

    # ==========================================================================
    # LEFT HALF (x=1..17): 3/4 Heavy Oak Anchor Capstan
    # ==========================================================================
    # Back-top capstan bars (NW and NE) in shallow 3/4 horizontal foreshortening
    # NW bar: (6, 9) -> (1, 6)
    cv.line(6, 9, 1, 6, dw[2], thick=2)
    cv.line(6, 8, 2, 6, cd[3], thick=1)
    cv.p(1, 6, st[4])  # iron bar tip ferrule
    # NE bar: (12, 9) -> (17, 6)
    cv.line(12, 9, 17, 6, dw[2], thick=2)
    cv.line(12, 8, 16, 6, wd[5], thick=1)
    cv.p(17, 6, st[3])

    # Bolted iron ratchet pawl ring base (centered at 9, 25)
    cv.ellipse(9.0, 25.0, 6.2, 2.8, dw[0])
    cv.ellipse(9.0, 24.6, 5.6, 2.3, st[1])
    cv.ellipse(9.0, 24.2, 5.0, 1.9, st[2])
    # Ratchet pawl teeth highlights around base ring
    for tx, ty in ((4, 24), (6, 26), (9, 26), (12, 26), (14, 24)):
        cv.p(tx, ty, st[4])
        cv.p(tx, ty + 1, dw[0])

    # Lower flared wooden whelps skirt (y=21..24)
    for y in range(21, 25):
        cv.hline(4, 14, y, dw[1])
        cv.hline(5, 13, y, dw[2])
        cv.hline(6, 11, y, wd[3])
        cv.p(7, y, wd[4])
        cv.p(10, y, dw[1])  # vertical whelp rib groove

    # Coiled thick hemp anchor hawser wrapped around capstan waist (y=14..21)
    for y in range(14, 22):
        cv.hline(4, 14, y, dw[1])
        row_band = (y - 14) % 2
        for x in range(5, 14):
            twist = (x + y) % 3
            if x <= 6:
                c = sw[3] if twist != 0 else yl[3]
            elif x <= 10:
                if row_band == 0:
                    c = yl[4] if twist == 1 else sw[3]
                else:
                    c = sw[2] if twist == 0 else yl[3]
            elif x <= 12:
                c = sw[2] if twist != 0 else sw[1]
            else:
                c = sw[1]
            cv.p(x, y, c)
    # Trailing anchor rope tail coiling onto deck at bottom-right of capstan
    cv.line(12, 22, 16, 27, sw[1], thick=2)
    cv.line(12, 22, 15, 27, sw[3], thick=1)
    cv.p(16, 28, yl[3])
    cv.p(15, 28, sw[2])

    # Capstan upper drumhead (3/4 cylinder top + iron hoop w/ square bar sockets, y=7..13)
    for y in range(10, 14):
        cv.hline(3, 15, y, dw[0])
        if y in (11, 12):
            # Forged iron drum band with square sockets
            cv.hline(4, 14, y, st[1])
            cv.hline(5, 11, y, st[3])
            cv.hline(6, 8, y, st[4])
            cv.p(6, 11, dw[0])
            cv.p(9, 12, dw[0])
            cv.p(12, 11, dw[0])
        else:
            cv.hline(4, 14, y, dw[2])
            cv.hline(5, 12, y, wd[3])
            cv.hline(6, 9, y, wd[4])

    # Drumhead 3/4 circular oak cap clearly visible on top (centered at 9.0, 9.0)
    cv.ellipse(9.0, 9.0, 5.8, 2.8, dw[1])
    cv.ellipse(9.0, 8.8, 5.1, 2.2, wd[3])
    cv.ellipse(8.6, 8.6, 4.1, 1.7, wd[4])
    cv.ellipse(8.2, 8.4, 2.8, 1.1, cd[3])
    cv.hline(5, 13, 9, wd[3])
    cv.vline(9, 7, 10, wd[3])
    # Gleaming brass center spindle cap
    cv.rect(8, 8, 10, 9, og[2])
    cv.p(8, 8, yl[5])
    cv.p(9, 8, og[4])

    # Front-projecting capstan bars (SW and SE) in shallow 3/4 horizontal plane!
    # SW bar: (5, 11) -> (0, 14)
    cv.line(5, 12, 0, 15, dw[0], thick=1)
    cv.line(5, 11, 0, 14, wd[3], thick=2)
    cv.line(5, 11, 1, 13, cd[4], thick=1)
    cv.p(0, 14, st[4])
    cv.p(0, 15, st[2])
    # SE bar: (13, 11) -> (17, 14)
    cv.line(13, 12, 17, 15, dw[0], thick=1)
    cv.line(13, 11, 17, 14, dw[3], thick=2)
    cv.line(13, 11, 16, 13, wd[5], thick=1)
    cv.p(17, 14, st[3])

    # ==========================================================================
    # RIGHT HALF (x=18..31): Curved Oak A-Frame Belfry & Gleaming Brass Ship's Bell
    # ==========================================================================
    # Deck sill beam & iron mounting brackets (y=25..28)
    cv.rect(18, 26, 30, 28, dw[0])
    cv.hline(19, 29, 26, wd[3])
    cv.hline(19, 29, 27, dw[2])
    for fx in (18, 28):
        cv.rect(fx, 25, fx + 2, 28, st[1])
        cv.p(fx + 1, 26, st[4])
        cv.p(fx, 27, st[3])

    # Curved A-frame oak uprights tapering gracefully upward (y=6..25)
    for y in range(6, 26):
        if y >= 18:
            lx, rx_p = 18, 30
        elif y >= 11:
            lx, rx_p = 19, 29
        else:
            lx, rx_p = 20, 28
        # Left curved timber post (3px wide)
        cv.p(lx, y, dw[1])
        cv.p(lx + 1, y, wd[4] if y < 20 else wd[3])
        cv.p(lx + 2, y, dw[2])
        # Right curved timber post (3px wide)
        cv.p(rx_p - 2, y, wd[3])
        cv.p(rx_p - 1, y, dw[3])
        cv.p(rx_p, y, dw[0])

    # Arched 3/4 oak belfry crown & top cornice (y=3..7, x=19..29)
    cv.rect(20, 4, 28, 7, dw[0])
    cv.rect(19, 5, 29, 6, dw[1])
    cv.hline(21, 27, 3, dw[1])
    cv.hline(20, 28, 4, cd[3])
    cv.hline(19, 29, 5, wd[4])
    cv.hline(20, 28, 6, dw[3])
    # Brass finial acorn atop belfry arch (24, 1..3)
    cv.rect(24, 2, 25, 3, og[3])
    cv.p(24, 1, yl[4])
    cv.p(24, 2, og[5])
    cv.p(20, 6, st[4])
    cv.p(28, 6, st[3])

    # Iron bell headstock yoke (y=7..9, x=23..26)
    cv.rect(23, 7, 26, 9, st[1])
    cv.hline(23, 25, 8, st[4])

    # Gleaming Brass Ship's Bell (x=21..28, y=9..19)
    bell_rows = [
        (10, 23, 26),  # crown shoulder
        (11, 22, 27),  # upper waist
        (12, 22, 27),
        (13, 22, 27),
        (14, 22, 27),
        (15, 21, 28),  # flaring sound-bow
        (16, 21, 28),  # wide sound-bow rim
        (17, 20, 29),  # lip flare
        (18, 21, 28),  # 3/4 curved bottom rim
    ]
    for y, bx0, bx1 in bell_rows:
        for x in range(bx0, bx1 + 1):
            if x == bx0 or x == bx1:
                c = og[0] if x == bx1 else og[1]
            elif y == 18:
                # 3/4 dark hollow underside of bell mouth with bright front rim
                c = og[0] if 23 <= x <= 26 else og[2]
            else:
                rel = x - bx0
                if rel == 1:
                    c = og[4]
                elif rel == 2:
                    c = yl[5] if y in (11, 16, 17) else og[5]
                elif rel == 3:
                    c = og[4] if y not in (13, 17) else yl[4]
                elif rel == 4:
                    c = og[3]
                else:
                    c = og[2] if rel == 5 else og[1]
            cv.p(x, y, c)
    # Decorative horizontal molding band on bell waist (y=15)
    cv.p(22, 15, yl[4])
    cv.p(23, 15, yl[5])
    cv.p(24, 15, og[4])
    cv.p(25, 15, og[3])
    # Brass clapper ball peeking beneath bell mouth (y=18..20)
    cv.rect(24, 18, 25, 20, og[2])
    cv.p(24, 19, yl[4])

    # Knotted white/hemp bell lanyard (monkey's fist pull-rope, y=20..25)
    cv.p(24, 20, sw[3])
    cv.p(25, 21, cr[4])
    cv.p(25, 22, sw[4])
    cv.rect(25, 23, 26, 24, cr[5])  # monkey's fist knot
    cv.p(26, 24, sw[3])
    cv.p(25, 25, sw[2])

    return cv


# ==============================================================================
# 3. pi-ship-rules-post.png (16x32 = 1x2 tiles)
# ==============================================================================
def build_rules_post() -> Canvas:
    """Weathered dark-oak ship post w/ Pirate Code parchment, crimson wax seal,
    pinned dirk hilt (1px abstract squiggles ONLY, zero text), bolted iron base.
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    cr = R["cream"]
    yl = R["yellow"]
    sw = R["straw"]
    rd = R["red"]
    og = R["orange"]

    # Ground contact shadow (y=29..30)
    cv.rect(3, 29, 12, 30, dw[1])
    cv.p(3, 30, CLEAR)
    cv.p(12, 30, CLEAR)

    # Heavy square dark-oak post (x=5..10, y=2..29)
    for y in range(2, 29):
        cv.p(5, y, dw[1])
        cv.p(6, y, wd[4])
        cv.p(7, y, wd[3])
        cv.p(8, y, dw[3])
        cv.p(9, y, dw[2])
        cv.p(10, y, dw[0])

    # 3/4 Top square end-grain cap (y=1..4, x=5..10)
    cv.hline(6, 9, 1, dw[1])
    cv.hline(5, 10, 2, cd[3])
    cv.hline(5, 10, 3, wd[5])
    cv.p(7, 2, wd[3])
    cv.p(8, 3, wd[4])
    cv.p(5, 2, dw[1])
    cv.p(10, 2, dw[1])
    # Upper forged iron collar band (y=4..5)
    cv.hline(5, 10, 4, st[1])
    cv.hline(6, 8, 4, st[4])
    cv.hline(5, 10, 5, st[2])
    cv.p(6, 5, st[3])

    # Bolted iron strap base shoe (x=3..12, y=25..29)
    cv.rect(4, 25, 11, 29, st[1])
    cv.rect(3, 27, 12, 29, dw[0])
    cv.hline(4, 11, 27, st[2])
    cv.hline(5, 9, 26, st[3])
    cv.hline(4, 11, 28, st[1])
    # Bright iron deck bolts
    cv.p(4, 28, st[5])
    cv.p(11, 28, st[4])
    cv.p(7, 26, st[4])

    # Weathered oak notice backing board (x=1..14, y=6..23)
    cv.rect(1, 6, 14, 23, dw[0])
    # 3/4 top ledge of wooden board (y=6..7)
    cv.hline(2, 13, 6, cd[3])
    cv.hline(2, 13, 7, wd[4])
    # Board face & dark-oak frame
    cv.rect(2, 8, 13, 22, dw[2])
    cv.vline(2, 8, 22, wd[3])
    cv.hline(2, 13, 22, dw[1])

    # Pinned weathered Pirate Code / Sailing Articles parchment (x=3..12, y=8..21)
    for y in range(8, 22):
        for x in range(3, 13):
            # Notched/weathered bottom-right curl & ragged edge
            if y == 21 and x in (3, 11, 12):
                continue
            if y == 20 and x == 12:
                cv.p(x, y, sw[2])  # curled corner shadow
                continue
            if y == 8:
                c = cr[6] if x < 9 else cr[5]
            elif y == 21 or x == 12:
                c = sw[3] if (x + y) % 2 == 0 else cr[3]
            elif x == 3:
                c = cr[5] if y < 16 else cr[4]
            else:
                c = cr[5] if (x + y * 3) % 5 == 0 else (yl[4] if (x + y) % 3 == 0 else cr[4])
            cv.p(x, y, c)

    # Abstract 1px horizontal ink squiggle dots ONLY (strictly non-glyph broken dashes)
    squiggle_rows = [
        (10, (4, 5, 7, 8)),
        (12, (4, 6, 7, 9, 10)),
        (14, (4, 5, 7, 8, 10)),
        (16, (4, 6, 8, 9)),
    ]
    for sy, xs in squiggle_rows:
        for sx in xs:
            cv.p(sx, sy, wd[2] if (sx + sy) % 2 == 0 else cr[2])

    # Crimson Red Wax Seal & Ribbon Tails (x=4..6, y=18..22)
    cv.rect(4, 18, 6, 20, rd[1])
    cv.p(4, 18, rd[3])
    cv.p(5, 18, rd[4])  # specular wax highlight
    cv.p(5, 19, rd[2])
    cv.p(4, 19, rd[3])
    # Hanging twin ribbon tails extending slightly past parchment bottom
    cv.p(4, 21, rd[2])
    cv.p(6, 21, rd[1])
    cv.p(4, 22, rd[1])

    # Iron nail tack at top-left of parchment
    cv.p(4, 9, st[4])

    # Pirate Dirk / Dagger pinning top-right corner of parchment! (x=10..15, y=5..11)
    # Buried steel blade tip entering parchment at (10, 10..11)
    cv.p(10, 11, dw[1])  # puncture shadow
    cv.p(10, 10, st[4])
    cv.p(11, 9, st[5])
    cv.p(11, 10, st[2])
    # Brass S-crossguard (x=10..13, y=8..10)
    cv.p(10, 8, og[4])
    cv.p(11, 8, yl[5])
    cv.p(12, 9, og[3])
    cv.p(13, 10, og[2])
    # Dark leather-wrapped grip (x=12..14, y=6..8)
    cv.p(12, 7, dw[3])
    cv.p(13, 7, wd[3])
    cv.p(12, 8, dw[1])
    cv.p(13, 6, dw[2])
    # Gleaming brass pommel cap (x=14..15, y=5..6)
    cv.rect(14, 5, 15, 6, og[3])
    cv.p(14, 5, yl[5])

    return cv


# ==============================================================================
# 4. pi-ship-rigging-shroud.png (32x48 = 2x3 tiles)
# ==============================================================================
def build_rigging_shroud() -> Canvas:
    """Tall 3/4 wooden ship shroud chainplates & taut hemp rope ratline ladder.
    Bottom row (y=32..47): dark-oak channel ledge w/ 3 hardwood deadeye pairs & iron straps.
    Upper rows (y=0..31): 3 taut diagonal shrouds tapering inward w/ crisp ratline rungs.
    """
    cv = Canvas(32, 48)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]

    def shroud_xs(y: int) -> tuple[int, int, int]:
        # Smooth inward taper from y=29 (x=6, 16, 25) up to y=1 (x=11, 16, 20)
        t = max(0.0, min(1.0, (29.0 - y) / 28.0))
        lx = int(round(6.0 + 5.0 * t))
        mx = 15
        rx = int(round(25.0 - 5.0 * t))
        return lx, mx, rx

    # ==========================================================================
    # UPPER ROWS (y=1..30): 3 Taut Tarred-Hemp Shrouds + Horizontal Ratline Rungs
    # ==========================================================================
    # Horizontal hemp ratline rungs every 4px (y=5, 9, 13, 17, 21, 25)
    rung_ys = (5, 9, 13, 17, 21, 25)
    for ry in rung_ys:
        lx, mx, rx = shroud_xs(ry)
        for x in range(lx + 1, rx):
            # Subtle 1px catenary sag between shrouds for organic rope feel
            mid_l = (lx + mx) // 2
            mid_r = (mx + rx) // 2
            sag = 1 if x in (mid_l, mid_r) else 0
            cv.p(x, ry + sag, sw[4] if (x % 2 == 0) else yl[3])
            cv.p(x, ry + sag + 1, dw[2])

    # Draw 3 taut 2px-wide tarred/braided shroud cables (y=1..30)
    for y in range(1, 31):
        lx, mx, rx = shroud_xs(y)
        for sx in (lx, mx, rx):
            # Left lit strand + right shaded tarred strand
            twist = (y + sx) % 3
            lit_c = sw[3] if twist == 0 else (yl[2] if twist == 1 else wd[4])
            shd_c = dw[2] if twist != 2 else wd[2]
            cv.p(sx, y, lit_c)
            cv.p(sx + 1, y, shd_c)

    # Clove-hitch rope knots where ratline rungs tie onto the 3 shrouds
    for ry in rung_ys:
        lx, mx, rx = shroud_xs(ry)
        for sx in (lx, mx, rx):
            cv.p(sx, ry, yl[4])
            cv.p(sx + 1, ry, sw[3])
            cv.p(sx, ry + 1, sw[2])

    # Top wooden futtock stave / sheer-pole binding upper shrouds (y=1..3, x=10..22)
    cv.rect(10, 1, 22, 3, dw[1])
    cv.hline(10, 22, 1, cd[3])
    cv.hline(10, 22, 2, wd[4])
    for kx in (11, 15, 20):
        cv.rect(kx, 1, kx + 1, 3, sw[4])  # seizing lashings
        cv.p(kx + 1, 3, sw[2])

    # Lower sheer-pole iron/oak bar just above upper deadeyes (y=28..29, x=5..27)
    cv.hline(5, 27, 28, st[3])
    cv.hline(5, 27, 29, st[1])

    # ==========================================================================
    # BOTTOM ROW (y=30..47): Oak Channel Ledge, 3 Deadeye Pairs & Iron Chainplates
    # ==========================================================================
    # Ground/bulwark shadow under channel ledge & chainplates (y=41..47)
    cv.rect(2, 42, 29, 44, dw[1])
    for cx in (6, 15, 25):
        cv.rect(cx - 2, 43, cx + 3, 47, dw[1])

    # Heavy 3/4 dark-oak channel whale ledge projecting from hull (x=1..30, y=36..42)
    cv.rect(1, 36, 30, 42, dw[0])
    # Sunlit 3/4 top shelf of oak channel (y=36..38)
    cv.hline(2, 29, 36, cd[3])
    cv.hline(2, 29, 37, wd[4])
    cv.hline(2, 29, 38, wd[3])
    # Plank grain & bolt heads on channel shelf
    for bx in (4, 11, 20, 28):
        cv.p(bx, 37, st[4])
    # Front vertical face of oak channel w/ iron rub-band (y=39..41)
    cv.hline(2, 29, 39, dw[3])
    cv.hline(2, 29, 40, st[2])
    cv.hline(3, 27, 40, st[3])
    cv.hline(2, 29, 41, dw[1])

    # 3 Deadeye rigging assemblies at x_centers = (6, 15, 25)
    deadeye_cols = (6, 15, 25)
    for cx in deadeye_cols:
        # 1) Upper round hardwood deadeye (y=29..33) seized to shroud base
        cv.rect(cx - 2, 30, cx + 3, 33, dw[0])
        cv.rect(cx - 1, 29, cx + 2, 33, wd[3])
        cv.hline(cx - 1, cx + 1, 30, cd[3])
        # Rope throat seizing above upper deadeye
        cv.rect(cx, 28, cx + 1, 29, sw[4])
        # 3 triangular deadeye lanyard holes
        cv.p(cx - 1, 31, dw[0])
        cv.p(cx + 1, 31, dw[0])
        cv.p(cx, 32, dw[0])

        # 2) Taut pale-hemp lanyard ropes tensioned between upper & lower deadeyes (y=33..37)
        for ly in range(33, 38):
            cv.p(cx - 1, ly, sw[4] if ly % 2 == 0 else yl[3])
            cv.p(cx, ly, sw[2])
            cv.p(cx + 1, ly, yl[4] if ly % 2 == 1 else sw[3])
            cv.p(cx + 2, ly, dw[1])

        # 3) Lower round hardwood deadeye bound in forged iron strap (y=37..41)
        cv.rect(cx - 2, 37, cx + 3, 41, st[1])
        cv.hline(cx - 2, cx + 2, 37, st[4])  # iron ring highlight
        cv.rect(cx - 1, 38, cx + 2, 40, wd[3])
        cv.p(cx - 1, 38, cd[2])
        # 3 deadeye holes
        cv.p(cx, 38, dw[0])
        cv.p(cx - 1, 39, dw[0])
        cv.p(cx + 1, 39, dw[0])

        # 4) Forged iron chainplate strap & preventer link bolted below channel (y=41..46)
        cv.rect(cx - 1, 41, cx + 2, 46, st[1])
        cv.vline(cx, 41, 45, st[3])
        cv.p(cx, 42, st[5])  # upper chainplate bolt
        cv.p(cx, 45, og[4])  # brass/iron lower preventer bolt

    return cv


# ==============================================================================
# 5. pi-ship-deck-lantern.png (16x32 = 1x2 tiles)
# ==============================================================================
def build_deck_lantern() -> Canvas:
    """Stout iron-banded oak deck bollard w/ coiled mooring rope around base,
    topped with a warmly glowing gimbaled brass-and-iron storm lantern.
    """
    cv = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]

    # Ground contact shadow (y=28..30)
    cv.ellipse(7.5, 27.5, 6.5, 2.6, dw[1])

    # Coiled thick hemp mooring hawser around bollard base (x=1..14, y=22..29)
    cv.ellipse(7.5, 26.2, 6.2, 2.8, dw[0])
    cv.ellipse(7.5, 25.8, 5.6, 2.4, sw[1])
    cv.ellipse(7.5, 25.4, 4.9, 2.0, sw[3])
    cv.ellipse(7.5, 25.2, 3.8, 1.5, dw[2])  # inner coil shadow ring
    cv.ellipse(7.5, 24.6, 4.5, 1.7, yl[3])
    # Individual braided coil highlights & tucked bitter-end tail
    for rx_p, ry_p, rc in (
        (3, 25, yl[4]), (4, 26, sw[4]), (6, 27, yl[3]), (8, 27, sw[3]),
        (10, 26, sw[2]), (5, 28, sw[2]), (7, 28, sw[3]), (9, 28, sw[1]),
    ):
        cv.p(rx_p, ry_p, rc)
    # Rope bitter end extending to bottom-right
    cv.rect(11, 27, 14, 28, dw[1])
    cv.hline(11, 13, 27, sw[3])
    cv.p(14, 27, yl[3])

    # Stout cylindrical/octagonal dark-oak deck bollard (x=4..11, y=14..25)
    for y in range(15, 26):
        cv.p(4, y, dw[0])
        cv.p(5, y, wd[4])
        cv.p(6, y, cd[2] if y % 3 != 0 else wd[4])
        cv.p(7, y, wd[3])
        cv.p(8, y, dw[3])
        cv.p(9, y, dw[2])
        cv.p(10, y, dw[1])
        cv.p(11, y, dw[0])

    # Two heavy forged iron bands around bollard (y=17..18 and y=22..23) + mooring horns
    for by in (17, 22):
        cv.hline(4, 11, by, st[1])
        cv.hline(5, 9, by, st[3])
        cv.hline(5, 7, by, st[4])
        cv.hline(4, 11, by + 1, st[1])
        cv.hline(5, 8, by + 1, st[2])
    # Projecting side iron mooring horns at y=17..18
    cv.rect(2, 17, 3, 18, st[2])
    cv.p(2, 17, st[4])
    cv.rect(12, 17, 13, 18, st[1])
    cv.p(12, 17, st[3])

    # 3/4 Top chamfered oak cap of bollard kissed by warm lantern glow (y=14..15)
    cv.hline(5, 10, 14, og[3])
    cv.hline(6, 9, 14, og[4])  # warm amber light bounce on bollard crown
    cv.hline(4, 11, 15, wd[4])
    cv.p(4, 15, dw[1])
    cv.p(11, 15, dw[1])

    # Iron & brass U-shaped gimbal cradle mounted atop bollard (x=3..12, y=8..14)
    cv.rect(7, 13, 8, 14, st[2])
    cv.p(7, 13, st[4])
    cv.hline(4, 11, 13, st[1])
    cv.vline(3, 8, 12, st[3])
    cv.vline(12, 8, 12, st[2])
    # Brass gimbal trunnion pivot pins at (3, 9) and (12, 9)
    cv.p(3, 9, og[4])
    cv.p(12, 9, og[3])

    # Storm Lantern Brass Oil Reservoir Base (x=4..11, y=11..12)
    cv.hline(4, 11, 12, dw[1])
    cv.hline(5, 10, 12, og[2])
    cv.hline(5, 8, 12, og[3])
    cv.hline(4, 11, 11, st[1])
    cv.hline(5, 9, 11, og[3])
    cv.p(6, 11, yl[4])

    # Glowing Beveled Storm-Glass Panes inside Iron/Brass Cage (x=4..11, y=6..10)
    for y in range(6, 11):
        cv.p(4, y, st[2] if y < 9 else st[1])   # left iron cage strut
        cv.p(11, y, dw[0])                      # right iron cage strut
        for x in range(5, 11):
            dx = abs(x - 7.4)
            dy = abs(y - 8.6)
            d = dx + dy * 0.8
            if d < 1.2:
                c = yl[5]  # white-hot wick heart
            elif d < 2.1:
                c = og[5]  # bright golden flame
            elif d < 3.0:
                c = og[4]  # warm amber glass
            else:
                c = og[3]
            cv.p(x, y, c)
    # Upper brass bezel ring under hood (y=6) & subtle central iron cage wire
    cv.hline(5, 10, 6, og[2])
    cv.hline(6, 8, 6, og[4])
    # Horizontal wire guard across glass waist (y=9, outer edges so flame stays bright)
    cv.p(5, 9, og[2])
    cv.p(10, 9, og[1])

    # Wide Flared Brass Rain-Hood Brim & Vented Chimney Dome (x=3..12, y=1..5)
    # Wide projecting brass rain-brim (y=5, x=3..12)
    cv.hline(3, 12, 5, og[1])
    cv.hline(4, 10, 5, og[3])
    cv.hline(5, 8, 5, og[5])
    cv.p(6, 5, yl[5])
    # Cylindrical vented iron/brass chimney stack (y=3..4, x=5..10) - no symmetric eye dots!
    cv.hline(5, 10, 4, st[1])
    cv.p(6, 4, st[3])
    cv.p(7, 4, og[3])
    cv.p(8, 4, st[2])
    # Rounded brass dome cap (y=3, x=6..9)
    cv.hline(6, 9, 3, og[3])
    cv.p(6, 3, yl[4])
    cv.p(7, 3, og[4])
    cv.p(9, 3, og[1])
    # Arched iron suspension bail handle (x=6..9, y=1..2)
    cv.hline(7, 8, 1, st[4])
    cv.p(6, 2, st[3])
    cv.p(9, 2, st[2])

    return cv


# ==============================================================================
# 6. Render 4x Visual QA Preview Sheet (sheet_b3_4x.png)
# ==============================================================================
def render_preview_sheet(
    terrain_im: Image.Image,
    props: list[tuple[str, Image.Image]],
) -> None:
    """Compose a crisp 4x nearest-neighbor QA sheet showing:
    - Left: 10x7-tile (160x112 at 1x) ship-deck scene tiled seamlessly with
      `pi-ship-deck-terrain.png` and all 4 set-piece props seated on the deck!
    - Right: Individual 1x -> 4x cutout cards on neutral dark slate w/ 16px tile grid
      so silhouettes, alpha edges, and material bevels are inspectable pixel-by-pixel.
    """
    bg = R["asphalt"][0]
    card_bg = R["asphalt"][1]
    grid_c = R["asphalt"][2]
    border_c = R["steel"][3]

    # 1x master canvas: 288 x 128 -> scaled 4x to 1152 x 512
    w1, h1 = 288, 128
    sheet1 = Image.new("RGBA", (w1, h1), bg)

    # Left panel: 160x112 (10x7 tiles) at (8, 8) tiled seamlessly from 64x64 terrain
    sx0, sy0 = 8, 8
    deck_w, deck_h = 160, 112
    # Subtle frame border
    frame = Image.new("RGBA", (deck_w + 2, deck_h + 2), border_c)
    sheet1.paste(frame, (sx0 - 1, sy0 - 1))

    deck_scene = Image.new("RGBA", (deck_w, deck_h))
    for ty in range(0, deck_h, 64):
        for tx in range(0, deck_w, 64):
            deck_scene.paste(terrain_im, (tx, ty))

    # Also test row-0 individual 16x16 sub-tile tiling along bottom strip (y=96..111)
    sub00 = terrain_im.crop((0, 0, 16, 16))
    for tx in range(0, deck_w, 16):
        deck_scene.paste(sub00, (tx, 96))

    prop_map = dict(props)
    # Seat all 4 props naturally on the ship deck:
    # - North gunwale rigging shrouds (two sets along top at x=16, y=4 and x=112, y=4)
    shroud = prop_map["pi-ship-rigging-shroud.png"]
    deck_scene.alpha_composite(shroud, (12, 4))
    deck_scene.alpha_composite(shroud, (116, 4))
    # - Centerpiece anchor capstan & ship's bell belfry at (64, 44)
    deck_scene.alpha_composite(prop_map["pi-ship-capstan-bell.png"], (64, 44))
    # - Pirate Code / Sailing Articles post at (36, 52)
    deck_scene.alpha_composite(prop_map["pi-ship-rules-post.png"], (36, 52))
    # - Deck bollard & glowing storm lantern at (112, 56)
    deck_scene.alpha_composite(prop_map["pi-ship-deck-lantern.png"], (112, 56))

    sheet1.paste(deck_scene, (sx0, sy0))

    # Right panel (x=176..280): isolated cutout cards w/ 16px tile grid
    cards = [
        ("pi-ship-capstan-bell.png", 178, 8),     # 32x32
        ("pi-ship-rules-post.png", 218, 8),       # 16x32
        ("pi-ship-deck-lantern.png", 242, 8),     # 16x32
        ("pi-ship-rigging-shroud.png", 178, 52),  # 32x48
    ]
    for name, cx, cy in cards:
        im = prop_map[name]
        cw, ch = im.size
        box = Image.new("RGBA", (cw + 2, ch + 2), border_c)
        sheet1.paste(box, (cx - 1, cy - 1))
        inner = Image.new("RGBA", (cw, ch), card_bg)
        # 16px grid lines inside card
        for gx in range(0, cw, 16):
            for gy in range(ch):
                inner.putpixel((gx, gy), grid_c)
        for gy in range(0, ch, 16):
            for gx in range(cw):
                inner.putpixel((gx, gy), grid_c)
        inner.alpha_composite(im, (0, 0))
        sheet1.paste(inner, (cx, cy))

    # Also show 64x64 terrain master swatch at (218, 52)
    tx_c, ty_c = 218, 52
    tbox = Image.new("RGBA", (66, 66), border_c)
    sheet1.paste(tbox, (tx_c - 1, ty_c - 1))
    sheet1.paste(terrain_im, (tx_c, ty_c))

    sheet4x = sheet1.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet4x.save(SHEET_PATH)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    terrain_cv = build_ship_deck_terrain()
    terrain_path = OUT_DIR / "pi-ship-deck-terrain.png"
    terrain_cv.save(terrain_path)

    prop_builders = [
        ("pi-ship-capstan-bell.png", build_capstan_bell),
        ("pi-ship-rules-post.png", build_rules_post),
        ("pi-ship-rigging-shroud.png", build_rigging_shroud),
        ("pi-ship-deck-lantern.png", build_deck_lantern),
    ]
    prop_images: list[tuple[str, Image.Image]] = []
    for fname, fn in prop_builders:
        cv = fn()
        out_p = OUT_DIR / fname
        cv.save(out_p)
        prop_images.append((fname, cv.to_image()))

    render_preview_sheet(terrain_cv.to_image(), prop_images)

    # Self-verify report
    t_rep = verify_sprite(
        terrain_path,
        allowed,
        forbid_pure_black=True,
        max_oklab_dl=20.0,
        max_adj_dl=3.2,
    )
    print(
        f"[TERRAIN] {terrain_path.name}: {t_rep.width}x{t_rep.height} "
        f"opaque={t_rep.opaque_pixels} colors={t_rep.unique_colors} "
        f"pv={t_rep.palette_violations} av={t_rep.alpha_violations} "
        f"black={t_rep.pure_black_pixels} dL={t_rep.oklab_dl_span:.2f} "
        f"adj={t_rep.adj_oklab_dl:.2f} ok={t_rep.ok}"
    )
    if not t_rep.ok:
        raise SystemExit(f"Terrain verification failed: {t_rep.errors}")

    for fname, _ in prop_builders:
        rep = verify_sprite(OUT_DIR / fname, allowed, forbid_pure_black=True)
        print(
            f"[PROP]    {fname}: {rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} dL={rep.oklab_dl_span:.2f} "
            f"adj={rep.adj_oklab_dl:.2f} ok={rep.ok}"
        )
        if not rep.ok:
            raise SystemExit(f"Prop verification failed for {fname}: {rep.errors}")

    print(f"[SHEET]   {SHEET_PATH}")


if __name__ == "__main__":
    main()
