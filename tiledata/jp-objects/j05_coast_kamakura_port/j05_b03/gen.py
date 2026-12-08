#!/usr/bin/env python3
"""
J05_B03 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Batch j05_b03: 어항(漁港)·어선·목조 배·부두·계선주 10종

1-Pass Carbon Medium pixel-art generator locked 100% to `fable-city.json`.
- Zero palette violations (pv = 0)
- Binary alpha only (av = 0, alpha in {0, 255})
- Zero pure black (#000000 = 0px)
- Zero baked-in people
- Strict 3/4 top-down RPG perspective (Class A & Class C physical-depth rules)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict pixel-exact RGBA canvas with zero anti-aliasing and binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, min(x0, x1)), min(self.w - 1, max(x0, x1)) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, min(y0, y1)), min(self.h - 1, max(y0, y1)) + 1):
                self.px[x, y] = c

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                if self.px[x, y][3] == 0:
                    self.px[x, y] = c

    def save(self, stem: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{stem}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j05-fishing-boat-wh-s (80x32, 5x2, C)
#    Authentic Japanese countryside white fiberglass coastal fishing boat
#    with teal stripe, compact wheelhouse cabin, orange buoys, and blue fish boxes
# ---------------------------------------------------------------------------
def gen_fishing_boat_wh_s() -> Path:
    cv = Canvas(80, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    orng = R["orange"]
    br = R["brick"]
    st = R["steel"]
    cr = R["cream"]
    asp = R["asphalt"]

    # Hull sheer & bottom profile facing RIGHT (bow at x=77, stern at x=3)
    # In 3/4 view we see:
    #   far_y(x)  = far gunwale (back edge of hull opening)
    #   near_y(x) = near gunwale (front edge of hull opening, lower on screen)
    #   bot_y(x)  = waterline / lower hull chine
    def hull_profile(x: int) -> tuple[int, int, int]:
        if x < 54:
            # Stern to midships gentle sheer
            rise = 1 if x < 10 else 0
            far_y = 12 - rise
            near_y = 19 - rise
            bot_y = 27
        else:
            # Flared Japanese gyosen bow sweeping proudly upward (x=54..77)
            t = x - 54  # 0..23
            far_up = (t * 6) // 23
            near_up = (t * 8) // 23
            far_y = 12 - far_up       # 12 -> 6
            near_y = 19 - near_up     # 19 -> 11
            if t < 12:
                bot_y = 27 - (t // 6)
            else:
                # Raked stem cutting down to waterline
                bot_y = 25 - ((t - 12) * 11) // 11  # 25 -> 14
            if near_y < far_y + 1:
                near_y = far_y + 1
            if bot_y < near_y + 2:
                bot_y = near_y + 2
        return far_y, near_y, bot_y

    # Dark waterline contact shadow beneath hull
    for x in range(3, 75):
        _, _, by = hull_profile(x)
        sy = min(30, by + 1)
        cv.hline(x, min(77, x + 2), sy, nv[0])
        if sy + 1 <= 30 and 6 <= x <= 68:
            cv.set(x + 1, sy + 1, asp[0])

    # 1) Far gunwale, recessed 3/4 deck interior & foredeck
    for x in range(4, 77):
        fy, ny, by = hull_profile(x)
        # Far gunwale rim (dark outline + white cap)
        cv.set(x, fy, cw[0])
        if fy + 1 < ny:
            cv.set(x, fy + 1, wh[5] if x < 62 else wh[6])
        # Interior cockpit floor / raised bow foredeck
        for y in range(fy + 2, ny):
            if x >= 59:
                # Smooth sunlit 3/4 FRP bow foredeck with subtle center plank line
                cv.set(x, y, wh[5] if y < (fy + ny) // 2 else cw[4])
            else:
                # Recessed deck floor with subtle deck ribbing
                cv.set(x, y, cw[1] if y == fy + 2 else (cw[2] if x % 4 != 0 else st[3]))

    # Small recessed foredeck storage hatch on bow (x=64..69, y=10..12)
    cv.box(64, 10, 68, 12, cw[2], cw[3])
    cv.hline(65, 67, 10, wh[6])
    # Bow foredeck details (anchor roller, stainless cleat, coiled cream rope)
    cv.hline(74, 78, 7, st[4])
    cv.set(78, 8, st[2])
    cv.rect(69, 8, 71, 9, st[2])
    cv.set(70, 8, st[5])
    # Coiled rope on foredeck
    for rx, ry, rc in [
        (61, 11, cr[4]), (62, 11, cr[5]), (63, 11, cr[3]),
        (61, 12, cr[2]), (62, 12, cr[4]), (63, 12, cr[2]),
    ]:
        cv.set(rx, ry, rc)

    # 2) Stacked blue fish boxes (torobako) on aft working deck (x=7..30)
    # Stack A (x=8..16, 2 boxes high in 3/4 view)
    cv.box(8, 10, 16, 17, bl[0], bl[2])
    cv.rect(9, 11, 15, 13, bl[4])      # 3/4 top lid / open ice tray
    cv.hline(10, 14, 12, wh[6])        # crushed ice gleam inside top crate!
    cv.hline(9, 15, 14, bl[5])         # crate front lip
    cv.hline(9, 15, 16, bl[3])         # lower stacked crate seam
    # Stack B (x=18..25, slightly lower single crate + dark tarpaulin/net)
    cv.box(18, 12, 25, 18, bl[0], bl[3])
    cv.rect(19, 13, 24, 14, bl[5])
    cv.hline(19, 24, 15, bl[1])
    # Coiled teal fishing net bundle near stern (x=26..31)
    cv.rect(26, 14, 31, 18, tl[2])
    cv.hline(27, 30, 14, tl[4])
    cv.set(28, 15, orng[4])
    cv.set(30, 16, orng[3])

    # 3) Compact 3/4 FRP Wheelhouse Cabin (x=33..51) sitting inside deck before near gunwale
    # Navigation mast & radar dome on cabin roof
    cv.vline(42, 1, 3, st[2])
    cv.set(42, 0, orng[4])             # masthead beacon
    cv.hline(40, 44, 2, st[4])         # radar crossbar
    cv.rect(45, 2, 48, 3, wh[6])       # small white GPS/radar radome
    cv.hline(45, 48, 3, cw[2])

    # Cabin 3/4 roof slab (y=4..7: 4px top surface + 1px crisp front brow at y=7)
    cv.box(33, 4, 50, 7, cw[0], wh[5])
    cv.rect(34, 5, 49, 6, wh[6])
    cv.hline(34, 49, 7, cw[4])         # front roof edge
    # Handrail along cabin roof
    cv.hline(35, 47, 4, st[4])

    # Cabin walls & angled marine windshields (y=8..17)
    # Front-right raked windshield face (x=47..52) + side cabin face (x=34..46)
    for y in range(8, 18):
        lean = (y - 8) // 3  # slight forward rake on front windshield pillar
        x_front = 50 + lean
        cv.vline(34, y, y, cw[0])
        cv.hline(35, x_front - 1, y, wh[5] if y > 13 else cw[4])
        cv.set(x_front, y, cw[0])
    # Under-eave shadow row
    cv.hline(35, 49, 8, cw[2])

    # Cabin side windows (2 panes + sliding cabin door on left)
    # Sliding door (x=35..38, y=9..17)
    cv.box(35, 9, 38, 17, cw[1], cw[3])
    cv.rect(36, 10, 37, 12, gl[2])
    cv.set(36, 10, gl[5])
    # Side window (x=40..45, y=9..13)
    cv.box(40, 9, 45, 13, nv[0], gl[2])
    cv.line(41, 12, 43, 10, gl[5])
    cv.set(44, 10, gl[4])
    # Front-facing 3/4 wraparound windshield (x=47..50, y=9..13)
    cv.rect(47, 9, 50, 13, gl[3])
    cv.vline(46, 9, 13, nv[0])
    cv.line(48, 12, 50, 10, gl[6])
    cv.hline(47, 50, 13, nv[1])

    # 4) Near gunwale & curved outer white FRP hull with Teal stripe!
    for x in range(3, 78):
        fy, ny, by = hull_profile(x)
        # Stern transom vertical edge at x=3..4
        if x == 3:
            cv.vline(3, fy + 1, by, cw[0])
            continue
        # Crisp bright near gunwale rub-rail
        cv.set(x, ny, wh[6])
        if ny + 1 <= by:
            cv.set(x, ny + 1, cw[1] if x < 74 else cw[0])

        # Outer hull plating from ny+2 down to by
        for y in range(ny + 2, by + 1):
            rel = y - (ny + 2)
            span = max(1, by - (ny + 2))
            if y == by:
                # Bottom outline
                cv.set(x, y, nv[0])
            elif y == by - 1 and x < 70:
                # Red-brown anti-fouling bottom paint line
                cv.set(x, y, br[3] if x < 56 else br[4])
            elif rel in (1, 2):
                # Signature Japanese coastal gyosen TEAL hull stripe!
                cv.set(x, y, tl[3] if rel == 1 else tl[2])
                if x > 58 and rel == 1:
                    cv.set(x, y, tl[4])
            else:
                # Crisp white fiberglass hull shaded top-to-bottom + bow flare highlight
                if rel == 0:
                    c = wh[6] if x >= 50 else wh[5]
                elif rel < span - 2:
                    c = wh[5] if x >= 55 else cw[4]
                else:
                    c = cw[3] if x >= 55 else cw[2]
                cv.set(x, y, c)

    # Registration / decorative teal-gold bow flash mark near bow (x=62..67)
    cv.hline(63, 67, 15, tl[4])
    cv.set(68, 14, orng[4])

    # Stern outboard exhaust / rubber bumper fender (x=2..5)
    cv.rect(2, 14, 3, 21, asp[1])
    cv.set(2, 15, asp[3])
    cv.set(5, 24, asp[1])  # dark exhaust port with tiny rust streak
    cv.set(5, 25, br[2])

    # 5) Three bright orange vinyl mooring buoys (uki) hanging over near gunwale!
    for bx, by_top in [(14, 19), (28, 19), (53, 17)]:
        # Tie cord from gunwale
        cv.set(bx + 1, by_top, cr[3])
        # Shadow cast on white hull
        cv.rect(bx + 1, by_top + 2, bx + 4, by_top + 5, cw[1])
        # Plump 4x4 orange buoy with dark blue top eye & bright specular dot
        cv.rect(bx, by_top + 1, bx + 3, by_top + 4, orng[3])
        cv.hline(bx + 1, bx + 2, by_top + 1, bl[2])  # blue rope eye cap
        cv.set(bx + 1, by_top + 2, orng[5])          # bright sun highlight
        cv.set(bx, by_top + 2, orng[4])
        cv.hline(bx + 1, bx + 3, by_top + 4, orng[1])

    return cv.save("jp-j05-fishing-boat-wh-s")


# ---------------------------------------------------------------------------
# 2. jp-j05-fishing-boat-bl-s (80x32, 5x2, C)
#    Vibrant Japanese local fishing vessel flying a colorful lucky
#    'tairyobata' catch flag from its mast with stacked blue nets on deck
# ---------------------------------------------------------------------------
def gen_fishing_boat_bl_s() -> Path:
    cv = Canvas(80, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    orng = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    cr = R["cream"]
    st = R["steel"]
    br = R["brick"]
    asp = R["asphalt"]

    # Facing LEFT (bow at x=2, stern at x=77) for lively harbor composition!
    # Lower sheer sits at y=15..29 so tall mast + grand Tairyobata banner (y=1..14) commands the sky!
    def hull_profile(x: int) -> tuple[int, int, int]:
        if x > 24:
            rise = 1 if x > 70 else 0
            far_y = 15 - rise
            near_y = 22 - rise
            bot_y = 29
        else:
            # Bow sweeping up toward left (x=24 down to 2)
            t = 24 - x  # 0..22
            far_up = (t * 6) // 22
            near_up = (t * 8) // 22
            far_y = 15 - far_up       # 15 -> 9
            near_y = 22 - near_up     # 22 -> 14
            if t < 11:
                bot_y = 29 - (t // 6)
            else:
                bot_y = 27 - ((t - 11) * 11) // 11  # 27 -> 16
            if near_y < far_y + 1:
                near_y = far_y + 1
            if bot_y < near_y + 2:
                bot_y = near_y + 2
        return far_y, near_y, bot_y

    # Waterline dark contact shadow
    for x in range(5, 78):
        _, _, by = hull_profile(x)
        sy = min(31, by + 1)
        cv.hline(x, min(78, x + 2), sy, nv[0])

    # 1) Far gunwale & 3/4 recessed deck
    for x in range(3, 77):
        fy, ny, _ = hull_profile(x)
        cv.set(x, fy, nv[0])
        if fy + 1 < ny:
            cv.set(x, fy + 1, wh[5] if x > 18 else wh[6])
        for y in range(fy + 2, ny):
            if x <= 19:
                # Crisp 3/4 marine-blue & white foredeck plane (zero diagonal moire)
                cv.set(x, y, wh[5] if y == fy + 2 else (bl[4] if y < ny - 1 else bl[3]))
            else:
                cv.set(x, y, cw[2] if y > fy + 2 else cw[1])

    # Small white foredeck hatch lid on bow (x=11..16, y=14..16)
    cv.box(11, 14, 16, 16, bl[2], wh[5])
    # Foredeck anchor roller & bollard on left bow
    cv.hline(1, 5, 10, st[4])
    cv.set(1, 11, st[2])
    cv.rect(8, 12, 10, 13, st[2])
    cv.set(8, 12, st[5])

    # 2) Stacked blue & turquoise fishing nets + cork floats on aft deck (x=44..74)
    # Mound 1: deep ocean blue gillnet stack (x=45..58, y=14..21)
    for y in range(14, 22):
        x0 = 45 + (1 if y == 14 else 0)
        x1 = 58 - (1 if y == 14 else 0)
        for x in range(x0, x1 + 1):
            # Woven mesh dither texture
            if y == 14:
                c = bl[0]
            elif y <= 16:
                c = bl[4] if (x + y) % 2 == 0 else bl[3]
            else:
                c = bl[2] if (x + y) % 2 == 0 else bl[1]
            cv.set(x, y, c)
    # Cork yellow/orange net floats laced along the net mound
    for fx, fy, fc in [(47, 16, yl[4]), (50, 15, orng[4]), (53, 16, yl[5]), (56, 17, orng[4]), (49, 19, yl[4])]:
        cv.set(fx, fy, fc)

    # Mound 2: teal net & yellow basket/crate near stern (x=59..73)
    for y in range(15, 22):
        for x in range(59, 68):
            c = tl[4] if y <= 16 else (tl[3] if (x + y) % 2 == 0 else tl[2])
            cv.set(x, y, c)
    cv.set(61, 16, orng[4])
    cv.set(65, 17, orng[5])
    # Yellow fish crate at stern (x=68..74, y=14..20)
    cv.box(68, 14, 74, 20, yl[0], yl[3])
    cv.rect(69, 15, 73, 16, yl[5])
    cv.hline(69, 73, 17, yl[2])

    # 3) Compact Wheelhouse Cabin facing left (x=24..39, y=8..20)
    cv.box(25, 8, 39, 11, nv[0], wh[5])
    cv.rect(26, 9, 38, 10, wh[6])
    cv.hline(26, 38, 8, bl[4])          # blue roof trim accent
    # Cabin body & left-raked front windshield
    for y in range(12, 21):
        lean = (y - 12) // 3
        x_front = 25 - lean
        cv.set(x_front, y, nv[0])
        cv.hline(x_front + 1, 38, y, wh[5] if y > 16 else cw[4])
        cv.set(39, y, nv[0])
    # Front-left wraparound windshield
    cv.rect(24, 13, 27, 16, gl[3])
    cv.line(25, 16, 27, 13, gl[6])
    cv.vline(28, 13, 16, nv[0])
    # Side cabin window & sliding door
    cv.box(29, 13, 33, 16, nv[0], gl[2])
    cv.line(30, 15, 32, 13, gl[5])
    cv.box(35, 13, 38, 20, cw[1], cw[3])
    cv.rect(36, 14, 37, 16, gl[2])

    # 4) Tall Mast, Forestay & Festive Colorful TAIRYOBATA (大漁旗) Catch Flag!
    # Main mast rising behind wheelhouse at x=41..42, y=1..20
    cv.vline(41, 1, 20, wh[6])
    cv.vline(42, 1, 20, cw[1])
    cv.set(41, 0, yl[4])                # golden mast finial
    # Forestay rigging line down to bow
    cv.line(40, 2, 16, 11, st[3])
    # Stern bamboo spanker pole holding aft flag guy-line
    cv.vline(74, 6, 19, R["cedar"][4])
    cv.set(74, 5, rd[4])

    # Grand fluttering Tairyobata banner (x=43..71, width 29px, height 12px at y=1..13)
    for dx in range(29):
        x = 43 + dx
        # Gentle sinusoidal wind wave ripple: 0, 0, 1, 1, 1, 0, 0...
        wave = 1 if (dx // 5) % 2 == 1 else 0
        y_top = 1 + wave
        y_bot = 12 + wave

        # Top & bottom dark festive outline
        cv.set(x, y_top, rd[0] if dx < 18 else nv[0])
        cv.set(x, y_bot, nv[0])

        for ry in range(1, 11):
            y = y_top + ry
            # Bottom 3 rows: turbulent blue/white Hokusai lucky ocean waves!
            if ry >= 8:
                if ry == 8:
                    # White seafoam crests
                    c = wh[6] if (dx + ry) % 3 != 0 else bl[4]
                elif ry == 9:
                    c = bl[3] if (dx // 2) % 2 == 0 else bl[4]
                else:
                    c = nv[2] if (dx // 3) % 2 == 0 else bl[2]
            else:
                # Upper sky: radiant rising crimson/vermilion sun on left-center (cx=10, cy=5)
                ddx = dx - 9
                ddy = (ry - 5) * 2
                dist2 = ddx * ddx + ddy * ddy
                if dist2 <= 18:
                    # Crimson rising sun disc
                    c = rd[3] if dist2 < 10 else rd[4]
                else:
                    # Alternating warm cream/gold & vermilion-orange sunbeams!
                    angle_band = (ddx + ry * 2) // 3
                    if angle_band % 3 == 0:
                        c = orng[4] if ry < 4 else rd[4]
                    elif angle_band % 3 == 1:
                        c = yl[5] if ry < 5 else cr[6]
                    else:
                        c = pk[4] if dx > 20 and ry < 4 else cr[5]
            cv.set(x, y, c)

    # Bold pixel "大漁" (Big Catch!) auspicious black/navy & gold emblem strokes on right half of flag
    # Stylized bold character '大' at x=57..61 and '漁' at x=63..68 (accounting for wave offset)
    for px_x, px_y, col in [
        # White halo backing for crisp 1x readability
        (58, 3, wh[6]), (60, 3, wh[6]), (59, 6, wh[6]),
        # '大' strokes (x=57..61, wave=1)
        (57, 5, nv[0]), (58, 5, nv[0]), (59, 5, nv[0]), (60, 5, nv[0]), (61, 5, nv[0]),
        (59, 3, nv[0]), (59, 4, nv[0]), (59, 6, nv[0]),
        (58, 7, nv[0]), (57, 8, nv[0]), (60, 7, nv[0]), (61, 8, nv[0]),
        # '漁' / lucky sea-bream red-gold seal block (x=64..68, wave=0)
        (64, 3, nv[0]), (66, 3, nv[0]), (67, 3, nv[0]), (68, 3, nv[0]),
        (64, 5, nv[0]), (66, 4, nv[0]), (68, 4, nv[0]),
        (66, 5, nv[0]), (67, 5, nv[0]), (68, 5, nv[0]),
        (64, 7, nv[0]), (66, 7, nv[0]), (67, 7, nv[0]), (68, 7, nv[0]),
    ]:
        cv.set(px_x, px_y, col)
    # Trailing fringe tassels on fly edge of flag (x=72)
    cv.set(72, 3, rd[4])
    cv.set(72, 6, yl[4])
    cv.set(72, 9, bl[4])
    cv.set(72, 12, wh[6])

    # 5) Near gunwale & vibrant BLUE-and-WHITE outer hull
    for x in range(2, 78):
        fy, ny, by = hull_profile(x)
        if x == 77:
            cv.vline(77, fy + 1, by, nv[0])
            continue
        # Crisp white rub-rail at near gunwale
        cv.set(x, ny, wh[6])
        for y in range(ny + 1, by + 1):
            rel = y - (ny + 1)
            if y == by:
                cv.set(x, y, nv[0])
            elif y == by - 1 and x > 10:
                # Crimson anti-fouling lower line
                cv.set(x, y, rd[2] if x > 24 else rd[3])
            elif rel == 0:
                cv.set(x, y, bl[5] if x < 24 else bl[4])
            elif rel <= 2:
                # Rich vivid marine blue broad hull band
                cv.set(x, y, bl[3] if rel == 1 else bl[2])
            elif rel == 3:
                # Crisp white lower accent pinstripe
                cv.set(x, y, wh[5] if x > 20 else wh[6])
            else:
                cv.set(x, y, bl[1])

    # Bright yellow/orange fender floats along hull
    for bx, by_top in [(32, 22), (52, 22), (66, 22)]:
        cv.rect(bx, by_top + 1, bx + 2, by_top + 3, orng[4])
        cv.set(bx, by_top + 1, yl[5])
        cv.set(bx + 2, by_top + 3, orng[1])

    return cv.save("jp-j05-fishing-boat-bl-s")


# ---------------------------------------------------------------------------
# 3. jp-j05-wood-rowboat-old (48x32, 3x2, C)
#    Nostalgic weathered cedar traditional Japanese wooden rowboat (tenmasen)
#    resting tilted on shore with wooden oars inside
# ---------------------------------------------------------------------------
def gen_wood_rowboat_old() -> Path:
    cv = Canvas(48, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    stn = R["stone"]
    cr = R["cream"]
    st = R["steel"]
    asp = R["asphalt"]
    ms = R["moss"]

    # Two weathered round wooden beaching skid logs resting on shore underneath the hull
    for sx in (15, 34):
        cv.rect(sx - 2, 26, sx + 3, 29, dw[2])
        cv.hline(sx - 2, sx + 2, 26, wd[4])
        cv.hline(sx - 2, sx + 3, 29, dw[0])
        cv.shadow_under(sx - 1, 30, sx + 5, 30, asp[0])

    # Tenmasen (伝馬船) traditional flat-bottomed chine profile, slightly tilted toward viewer
    # Blunt raked Japanese stempost (miyoshi) on left (x=3..11), square transom stern on right (x=44)
    def boat_y(x: int) -> tuple[int, int, int]:
        if x < 12:
            t = 12 - x  # 1..9
            fy = 8 - (t * 3) // 9      # 8 -> 5
            ny = 20 - (t * 7) // 9     # 20 -> 13
            by = 26 - (t * 9) // 9     # 26 -> 17
        elif x > 39:
            t = x - 39  # 1..5
            fy = 8 - (t // 3)
            ny = 20 - (t // 2)
            by = 26 - (t // 2)
        else:
            # Gentle belly curve at midships
            dip = 1 if 18 <= x <= 32 else 0
            fy = 8
            ny = 20 + dip
            by = 26 + dip
        return fy, ny, by

    # Ground contact shadow cast onto shore pebbles
    for x in range(8, 45):
        _, _, by = boat_y(x)
        cv.shadow_under(x + 1, min(30, by + 1), min(46, x + 2), min(30, by + 2), asp[0])

    # 1) Far gunwale & wide-open tilted 3/4 cedar interior (showing ribs, duckboards, thwarts!)
    for x in range(4, 44):
        fy, ny, _ = boat_y(x)
        # Far gunwale dark rim + weathered cedar top rail
        cv.set(x, fy, dw[1])
        cv.set(x, fy + 1, cd[4] if x % 5 != 0 else stn[4])  # salt-bleached cedar spots
        # Inner far hull wall visible above bottom duckboards (fy+2..fy+4)
        for y in range(fy + 2, min(ny, fy + 5)):
            cv.set(x, y, wd[2] if y == fy + 2 else wd[3])
        # Slatted wooden floorboards (shikii) inside bottom of boat
        for y in range(fy + 5, ny):
            if y % 2 == 0:
                c = cd[2] if (x // 6) % 2 == 0 else wd[3]
            else:
                c = dw[2]  # narrow dark bilge slat gap
            cv.set(x, y, c)

    # Interior vertical hull framing ribs (funabari ribs along far wall)
    for rx in (12, 18, 24, 30, 36, 41):
        fy, ny, _ = boat_y(rx)
        cv.vline(rx, fy + 2, min(ny - 1, fy + 5), dw[3])

    # Bow triangular foredeck breasthook plank (x=4..11)
    for x in range(4, 12):
        fy, ny, _ = boat_y(x)
        for y in range(fy + 1, ny):
            cv.set(x, y, cd[4] if y < (fy + ny) // 2 else cd[3])
    # Iron mooring ring & trailing hemp painter rope draped over bow onto shore!
    cv.set(5, 8, st[3])
    for rx, ry, rc in [(4, 9, cr[5]), (3, 10, cr[4]), (3, 11, cr[3]), (2, 12, cr[4]), (2, 13, cr[2]), (3, 14, cr[3])]:
        cv.set(rx, ry, rc)

    # 2) Three crosswise wooden thwarts (seats) with 3px 3/4 top plank + 1px front edge + shadow!
    for tx in (15, 26, 37):
        fy, ny, _ = boat_y(tx)
        y0 = fy + 2
        y1 = ny - 1
        # Cast shadow to right of bench onto floorboards
        cv.vline(tx + 3, y0 + 2, y1, dw[1])
        # 3px wide 3/4 top plank surface
        cv.rect(tx, y0, tx + 2, y1, cd[4])
        cv.vline(tx, y0, y1, cd[5])       # left/upper sunlit edge
        cv.vline(tx + 2, y0, y1, wd[2])   # right thickness shadow
        # Rusty nail heads on bench ends
        cv.set(tx + 1, y0 + 1, st[2])
        cv.set(tx + 1, y1 - 1, st[2])

    # 3) Two long traditional Japanese wooden oars (ro / kai) resting diagonally inside!
    # Back oar (tucked deeper at y=10..12, blade on left x=12..19, shaft x=20..39)
    cv.line(20, 11, 39, 12, cd[6])
    cv.line(20, 12, 39, 13, dw[1])
    cv.rect(12, 10, 19, 12, cd[5])
    cv.hline(12, 19, 10, cr[5])
    cv.hline(12, 19, 12, dw[1])

    # Front main sculling oar (ro) resting clearly across thwarts with crisp dark drop-shadow
    # Handle x=11..28, broad pale-cedar blade x=29..41 with classic white-and-red harbor tip mark!
    cv.line(11, 16, 28, 18, dw[0])      # crisp shadow separating oar from thwarts
    cv.line(11, 14, 28, 16, cr[5])      # sunlit upper shaft edge
    cv.line(11, 15, 28, 17, fw[4])
    # Broad tapered oar blade (x=29..41, y=15..18)
    cv.rect(29, 15, 41, 17, cd[6])
    cv.hline(29, 41, 15, cr[6])
    cv.hline(29, 41, 17, fw[4])
    cv.hline(29, 41, 18, dw[0])         # crisp under-blade shadow
    cv.vline(39, 15, 17, R["red"][3])   # traditional red painted harbor blade-tip stripe!
    cv.vline(38, 15, 17, R["white"][5])
    cv.vline(29, 15, 17, wd[3])         # blade neck collar

    # 4) Near gunwale & weathered lapstrake cedar outer hull planks (tilted forward)
    for x in range(3, 45):
        fy, ny, by = boat_y(x)
        if x == 3:
            # Projecting Japanese miyoshi stempost cap!
            cv.vline(3, fy, by, dw[1])
            cv.set(3, fy, cd[5])
            continue
        if x == 44:
            # Square wooden stern transom
            cv.vline(44, fy + 1, by, dw[1])
            cv.vline(43, fy + 2, by - 1, wd[2])
            continue

        # Near gunwale top rail (bright weathered cedar + silvered driftwood patches)
        cv.set(x, ny, cd[5] if (x // 4) % 3 != 0 else stn[5])
        cv.set(x, ny + 1, dw[2])  # crisp under-gunwale shadow seam

        # Lapstrake cedar side planks (2 horizontal strakes + damp mossy lower chine)
        for y in range(ny + 2, by + 1):
            rel = y - (ny + 2)
            if y == by:
                cv.set(x, y, dw[0])
            elif y == by - 1 and 14 <= x <= 38:
                # Damp tidal algae / weathered bottom edge
                cv.set(x, y, ms[1] if x % 3 == 0 else dw[2])
            elif rel <= 1:
                cv.set(x, y, cd[3] if (x + y) % 7 != 0 else stn[3])
            elif rel == 2:
                # Lapstrake plank seam + iron rivet dots
                cv.set(x, y, dw[2] if x % 5 != 0 else dw[1])
            else:
                cv.set(x, y, wd[3] if x < 24 else wd[2])

    return cv.save("jp-j05-wood-rowboat-old")


# ---------------------------------------------------------------------------
# 4. jp-j05-boat-wreck-rust (64x32, 4x2, C)
#    Melancholic abandoned derelict rusty wooden-and-fiberglass fishing boat
#    half-buried in coastal grass and tidal driftwood
# ---------------------------------------------------------------------------
def gen_boat_wreck_rust() -> Path:
    cv = Canvas(64, 32)
    cw = R["coolwhite"]
    tl = R["teal"]
    br = R["brick"]
    rt = R["rooftile"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    stn = R["stone"]
    cr = R["cream"]
    ms = R["moss"]
    fl = R["foliage"]
    sw = R["straw"]
    gl = R["glass"]
    asp = R["asphalt"]

    # Back layer of tall coastal dune grass & dry salt-reeds behind the sunken wreck (y=6..16)
    for gx, gh, col_top, col_mid in [
        (7, 11, ms[4], ms[2]), (9, 9, sw[4], sw[2]), (12, 12, fl[4], ms[2]),
        (21, 10, ms[3], ms[1]), (44, 10, sw[3], sw[1]), (47, 9, ms[4], fl[2]),
        (54, 11, ms[3], ms[1]), (57, 13, sw[4], sw[2]),
    ]:
        cv.vline(gx, gh, gh + 5, col_mid)
        cv.set(gx, gh - 1, col_top)

    # Derelict listing boat hull (x=5..58): bow on right (x=58) tilted down-right into sand,
    # broken stern on left (x=5..18) with exposed timber ribs!
    def wreck_profile(x: int) -> tuple[int, int, int]:
        if x < 42:
            # Tilted listing midships & breached stern
            sag = (42 - x) // 14
            fy = 12 + sag
            ny = 20 + sag
            by = 27
        else:
            # Sunken listing bow on right (x=42..58)
            t = x - 42  # 0..16
            fy = 12 - (t * 4) // 16   # 12 -> 8
            ny = 20 - (t * 6) // 16   # 20 -> 14
            by = 27 - (t * 7) // 16   # 27 -> 20
        return fy, ny, by

    # Damp soil / sand depression shadow around buried hull bottom
    cv.shadow_under(3, 25, 60, 29, R["soil"][0])
    cv.shadow_under(5, 28, 58, 30, asp[0])

    # 1) Far gunwale (broken/jagged in stern x=6..20) & waterlogged weedy interior
    for x in range(6, 58):
        fy, ny, _ = wreck_profile(x)
        # Breached gap at x=13..17 where far gunwale rotted away
        if not (13 <= x <= 16):
            cv.set(x, fy, dw[1] if x < 24 else cw[0])
            if fy + 1 < ny:
                cv.set(x, fy + 1, wd[3] if x < 22 else cw[3])
        for y in range(fy + 2, ny):
            if x >= 46:
                # Cracked rusty foredeck
                c = cw[2] if (x + y) % 4 != 0 else ch[3]
            else:
                # Dark waterlogged bilge & rotted planks inside hull
                c = dw[1] if y > fy + 3 else dw[2]
                if (x * 3 + y) % 11 == 0:
                    c = ms[2]  # moss/weeds growing inside derelict hull!
            cv.set(x, y, c)

    # Exposed skeletal wooden hull ribs (abarabone) sticking up along broken stern (x=8..23)
    for rx in (8, 11, 14, 17, 20, 23):
        fy, ny, _ = wreck_profile(rx)
        cv.vline(rx, fy - 1, ny - 1, wd[3])
        cv.set(rx, fy - 1, cd_tip := R["cedar"][4])
        cv.set(rx + 1, fy + 1, dw[1])

    # Rusted exposed engine block lump inside open mid-deck (x=19..24, y=14..19)
    cv.rect(19, 14, 24, 19, br[2])
    cv.hline(20, 23, 14, rt[4])
    cv.set(21, 15, ch[5])
    cv.vline(22, 11, 14, br[1])  # bent rusty exhaust stack!
    cv.set(23, 11, br[2])

    # 2) Caved-in, salt-corroded Wheelhouse Cab (x=26..40, y=5..18)
    # Slanted sagging roof (left side collapsed 2px lower than right!)
    for x in range(26, 41):
        ry = 6 if x >= 32 else 7
        cv.set(x, ry - 1, dw[1])
        # Peeling white FRP & heavy orange-brown rust patches on roof
        for dy in range(3):
            c = rt[3] if (x + dy) % 4 == 0 else (cw[3] if x > 30 else ch[3])
            cv.set(x, ry + dy, c)
    # Jagged hole in cabin roof
    cv.rect(29, 7, 31, 8, dw[0])

    # Corroded cabin walls & broken dark hollow windows
    for y in range(9, 19):
        for x in range(27, 41):
            c = cw[2] if (x + y) % 5 != 0 else ch[3]
            cv.set(x, y, c)
    cv.vline(27, 8, 18, dw[1])
    cv.vline(40, 7, 18, dw[1])
    # Broken hollow cabin windows (dark interior + single jagged glass shard)
    cv.rect(29, 10, 33, 14, gl[0])
    cv.set(29, 10, gl[4])  # surviving shard of glass
    cv.set(33, 14, gl[3])
    cv.rect(35, 9, 39, 13, gl[0])
    cv.set(38, 9, gl[5])
    # Rust streaks dripping below cabin windows
    cv.vline(30, 15, 18, br[3])
    cv.vline(37, 14, 17, rt[3])

    # 3) Cracked, rust-streaked fiberglass & timber outer hull (breached in middle!)
    for x in range(6, 59):
        fy, ny, by = wreck_profile(x)
        # Broken jagged hull breach around x=15..19
        if 15 <= x <= 18:
            cv.set(x, ny + 1, dw[1])
            for y in range(ny + 2, by):
                cv.set(x, y, dw[2] if (x + y) % 2 == 0 else wd[2])
            continue

        # Peeling gunwale
        cv.set(x, ny, cw[4] if x > 25 else wd[4])
        for y in range(ny + 1, by + 1):
            rel = y - (ny + 1)
            if y == by:
                cv.set(x, y, dw[0])
            elif rel == 1 and x > 22:
                # Faded peeling teal stripe interrupted by rust!
                cv.set(x, y, br[3] if x % 6 in (0, 1) else tl[2])
            elif (x in (25, 31, 32, 43, 49, 50)) and rel >= 1:
                # Vertical rust streak bleeding down from corroded bolts
                cv.set(x, y, br[3] if rel < 3 else rt[2])
            else:
                # Weathered dirty fiberglass & exposed lower wood
                if x < 23:
                    c = wd[3] if rel < 3 else dw[3]
                else:
                    c = cw[3] if rel < 2 else (stn[3] if rel < 4 else br[2])
                cv.set(x, y, c)

    # 4) Foreground bleached tidal driftwood logs & coastal grass tufts burying lower hull!
    # Bleached driftwood branch wedged across lower-left stern (x=2..17, y=24..29)
    cv.line(2, 28, 15, 25, stn[5])
    cv.line(2, 29, 16, 26, cr[2])
    cv.line(11, 26, 15, 23, stn[4])  # forked driftwood snag
    # Driftwood timber & washed-up broken plank on right bow (x=46..61, y=22..29)
    cv.line(47, 27, 60, 23, cr[4])
    cv.line(47, 28, 61, 24, stn[3])
    cv.line(53, 25, 58, 28, cr[3])

    # Lush coastal grass & dry reed clumps overlapping the buried hull chine!
    grass_clusters = [
        (5, 28), (10, 29), (18, 29), (23, 29), (28, 29),
        (35, 29), (41, 28), (46, 28), (52, 26), (57, 25),
    ]
    for gx, gy in grass_clusters:
        # 3-blade organic pixel tuft (left blade, tall center blade, right dry reed)
        cv.line(gx - 1, gy, gx - 2, gy - 3, ms[2])
        cv.set(gx - 2, gy - 4, ms[4])
        cv.vline(gx, gy - 5, gy, fl[2])
        cv.set(gx, gy - 5, ms[4])
        cv.line(gx + 1, gy, gx + 2, gy - 3, sw[2])
        cv.set(gx + 2, gy - 4, sw[4])

    return cv.save("jp-j05-boat-wreck-rust")


# ---------------------------------------------------------------------------
# 5. jp-j05-pier-bollard-rope (32x16, 2x1, C)
#    Salt-rusted dark cast-iron Japanese harbor mooring bollard
#    coiled neatly with thick weathered cream hemp mooring rope
# ---------------------------------------------------------------------------
def gen_pier_bollard_rope() -> Path:
    cv = Canvas(32, 16)
    kr = R["kuro"]
    st = R["steel"]
    cn = R["concrete"]
    cr = R["cream"]
    sw = R["straw"]
    br = R["brick"]
    ch = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow on harbor quay
    cv.rect(4, 13, 29, 14, asp[0])
    cv.hline(6, 28, 15, asp[0])

    # 1) Bolted weathered cast-iron/concrete base plate under bollard (x=3..18, y=10..14)
    cv.rect(3, 10, 18, 12, cn[3])       # 3/4 base plate top plane
    cv.hline(3, 18, 10, cn[4])
    cv.hline(3, 18, 13, cn[1])          # base plate front thickness
    cv.vline(3, 10, 13, kr[1])
    cv.vline(18, 10, 13, kr[1])
    # Corner anchor bolts + rust stain around bolts
    for bx in (5, 16):
        cv.set(bx, 11, st[4])
        cv.set(bx, 12, ch[3])

    # 2) Classic Japanese T-horn / mushroom dark cast-iron mooring bollard (x=5..16, y=1..12)
    # Lower cast-iron trunk column (x=7..14, y=5..11)
    cv.rect(7, 5, 14, 11, kr[2])
    cv.vline(7, 5, 11, kr[0])
    cv.vline(8, 5, 11, kr[3])           # cylindrical left highlight
    cv.vline(13, 5, 11, kr[1])
    cv.vline(14, 5, 11, kr[0])

    # Protruding left & right mooring horns (x=4..6 and x=15..17 at y=4..6)
    cv.rect(4, 4, 6, 6, kr[2])
    cv.hline(4, 6, 4, st[4])
    cv.hline(4, 6, 6, kr[0])
    cv.rect(15, 4, 17, 6, kr[1])
    cv.hline(15, 17, 4, kr[3])
    cv.hline(15, 17, 6, kr[0])

    # Heavy 3/4 oval mushroom cap on top of bollard (x=6..15, y=1..4 -> 4px deep 3/4 top!)
    cv.hline(8, 13, 1, kr[1])
    cv.hline(7, 14, 2, st[4])           # sunlit upper-left bevel
    cv.hline(6, 15, 3, kr[3])
    cv.hline(7, 14, 4, kr[1])           # front rim of cap
    # Salt-rust patina mottling on dark cast-iron cap & column
    cv.set(11, 2, ch[4])
    cv.set(12, 3, br[3])
    cv.set(13, 3, ch[3])
    cv.set(9, 4, ch[2])

    # 3) Thick weathered cream hemp mooring rope wrapped tightly 3 turns around bollard waist (y=6..10)
    for ry, hi_off in [(6, 0), (8, 1), (10, 0)]:
        cv.hline(6, 15, ry, cr[4])
        # Diagonal braided hemp strand texture!
        for x in range(6, 16):
            phase = (x + hi_off) % 3
            if phase == 0:
                cv.set(x, ry, cr[6] if x < 12 else cr[5])
            elif phase == 1:
                cv.set(x, ry, cr[4])
            else:
                cv.set(x, ry, sw[2])    # rope twist groove
        # Rope wrap outer rounded knuckles & shadow underneath
        cv.set(6, ry, cr[3])
        cv.set(15, ry, sw[2])
        if ry < 10:
            cv.hline(7, 14, ry + 1, sw[1])

    # 4) Neat flat spiral deck coil of spare mooring rope on pier to the right (x=18..29, y=8..13)
    # Taut connecting strand from bollard bottom turn into deck coil + mooring line trailing off left
    cv.line(3, 8, 6, 7, cr[5])
    cv.line(2, 9, 6, 8, sw[2])
    cv.line(15, 10, 19, 11, cr[4])

    # 3/4 elliptical spiral hemp coil (x=18..29, y=8..13, 12x6px tight concentric spiral, no donut hole!)
    for y in range(8, 14):
        for x in range(18, 30):
            dx = (x - 23.5) / 5.5
            dy = (y - 10.5) / 2.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.05:
                # Concentric tight spiral rope wraps right to the center tuck!
                ring = int((r2 ** 0.5) * 4.2)
                if y >= 13 or r2 > 0.85:
                    c = sw[1] if y >= 11 else cr[4]
                elif ring % 2 == 0:
                    c = cr[6] if (y <= 10 and (x + y) % 2 == 0) else cr[4]
                else:
                    c = sw[2] if y >= 11 else cr[3]
                cv.set(x, y, c)
    # Center spiral rope end tuck
    cv.set(23, 10, cr[6])
    cv.set(24, 11, sw[2])

    return cv.save("jp-j05-pier-bollard-rope")


# ---------------------------------------------------------------------------
# 6. jp-j05-harbor-crane-sm (32x48, 2x3, C)
#    Compact salt-weathered blue Japanese fishing-port hydraulic jib hoist crane
#    with hanging steel hook and rope coil
# ---------------------------------------------------------------------------
def gen_harbor_crane_sm() -> Path:
    cv = Canvas(32, 48)
    bl = R["blue"]
    tl = R["tile"]
    nv = R["navy"]
    st = R["steel"]
    cn = R["concrete"]
    yl = R["yellow"]
    rd = R["red"]
    ch = R["cha"]
    br = R["brick"]
    cr = R["cream"]
    sw = R["straw"]
    kr = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow (pedestal + hanging hook drop shadow on right)
    cv.rect(4, 44, 29, 46, asp[0])
    cv.rect(22, 42, 29, 45, asp[0])

    # 1) Heavy square concrete & bolted steel turntable pedestal (x=3..20, y=35..44)
    # 3/4 Concrete plinth top plane (y=35..39, 5px deep)
    cv.box(3, 35, 20, 39, cn[1], cn[4])
    cv.hline(4, 19, 36, cn[5])
    cv.hline(4, 19, 39, cn[6])          # crisp front top edge
    # Concrete vertical front face (y=40..44) with slight rust/moss stain
    cv.box(3, 40, 20, 44, cn[0], cn[2])
    cv.hline(4, 19, 40, cn[1])
    cv.set(6, 42, ch[3])
    cv.set(16, 41, R["moss"][2])

    # Circular steel slewing base flange bolted onto concrete top (x=6..15, y=34..38)
    cv.rect(6, 34, 15, 38, st[1])
    cv.hline(7, 14, 34, st[4])
    cv.hline(7, 14, 35, tl[3])
    for bx in (7, 10, 13):
        cv.set(bx, 37, st[5])           # anchor bolts

    # 2) Vertical painted harbor-blue steel column mast (x=7..14, y=13..35)
    for y in range(13, 35):
        cv.set(7, y, nv[0])
        cv.set(8, y, bl[4])             # left sunlit cylinder highlight
        cv.set(9, y, bl[3])
        cv.set(10, y, bl[3])
        cv.set(11, y, bl[2])
        cv.set(12, y, tl[2])
        cv.set(13, y, bl[1])
        cv.set(14, y, nv[0])

    # Yellow-and-dark hazard chevron band around lower mast waist (y=29..32)
    for y in range(29, 33):
        for x in range(8, 14):
            is_yl = ((x + y) // 2) % 2 == 0
            cv.set(x, y, (yl[4] if x < 11 else yl[3]) if is_yl else kr[1])

    # Salt-spray rust patches on blue mast
    for rx, ry, rc in [(9, 18, ch[4]), (10, 19, br[3]), (12, 25, ch[3]), (11, 26, br[2])]:
        cv.set(rx, ry, rc)

    # Side hydraulic control box (left of column x=4..7, y=23..28) & winch cable drum (x=8..15, y=20..24)
    cv.box(4, 23, 7, 28, st[0], st[3])
    cv.set(5, 24, rd[4])                # emergency stop button
    cv.set(5, 26, yl[4])                # hoist switch
    # Winch drum on column with wound steel cable
    cv.rect(9, 20, 15, 24, st[1])
    for wx in range(10, 15):
        cv.vline(wx, 21, 23, st[4] if wx % 2 == 0 else st[2])

    # 3) Diagonal Hydraulic Ram Cylinder bracing the boom (from x=14,y=21 up to x=21,y=11)
    # Lower painted cylinder barrel
    cv.line(14, 21, 17, 16, bl[2])
    cv.line(13, 21, 16, 16, bl[4])
    # Upper shiny chrome piston rod
    cv.line(17, 15, 21, 10, st[6])
    cv.line(18, 15, 21, 11, st[3])

    # 4) Angled 3/4 Box-Section Steel Jib Boom reaching up-right (from x=6,y=14 to x=27,y=4)
    # Showing distinct 2-3px bright blue 3/4 top face + darker blue front/side web!
    for x in range(6, 28):
        # Centerline y interpolates smoothly from y=14 at x=6 to y=5 at x=27
        y_top = 13 - ((x - 6) * 9) // 21
        cv.set(x, y_top - 1, nv[0])     # upper outline
        cv.set(x, y_top, bl[5])         # 3/4 sunlit top plate of boom
        cv.set(x, y_top + 1, bl[4])     # 3/4 top-front bevel
        cv.set(x, y_top + 2, bl[2])     # vertical side web
        cv.set(x, y_top + 3, bl[1])     # lower web shadow
        cv.set(x, y_top + 4, nv[0])     # bottom outline
        # Occasional salt-rust fleck on boom
        if x in (11, 18, 22):
            cv.set(x, y_top + 2, ch[4])

    # Column-to-boom pivot knuckle cap (x=6..14, y=11..15)
    cv.box(7, 11, 13, 15, nv[0], bl[3])
    cv.hline(8, 12, 12, bl[5])
    cv.set(10, 13, st[5])               # heavy pivot pin

    # Yellow safety pulley sheave head at jib tip (x=24..28, y=4..9)
    cv.box(24, 4, 28, 9, kr[0], yl[4])
    cv.hline(25, 27, 5, yl[5])
    cv.set(26, 7, st[2])                # pulley axle

    # 5) Taut vertical steel hoist wire & weighted cargo pulley hook block!
    # Wire cable running along top of boom and dropping vertically from x=26, y=9..27
    cv.line(11, 11, 24, 4, st[4])
    cv.vline(25, 9, 27, st[4])
    cv.vline(26, 9, 27, st[1])

    # Weighted yellow-and-black hazard pulley block (x=23..28, y=27..31)
    cv.box(23, 27, 28, 31, kr[0], yl[4])
    cv.set(24, 28, kr[1])
    cv.set(26, 28, yl[5])
    cv.set(25, 29, kr[1])
    cv.set(27, 29, yl[3])
    # Curved forged steel cargo hook with rust patina hanging below (x=24..27, y=32..36)
    cv.vline(25, 32, 34, st[4])
    cv.set(26, 32, st[5])
    cv.set(24, 34, st[4])
    cv.set(24, 35, ch[4])
    cv.set(24, 36, st[2])
    cv.hline(25, 27, 36, st[3])
    cv.set(27, 35, st[6])               # upturned hook point!

    # 6) Neat tight spiral cream hemp rope resting beside pedestal on quay (x=18..29, y=38..44)
    for y in range(38, 44):
        for x in range(18, 29):
            dx = (x - 23.0) / 5.2
            dy = (y - 40.5) / 2.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                ring = int((r2 ** 0.5) * 3.8)
                if r2 > 0.78:
                    c = sw[1] if y >= 42 else cr[4]
                elif ring % 2 == 0:
                    c = cr[6] if y <= 40 else cr[4]
                else:
                    c = sw[2] if (x + y) % 2 == 0 else cr[3]
                cv.set(x, y, c)
    cv.set(23, 40, cr[6])
    cv.set(24, 41, sw[2])

    return cv.save("jp-j05-harbor-crane-sm")


# ---------------------------------------------------------------------------
# 7. jp-j05-dock-wooden-pier (64x32, 4x2, A)
#    Weathered timber Japanese village harbor pier walkway planked over
#    barnacle-crusted pilings with tied rubber tire fenders
# ---------------------------------------------------------------------------
def gen_dock_wooden_pier() -> Path:
    cv = Canvas(64, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    stn = R["stone"]
    cw = R["coolwhite"]
    ms = R["moss"]
    tl = R["teal"]
    nv = R["navy"]
    asp = R["asphalt"]
    kr = R["kuro"]
    cr = R["cream"]
    sw = R["straw"]
    st = R["steel"]

    # Dark shallow harbor water / piling base shadow at y=29..31
    cv.rect(2, 29, 62, 31, nv[0])
    for x in range(3, 61, 4):
        cv.hline(x, x + 1, 30, tl[0])   # subtle dark tidal water glint

    # 1) Four thick round timber pilings underneath the pier (x centers: 7, 23, 40, 56)
    # Upper timber in under-deck shadow (y=20..24), lower tidal zone encrusted with barnacles & sea-moss (y=25..30)!
    for px0 in (4, 20, 37, 53):
        for y in range(20, 31):
            for dx in range(6):
                x = px0 + dx
                if dx in (0, 5):
                    c = dw[0]
                elif y <= 23:
                    # Wet dark pilings shaded under pier deck
                    c = dw[2] if dx in (1, 2) else dw[1]
                elif y <= 25:
                    # Greenish-dark tidal sea-moss algae band!
                    c = ms[2] if (dx + y) % 2 == 0 else ms[1]
                else:
                    # Bumpy whitish-grey crust of coastal barnacles (fujitsubo)!
                    if (x * 5 + y * 3) % 3 == 0:
                        c = stn[5] if dx in (1, 2) else stn[4]
                    elif (x + y) % 2 == 0:
                        c = cw[3] if dx == 1 else stn[3]
                    else:
                        c = ms[1] if y == 26 else dw[2]
                cv.set(x, y, c)
        # Tiny pale water-ripple line right around base of each piling
        cv.hline(px0, px0 + 5, 30, tl[1])
        cv.set(px0 + 1, 30, tl[2])

    # Cross-bracing diagonal timber beam visible under the deck between pilings
    cv.line(10, 21, 20, 27, dw[2])
    cv.line(10, 22, 20, 28, dw[1])
    cv.line(43, 27, 53, 21, dw[2])
    cv.line(43, 28, 53, 22, dw[1])

    # 2) Class A Deep 3/4 Planked Timber Walkway Top Deck (x=1..62, y=2..17 -> 16px deep top plane!)
    cv.box(1, 2, 62, 17, dw[1], cd[3])

    # Back longitudinal stringer curb beam (y=2..3)
    cv.hline(2, 61, 2, cd[5])
    cv.hline(2, 61, 3, wd[3])

    # Transverse weathered cedar & bleached driftwood walkway planks (x=2..61, y=4..15)
    # 4px wide boards separated by soft weathered `dw[2]`/`wd[2]` seams (no harsh black grid!)
    plank_tones = [
        (cd[4], cd[3]),
        (stn[4], cd[3]),   # salt-silvered cedar plank
        (cd[3], wd[4]),
        (cd[4], stn[4]),
        (wd[4], cd[2]),
    ]
    plank_idx = 0
    for px in range(2, 61, 4):
        hi_col, mid_col = plank_tones[plank_idx % len(plank_tones)]
        plank_idx += 1
        w_b = min(3, 61 - px)
        for bx in range(px, px + w_b):
            for y in range(4, 16):
                # Subtle woodgrain & staggered mid-plank butt joint on occasional planks
                if bx == px:
                    c = hi_col if (y + plank_idx) % 5 != 0 else cd[5]
                else:
                    c = mid_col if (bx + y + plank_idx) % 6 != 0 else wd[3]
                cv.set(bx, y, c)
        # Plank gap seam on 4th pixel
        if px + 3 <= 61:
            for y in range(4, 16):
                cv.set(px + 3, y, wd[2] if y % 3 != 0 else dw[2])
        # Tiny iron nail / bolt dots near top and bottom stringers
        if px + 1 <= 60:
            cv.set(px + 1, 5, dw[2])
            cv.set(px + 1, 14, dw[2])

    # Raised low timber wheel-guard blocks & small iron mooring cleat along edges
    for cx0 in (6, 26, 46):
        # 2px raised timber curb block along back edge (y=2..4)
        cv.rect(cx0, 1, cx0 + 9, 2, cd[5])
        cv.hline(cx0, cx0 + 9, 3, wd[2])
        cv.set(cx0 + 1, 2, st[3])
        cv.set(cx0 + 8, 2, st[3])
    # Small rusted iron mooring cleat on front-right deck corner (x=54..58, y=14..15)
    cv.hline(54, 58, 14, st[3])
    cv.set(55, 15, dw[1])
    cv.set(57, 15, dw[1])

    # 1px crisp sunlit front edge of deck (y=16..17)
    cv.hline(2, 61, 16, cd[5])
    cv.hline(2, 61, 17, wd[4])

    # 3) Front Vertical Structural Fascia Beam (y=18..21) under deck overhang
    cv.rect(1, 18, 62, 21, wd[2])
    cv.hline(1, 62, 18, dw[1])          # crisp 1px under-eave shadow!
    cv.hline(1, 62, 21, dw[0])
    # Iron bolt heads along front fascia beam
    for bx in range(5, 60, 8):
        cv.set(bx, 19, st[4])
        cv.set(bx, 20, R["cha"][3])     # slight rust drip under bolt

    # 4) Three Tied Black/Slate Rubber Tire Fenders hanging on front fascia!
    # Placed between pilings at x=11..18, x=28..35, x=45..52 (y=18..26)
    for tx in (11, 28, 45):
        # Hemp tie rope looped over front edge of pier at y=16..19
        cv.vline(tx + 3, 16, 19, cr[5])
        cv.vline(tx + 4, 16, 19, sw[2])

        # Drop shadow cast by tire onto fascia & water
        cv.vline(tx + 8, 19, 25, dw[0])

        # 8x8 chunky rubber tire donut (tx..tx+7, y=19..26)
        for dy in range(8):
            for dx in range(8):
                # Corner cutouts for round tire silhouette
                if (dx in (0, 7) and dy in (0, 1, 6, 7)) or (dx in (1, 6) and dy in (0, 7)):
                    continue
                # Inner 2x2 hollow center (dx=3..4, dy=3..4)
                if 3 <= dx <= 4 and 3 <= dy <= 4:
                    cv.set(tx + dx, 19 + dy, dw[0])
                    continue
                # Rubber tire tread shading (upper-left tread gleam, dark vulcanized rubber body)
                if dy <= 1 or (dx <= 1 and dy <= 4):
                    c = asp[3] if (dx + dy) % 2 == 0 else kr[3]
                elif dy >= 6 or dx >= 6:
                    c = kr[0]
                else:
                    c = kr[1] if (dx + dy) % 2 == 0 else asp[1]
                cv.set(tx + dx, 19 + dy, c)

    return cv.save("jp-j05-dock-wooden-pier")


# ---------------------------------------------------------------------------
# 8. jp-j05-harbor-ramp-winch (32x32, 2x2, A)
#    Weathered coastal fishing-village steel boat-hauling winch drum
#    coiled with rusted cable resting on mossy concrete block
# ---------------------------------------------------------------------------
def gen_harbor_ramp_winch() -> Path:
    cv = Canvas(32, 32)
    cn = R["concrete"]
    stn = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    st = R["steel"]
    tl = R["tile"]
    ch = R["cha"]
    rt = R["rooftile"]
    br = R["brick"]
    kr = R["kuro"]
    orng = R["orange"]
    rd = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    cv.rect(3, 29, 30, 30, asp[0])
    cv.hline(5, 29, 31, asp[0])

    # 1) Class A Mossy Harbor Concrete Foundation Block (x=2..28, y=16..29)
    # 7px deep 3/4 horizontal top surface (y=16..22)
    cv.box(2, 16, 28, 22, cn[1], cn[4])
    cv.rect(3, 17, 27, 21, cn[4])
    cv.hline(3, 27, 17, stn[5])
    # 1px crisp front top bevel at y=22
    cv.hline(3, 27, 22, cn[5])
    # Front vertical concrete face (y=23..29)
    cv.box(2, 23, 28, 29, cn[0], cn[2])
    cv.hline(3, 27, 23, cn[1])          # under-edge bevel shadow

    # Creeping coastal green moss patches over concrete corners & front face!
    moss_pts = [
        (3, 17, ms[3]), (4, 17, ms[4]), (5, 18, ms[2]), (3, 18, fl[2]),
        (24, 20, ms[3]), (25, 21, ms[4]), (26, 21, ms[2]), (27, 22, ms[3]),
        (25, 22, ms[3]), (26, 23, ms[2]), (25, 24, ms[1]), (27, 23, fl[2]),
        (4, 22, ms[3]), (4, 23, ms[2]), (5, 23, ms[3]), (4, 24, ms[1]),
        (11, 27, ms[2]), (12, 28, ms[1]), (22, 27, ms[2]), (23, 28, ms[3]),
    ]
    for mx, my, mc in moss_pts:
        cv.set(mx, my, mc)

    # Bolted steel bedplate mounted onto concrete top (x=4..26, y=17..20)
    cv.rect(4, 18, 26, 20, st[1])
    cv.hline(5, 25, 18, st[3])
    for bx in (5, 12, 21, 25):
        cv.set(bx, 19, st[5])

    # 2) Left Reduction Gearbox & Electric Motor Housing (Class A 3/4 box: x=4..11, y=6..18)
    # 5px 3/4 top cover (y=6..10) + 1px bright edge + front ribbed housing (y=11..18)
    cv.box(4, 6, 11, 10, tl[0], tl[4])
    cv.rect(5, 7, 10, 9, tl[5])
    cv.set(9, 8, ch[4])                 # salt-rust spot on motor top
    cv.hline(5, 10, 10, st[5])          # 1px front brow
    # Front motor body with horizontal cooling fins
    cv.box(4, 11, 11, 18, tl[0], tl[2])
    for fy in (12, 14, 16):
        cv.hline(5, 10, fy, tl[4])
        cv.hline(5, 10, fy + 1, tl[1])
    # Small control switch box mounted on left side (x=3..5, y=10..14)
    cv.box(3, 10, 5, 14, st[0], st[3])
    cv.set(4, 11, rd[4])
    cv.set(4, 13, orng[4])

    # 3) Heavy Flanged Cylindrical Winch Drum Coiled with Rusted Steel Cable (x=12..25, y=4..18)
    # Left circular steel drum flange (x=12..13, y=4..18)
    cv.vline(12, 5, 17, st[0])
    cv.vline(13, 4, 18, st[4])
    cv.set(13, 4, st[5])
    cv.set(13, 18, st[1])

    # Tightly wound rusted steel wire-rope coils across drum core (x=14..22, y=5..17)
    # Shaded cylindrically top-to-bottom + vertical cable strand grooves!
    for x in range(14, 23):
        groove = (x % 2 == 1)
        for y in range(5, 18):
            if y == 5:
                c = kr[1]
            elif y <= 7:
                # Upper sunlit cylinder arc (metallic steel glint + warm orange rust)
                c = st[5] if not groove else rt[4]
            elif y <= 10:
                c = ch[5] if not groove else ch[3]
            elif y <= 13:
                c = st[3] if not groove else br[3]
            elif y <= 16:
                c = ch[2] if not groove else br[1]
            else:
                c = kr[0]
            cv.set(x, y, c)

    # Right circular drum flange & exposed ratchet gear teeth (x=23..26, y=4..18)
    cv.vline(23, 4, 18, st[4])
    cv.vline(24, 5, 17, st[1])
    # Toothed ratchet wheel & manual brake lever on right end (x=25..28)
    for gy in range(6, 17, 2):
        cv.set(25, gy, st[4])
        cv.set(25, gy + 1, kr[1])
    # Bearing A-frame pedestal on right (x=24..26, y=11..18) + angled brake hand-lever
    cv.rect(24, 12, 26, 18, tl[2])
    cv.vline(25, 12, 18, tl[4])
    cv.line(26, 11, 29, 5, st[4])       # manual clutch/brake lever
    cv.rect(28, 4, 29, 5, rd[3])        # red grip knob

    # 4) Front fairlead roller & taut rusted hauling cable paying out down the boat ramp!
    cv.box(15, 19, 21, 22, st[0], st[3])
    cv.hline(16, 20, 20, st[5])         # horizontal guide roller
    # Cable paying out forward-downward over concrete curb (x=17..19, y=15..31)
    cv.line(18, 15, 17, 31, ch[4])
    cv.line(19, 15, 18, 31, st[2])

    return cv.save("jp-j05-harbor-ramp-winch")


# ---------------------------------------------------------------------------
# 9. jp-j05-harbor-fuel-pump (32x32, 2x2, A)
#    Salt-worn retro crimson marine diesel fuel dispenser pump standing on a
#    harbor concrete curb with coiled black fueling hose
# ---------------------------------------------------------------------------
def gen_harbor_fuel_pump() -> Path:
    cv = Canvas(32, 32)
    rd = R["red"]
    br = R["brick"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]
    cn = R["concrete"]
    st = R["steel"]
    kr = R["kuro"]
    asp = R["asphalt"]
    yl = R["yellow"]
    tl = R["teal"]

    # Ground contact shadow
    cv.rect(3, 29, 30, 30, asp[0])
    cv.hline(5, 29, 31, asp[0])

    # 1) Harbor Concrete Fueling Island Curb (x=2..28, y=22..29)
    # 4px 3/4 concrete island top (y=22..25) + 4px front curb face (y=26..29)
    cv.box(2, 22, 28, 25, cn[1], cn[4])
    cv.hline(3, 27, 23, cn[5])
    cv.hline(3, 27, 25, cn[6])
    cv.box(2, 26, 28, 29, cn[0], cn[2])
    cv.hline(3, 27, 26, cn[1])
    # Yellow-and-dark hazard stripe markings on front corners of concrete curb
    for hx in (3, 4, 25, 26):
        cv.set(hx, 27, yl[4] if hx % 2 == 1 else kr[1])
        cv.set(hx, 28, kr[1] if hx % 2 == 1 else yl[3])

    # Small yellow steel U-pipe crash guard post on left corner of island (x=3..5, y=16..24)
    cv.vline(3, 17, 24, yl[4])
    cv.vline(4, 17, 24, yl[2])
    cv.hline(3, 5, 16, yl[5])
    cv.vline(5, 17, 24, yl[3])

    # 2) Class A Retro Showa Crimson Marine Diesel Pump Cabinet (x=7..21, y=2..24)
    # Strictly vertical left/right walls (x=7..21), prominent 6px 3/4 top roof (y=2..7)!
    cv.box(7, 2, 21, 7, rd[0], rd[3])
    cv.rect(8, 3, 20, 6, rd[4])
    # Sunlit upper-left bevel + salt-bleached wear spot on roof
    cv.hline(8, 20, 3, rd[5])
    cv.set(17, 4, br[5])
    cv.set(18, 5, ch[4])
    # Small round chrome vent / dome cap centered on top roof
    cv.rect(13, 3, 15, 5, st[4])
    cv.set(13, 3, st[6])
    # 1px crisp bright front roof edge at y=7 + 1px deep eave shadow at y=8
    cv.hline(8, 20, 7, rd[5])
    cv.hline(7, 21, 8, rd[0])

    # Front cabinet body (x=7..21, y=9..24)
    cv.box(7, 9, 21, 24, rd[0], rd[2])
    cv.vline(8, 9, 23, rd[4])           # left front vertical highlight edge
    cv.vline(20, 9, 23, rd[1])          # right front edge shading

    # Retro cream analog roller-meter dial window (x=9..19, y=9..14)
    cv.box(9, 9, 19, 14, st[1], cr[6])
    cv.hline(10, 18, 10, wh[6])
    # Black mechanical liter/yen counter digits inside window
    for dx in (11, 13, 15, 17):
        cv.set(dx, 11, kr[1])
        cv.set(dx, 12, kr[2])
    # Tiny teal-green '軽油' (marine diesel) grade badge stripe at bottom of dial
    cv.hline(10, 18, 13, tl[3])
    cv.set(11, 13, wh[6])
    cv.set(14, 13, wh[6])

    # Lower crimson access door panel (x=9..19, y=16..23) with white/yellow warning label & salt rust
    cv.box(9, 16, 19, 23, rd[1], rd[3])
    cv.hline(10, 18, 17, wh[5])         # retro white stripe across belly
    cv.hline(12, 16, 18, yl[4])         # yellow hazard caution sticker
    cv.set(17, 20, st[4])               # panel key latch
    # Salt-spray rust mottling along bottom skirt of crimson cabinet
    for rx, ry, rc in [(8, 23, ch[3]), (9, 23, br[2]), (10, 22, ch[4]), (18, 23, br[2]), (19, 22, ch[3]), (20, 23, br[1])]:
        cv.set(rx, ry, rc)

    # 3) Side Nozzle Boot, Chrome/Brass Fuel Nozzle & Coiled Black Rubber Fueling Hose (x=21..29)
    # Side steel hanger bracket & holster (x=21..24, y=10..14)
    cv.rect(21, 11, 23, 14, st[2])
    cv.set(22, 11, st[5])
    # Angled silver/brass trigger nozzle resting in holster (x=22..25, y=8..12)
    cv.line(23, 8, 22, 11, st[6])
    cv.set(24, 9, yl[4])                # brass valve handle

    # Thick double-looped black rubber marine fueling hose hanging neatly at x=22..29, y=12..25!
    # Clear rubber sheen highlights (`asp[4]`, `st[3]`) so dark hose reads sharply on any ground
    cv.vline(28, 14, 23, asp[4])        # outer loop sunlit rubber sheen
    cv.vline(29, 15, 22, kr[0])         # outer outline
    cv.vline(27, 15, 22, kr[1])
    # Inner hose loop
    cv.vline(24, 14, 22, asp[4])        # inner loop rubber highlight
    cv.vline(25, 14, 21, kr[1])
    cv.vline(23, 15, 21, kr[0])
    # Top & bottom loop curves connecting at hanger (y=12..13) and bottom bend (y=23..24)
    cv.hline(23, 27, 12, st[3])
    cv.hline(24, 28, 13, kr[2])
    cv.hline(24, 28, 23, asp[3])
    cv.hline(25, 27, 24, kr[0])
    cv.hline(24, 26, 21, kr[2])

    return cv.save("jp-j05-harbor-fuel-pump")


# ---------------------------------------------------------------------------
# 10. jp-j05-harbor-life-ring (16x32, 1x2, C)
#     Crisp orange-and-white maritime rescue lifebuoy ring mounted on a
#     weathered harbor safety post with coiled throw-line
# ---------------------------------------------------------------------------
def gen_harbor_life_ring() -> Path:
    cv = Canvas(16, 32)
    orng = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    yl = R["yellow"]
    sw = R["straw"]
    st = R["steel"]
    cn = R["concrete"]
    ch = R["cha"]
    kr = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    cv.rect(4, 29, 14, 30, asp[0])
    cv.hline(6, 13, 31, asp[0])

    # 1) Bolted harbor concrete base plinth (x=4..11, y=25..29)
    cv.box(4, 25, 11, 27, cn[1], cn[4])
    cv.hline(5, 10, 25, cn[5])
    cv.box(4, 28, 11, 29, cn[0], cn[2])
    cv.set(5, 26, st[4])
    cv.set(10, 26, st[4])

    # 2) Weathered white-painted steel safety post & cute 3/4 red slanted rain-hood cap!
    # Vertical post (x=6..9, y=5..26) visible above, through center hole, and below lifebuoy
    for y in range(5, 26):
        cv.set(6, y, cw[1])
        cv.set(7, y, wh[5])             # sunlit post face
        cv.set(8, y, cw[3])
        cv.set(9, y, cw[0])
    # Slight salt-rust spots on post
    cv.set(8, 23, ch[4])
    cv.set(7, 24, ch[3])

    # 3/4 Red harbor safety shelter mini-hood at top of post (x=2..13, y=1..5)
    cv.hline(3, 12, 1, rd[0])
    cv.rect(2, 2, 13, 4, rd[3])         # 3px 3/4 slanted metal hood top
    cv.hline(3, 12, 2, rd[5])           # bright upper bevel
    cv.hline(2, 13, 4, wh[6])           # crisp white front safety trim!
    cv.hline(3, 12, 5, rd[0])           # under-hood shadow

    # 3) Coiled Yellow/Cream Floating Rescue Throw-Line hanging on lower hook (x=4..11, y=19..24)
    # Drawn right below/behind lower rim of lifebuoy so the ring sits proudly in front!
    for y in range(19, 25):
        for x in range(4, 12):
            if (x in (4, 11)) and (y in (19, 24)):
                continue
            if 7 <= x <= 8 and 21 <= y <= 22:
                continue  # post visible in center of hank
            groove = (x % 2 == 0)
            if y <= 20:
                c = yl[5] if not groove else cr[4]
            elif y <= 22:
                c = yl[4] if not groove else sw[3]
            else:
                c = yl[2] if not groove else sw[1]
            cv.set(x, y, c)

    # 4) Crisp Orange-and-White Maritime Rescue Lifebuoy Ring (12x12px torus: x=2..13, y=7..18)
    # Outer grab-line beckets (cream rope loops) at 4 diagonal corners
    for gx, gy in [(2, 8), (13, 8), (2, 17), (13, 17)]:
        cv.set(gx, gy, cr[5] if gy == 8 else sw[2])

    for dy in range(12):
        for dx in range(12):
            x = 2 + dx
            y = 7 + dy
            # Distance from center (5.5, 5.5) for crisp circular torus with clear 4x4 center hole
            rx = dx - 5.5
            ry = dy - 5.5
            r2 = rx * rx + ry * ry
            if r2 > 34.5 or r2 < 5.5:
                continue

            # Crisp 2px reflective white tape bands at N, S, E, W axes;
            # wide vivid international rescue orange across all 4 quadrants!
            is_white_band = (5 <= dx <= 6 and (dy <= 3 or dy >= 8)) or (5 <= dy <= 6 and (dx <= 3 or dx >= 8))

            # Dark outer/inner outline & 3D torus shading
            is_outer_rim = r2 > 26.5
            is_inner_rim = r2 < 9.0
            upper_left = (rx + ry) < -1.0
            lower_right = (rx + ry) > 2.2

            if is_outer_rim and lower_right:
                c = rd[0] if not is_white_band else cw[0]
            elif is_inner_rim:
                c = rd[1] if not is_white_band else cw[2]
            elif is_white_band:
                if upper_left:
                    c = wh[6]
                elif lower_right:
                    c = cw[3]
                else:
                    c = wh[5]
            else:
                # International rescue orange torus volume
                if upper_left and not is_outer_rim:
                    c = orng[5]
                elif upper_left:
                    c = orng[4]
                elif lower_right:
                    c = rd[2] if is_outer_rim else orng[2]
                else:
                    c = orng[3]
            cv.set(x, y, c)

    # Red steel mounting J-brackets gripping top & sides of lifebuoy
    cv.set(7, 7, st[4])
    cv.set(8, 7, st[2])
    cv.set(2, 12, st[3])
    cv.set(13, 12, st[2])

    return cv.save("jp-j05-harbor-life-ring")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder (with labels & 1x corner thumbnails)
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("jp-j05-fishing-boat-wh-s", "5x2 (80x32) C | white coastal gyosen"),
    ("jp-j05-fishing-boat-bl-s", "5x2 (80x32) C | tairyobata catch boat"),
    ("jp-j05-wood-rowboat-old", "3x2 (48x32) C | cedar tenmasen + oars"),
    ("jp-j05-boat-wreck-rust", "4x2 (64x32) C | derelict wreck + grass"),
    ("jp-j05-pier-bollard-rope", "2x1 (32x16) C | cast-iron bollard + rope"),
    ("jp-j05-harbor-crane-sm", "2x3 (32x48) C | blue harbor jib crane"),
    ("jp-j05-dock-wooden-pier", "4x2 (64x32) A | timber pier + barnacles"),
    ("jp-j05-harbor-ramp-winch", "2x2 (32x32) A | slipway cable winch"),
    ("jp-j05-harbor-fuel-pump", "2x2 (32x32) A | crimson marine diesel"),
    ("jp-j05-harbor-life-ring", "1x2 (16x32) C | harbor lifebuoy post"),
]


def build_preview_4x(paths: list[Path]) -> Path:
    cols = 2
    rows = 5
    cell_w, cell_h = 440, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J05_B03 - Fishing Harbor, Boats, Pier & Mooring 10-Pack | 4x Nearest-Neighbor QA + 1x Thumb | fable-city.json",
        fill=(232, 236, 245, 255),
    )

    by_stem = {p.stem: p for p in paths}
    for idx, (stem, sub) in enumerate(ITEMS_META):
        p = by_stem[stem]
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = hdr_h + r * cell_h

        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(36, 40, 52, 255),
            outline=(72, 80, 98, 255),
        )
        draw.text((x0 + 14, y0 + 12), f"{idx + 1}. {stem}", fill=(246, 224, 136, 255))
        draw.text((x0 + 14, y0 + 27), sub, fill=(172, 182, 202, 255))

        # 1x actual-size corner thumbnail
        thumb_pad = 6
        tx1 = x0 + cell_w - 14
        tx0 = tx1 - (w + thumb_pad * 2)
        ty0 = y0 + 12
        ty1 = ty0 + (h + thumb_pad * 2)
        draw.rectangle([tx0, ty0, tx1, ty1], fill=(26, 29, 38, 255), outline=(88, 98, 120, 255))
        sheet.alpha_composite(im, (tx0 + thumb_pad, ty0 + thumb_pad))
        draw.text((tx0, ty1 + 2), "1x", fill=(140, 150, 170, 255))

        # 4x nearest-neighbor stage centered in lower cell area
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 54 + ((cell_h - 66) - im4.height) // 2
        chk = 8
        for cy in range(0, im4.height, chk):
            for cx in range(0, im4.width, chk):
                tone = (48, 53, 68, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (40, 44, 58, 255)
                draw.rectangle(
                    [
                        sx + cx,
                        sy + cy,
                        min(sx + im4.width - 1, sx + cx + chk - 1),
                        min(sy + im4.height - 1, sy + cy + chk - 1),
                    ],
                    fill=tone,
                )
        draw.rectangle([sx - 1, sy - 1, sx + im4.width, sy + im4.height], outline=(92, 102, 126, 255))
        sheet.alpha_composite(im4, (sx, sy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        gen_fishing_boat_wh_s,
        gen_fishing_boat_bl_s,
        gen_wood_rowboat_old,
        gen_boat_wreck_rust,
        gen_pier_bollard_rope,
        gen_harbor_crane_sm,
        gen_dock_wooden_pier,
        gen_harbor_ramp_winch,
        gen_harbor_fuel_pump,
        gen_harbor_life_ring,
    ]
    paths = [fn() for fn in builders]
    sheet = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x QA sheet -> {sheet}")


if __name__ == "__main__":
    main()
