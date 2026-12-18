#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Art Generator for Japanese Rural Objects — J02 Batch j02_b02
(버려진 녹슨 시골 폐버스 6종 바리에이션 & 현역 쇼와 노선버스 4종)

All 10 sprites are 100% locked to `fable-city.json` (pv=0, av=0, pure_black=0)
and strictly follow Form-Class A 3/4 orthographic vehicle standards:
  - bus-side:   6x2 tiles (96x32 px)
  - bus-nose:   2x4 tiles (32x64 px)
  - truck-side: 5x2 tiles (80x32 px) [rural shuttle microbus]
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black in palette {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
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

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Vehicle Sub-Component Helpers (Rich Pixel Art, NOT flat boxes)
# ---------------------------------------------------------------------------

def draw_ground_shadow_side(cv: Canvas, x0: int, x1: int, y_base: int = 29, dark_night: bool = False) -> None:
    """Opaque 2-tier 3/4 ground cast shadow shifted slightly down-right."""
    c_deep = R["ink"][0] if dark_night else R["kuro"][0]
    c_edge = R["kuro"][1] if dark_night else R["asphalt"][1]
    cv.hline(x0 + 2, x1 + 1, y_base, c_deep)
    cv.hline(x0 + 1, x1 + 2, y_base + 1, c_deep)
    if y_base + 2 < cv.h:
        cv.hline(x0 + 3, x1 + 1, y_base + 2, c_edge)


def draw_wheel_clean(cv: Canvas, cx: int, cy: int, radius: int = 4, hub_ramp: str = "steel") -> None:
    """Crisp 3/4 side wheel with wheel-arch void, rubber tire shading, and metallic rim."""
    # Arch recess shadow
    for dy in range(-radius - 1, 2):
        for dx in range(-radius - 1, radius + 2):
            if dx * dx + dy * dy <= (radius + 1) * (radius + 1) + 1:
                cv.set(cx + dx, cy + dy, R["kuro"][0])
    # Tire body
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            d2 = dx * dx + dy * dy
            if d2 <= radius * radius + 1:
                if dy < -1 and dx < 1:
                    tc = R["kuro"][2]
                elif dy > 2:
                    tc = R["kuro"][0]
                else:
                    tc = R["kuro"][1]
                cv.set(cx + dx, cy + dy, tc)
    # Hubcap / steel rim (crisp 3x3 cross-disc inside 9x9 tire so rubber tread stays thick!)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if dx <= 0 and dy <= 0:
                cv.set(cx + dx, cy + dy, R[hub_ramp][5])
            elif dx > 0 and dy > 0:
                cv.set(cx + dx, cy + dy, R[hub_ramp][2])
            else:
                cv.set(cx + dx, cy + dy, R[hub_ramp][4])
    cv.set(cx, cy, R["kuro"][2])


def draw_wheel_flat_rusted(cv: Canvas, cx: int, cy: int, missing: bool = False) -> None:
    """Sunken, deflated flat tire (or brick-propped hub) for abandoned buses."""
    # Dark corroded wheel well
    for dy in range(-5, 2):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 27:
                cv.set(cx + dx, cy + dy, R["ink"][0])
    if missing:
        # Propped on grey cinderblocks + rusty brake drum
        for dy in range(-2, 2):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    cv.set(cx + dx, cy + dy - 1, R["cha"][2 if dx > 0 else 4])
        cv.rect(cx - 4, cy + 1, cx + 4, cy + 3, R["concrete"][2])
        cv.hline(cx - 4, cx + 3, cy + 1, R["concrete"][4])
        cv.set(cx - 2, cy + 2, R["kuro"][1])
        cv.set(cx + 2, cy + 2, R["kuro"][1])
        return
    # Squashed deflated tire (wider bottom bulge, sunken center)
    for dy in range(-3, 4):
        w_span = 5 if dy >= 2 else 4
        for dx in range(-w_span, w_span + 1):
            if dy == -3 and abs(dx) > 2:
                continue
            tc = R["kuro"][2] if (dy <= -1 and dx <= 0) else R["kuro"][0]
            if dy == 2 and abs(dx) >= 3:
                tc = R["kuro"][1]  # squashed rubber fold
            cv.set(cx + dx, cy + dy, tc)
    # Rusted steel rim
    for dy in range(-1, 2):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                cv.set(cx + dx, cy + dy, R["cha"][3 if (dx + dy) <= 0 else 1])
    cv.set(cx, cy, R["ink"][0])


def draw_window_pane(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    mode: str = "clean",
    frame_c: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a Showa two-tier bus passenger window with rich interior/reflection."""
    fc = frame_c or R["steel"][2]
    cv.box(x0, y0, x1, y1, fc)
    ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    if ix0 > ix1 or iy0 > iy1:
        return

    if mode == "clean":
        cv.rect(ix0, iy0, ix1, iy1, R["glass"][1])
        # Seat back silhouette at bottom
        cv.hline(ix0, ix1, iy1, R["navy"][1])
        if ix1 - ix0 >= 4:
            cv.set(ix0 + 1, iy1 - 1, R["cream"][4])
            cv.set(ix1 - 1, iy1 - 1, R["cream"][3])
        # Showa upper transom bar
        cv.hline(ix0, ix1, iy0 + 1, R["steel"][4])
        # Crisp diagonal sky reflection
        for k in range(min(4, iy1 - iy0)):
            rx = ix0 + 1 + k
            ry = iy1 - k
            if rx <= ix1 and ry > iy0 + 1:
                cv.set(rx, ry, R["glass"][5])
                if rx + 1 <= ix1:
                    cv.set(rx + 1, ry, R["glass"][3])

    elif mode == "micro":
        # Tinted panoramic microbus window
        cv.rect(ix0, iy0, ix1, iy1, R["glass"][0])
        cv.hline(ix0, ix1, iy0, R["glass"][2])
        cv.hline(ix0, ix1, iy1, R["blue"][2])
        for k in range(min(5, iy1 - iy0 + 1)):
            rx = ix0 + 1 + k
            ry = iy1 - k
            if rx <= ix1 and iy0 <= ry <= iy1:
                cv.set(rx, ry, R["glass"][4])
                if rx + 1 <= ix1:
                    cv.set(rx + 1, ry, R["glass"][2])

    elif mode == "cracked":
        # Dark hollow & dusty cracked pane
        cv.rect(ix0, iy0, ix1, iy1, R["ink"][0])
        cv.hline(ix0, ix1, iy0 + 1, R["cha"][2])
        # Jagged glass shards remaining in corners
        cv.set(ix0, iy0, R["glass"][3])
        cv.set(ix0 + 1, iy0, R["glass"][2])
        cv.set(ix1, iy1, R["glass"][3])
        cv.set(ix1, iy1 - 1, R["glass"][4])
        if ix1 - ix0 >= 4:
            cv.set(ix0 + 2, iy0 + 2, R["coolwhite"][3])
            cv.set(ix0 + 3, iy0 + 3, R["glass"][4])

    elif mode == "boarded":
        # Boarded from inside with weathered cedar slats
        cv.rect(ix0, iy0, ix1, iy1, R["wood"][1])
        for ry in range(iy0, iy1 + 1, 2):
            cv.hline(ix0, ix1, ry, R["cedar"][3 if (ry % 4 == 0) else 2])
        cv.vline(ix0, iy0, iy1, R["wood"][2])

    elif mode == "warm_glow":
        # Kids' secret-base warm golden lantern light inside
        cv.rect(ix0, iy0, ix1, iy1, R["orange"][3])
        cv.rect(ix0 + 1, iy0 + 1, max(ix0 + 1, ix1 - 1), max(iy0 + 1, iy1 - 1), R["yellow"][4])
        cv.set((ix0 + ix1) // 2, iy1 - 1, R["yellow"][5])
        cv.hline(ix0, ix1, iy0 + 1, R["cha"][2])  # rusty transom bar
        # Little bunting / sofa silhouette
        cv.set(ix0, iy0, R["red"][3])
        cv.set(ix1, iy1, R["wood"][2])

    elif mode == "horror_glow":
        # Sickly eerie cyan-green paranormal interior glow
        cv.rect(ix0, iy0, ix1, iy1, R["teal"][1])
        cv.rect(ix0 + 1, iy0 + 1, max(ix0 + 1, ix1 - 1), iy1, R["teal"][3])
        cv.set(ix0 + 1, iy0 + 2, R["teal"][4])
        cv.hline(ix0, ix1, iy0 + 1, R["kuro"][1])
        # Crack line
        cv.set(ix1, iy0 + 2, R["glass"][5])

    elif mode == "horror_figure":
        # Eerie glow with dark standing human silhouette watching from inside!
        cv.rect(ix0, iy0, ix1, iy1, R["teal"][2])
        cv.hline(ix0, ix1, iy0 + 2, R["teal"][4])
        mx = (ix0 + ix1) // 2
        # Head & shoulders silhouette
        cv.rect(mx - 1, iy0 + 1, mx, iy0 + 2, R["ink"][0])
        cv.rect(mx - 2, iy0 + 3, mx + 1, iy1, R["ink"][0])
        cv.hline(ix0, ix1, iy0 + 1, R["kuro"][1])

    elif mode == "frosted":
        # Winter snow-frosted dead window
        cv.rect(ix0, iy0, ix1, iy1, R["tile"][1])
        cv.hline(ix0, ix1, iy1, R["coolwhite"][4])
        cv.set(ix0, iy1 - 1, R["coolwhite"][3])
        cv.set(ix1, iy1 - 1, R["white"][5])
        cv.set(ix0 + 1, iy0 + 2, R["tile"][4])
        cv.hline(ix0, ix1, iy0 + 1, R["steel"][3])


def draw_bifold_door(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    body_ramp: str,
    body_idx: int,
    *,
    rusted: bool = False,
) -> None:
    """Classic Showa 4-leaf / bi-fold passenger door with twin vertical narrow glass slits."""
    border = R["cha"][1] if rusted else R["kuro"][1]
    seam = R["cha"][0] if rusted else R["kuro"][0]
    panel = R[body_ramp][body_idx]
    cv.box(x0, y0, x1, y1, border)
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, panel)
    mx = (x0 + x1) // 2
    cv.vline(mx, y0 + 1, y1 - 1, seam)
    # Twin vertical glass windows in upper half + lower step peep-glass
    gy1 = y0 + 7
    for gx in (x0 + 2, mx + 1):
        if gx < x1 - 1:
            gc1 = R["ink"][0] if rusted else R["glass"][2]
            gc2 = R["glass"][2] if rusted else R["glass"][4]
            cv.vline(gx, y0 + 2, gy1, gc1)
            cv.set(gx, y0 + 3, gc2)
            if gx + 1 < mx or (gx > mx and gx + 1 < x1):
                cv.vline(gx + 1, y0 + 2, gy1, gc1)
    # Step recess line at bottom
    cv.hline(x0 + 1, x1 - 1, y1 - 2, R["kuro"][2] if not rusted else R["cha"][2])


def draw_showa_side_shell(
    cv: Canvas,
    *,
    facing: str,  # "right" or "left"
    roof_ramp: str = "cream",
    upper_ramp: str = "cream",
    lower_ramp: str = "green",
    stripe_c: tuple[int, int, int, int] | None = None,
    rusted: bool = False,
    dark_mode: bool = False,
) -> None:
    """
    Build a crisp Form-Class A 3/4 orthographic 96x32 Showa bus shell:
      - y=2..9 (8px deep!): 3/4 rounded roof top plane with longitudinal ribs & crown highlight
      - y=10: 1px roof drip-rail overhang shadow
      - y=11..18: window cabin band & angled front windshield + destination roll
      - y=19..26: lower two-tone skirt, molding belt, bumpers & lights
    """
    xL, xR = 4, 91
    outline = R["ink"][0] if dark_mode else (R["cha"][0] if rusted else R["kuro"][1])

    # 1. 3/4 Roof Plane (y=2..9, 8px deep!)
    r_len = len(R[roof_ramp]) - 1
    r_far = R[roof_ramp][min(r_len, 1 if dark_mode else (2 if rusted else 3))]
    r_mid = R[roof_ramp][min(r_len, 2 if dark_mode else (3 if rusted else 5))]
    r_near = R[roof_ramp][min(r_len, 3 if dark_mode else (4 if rusted else 6))]
    r_edge = R[roof_ramp][min(r_len, 4 if dark_mode else (5 if rusted else 6))]

    cv.hline(xL + 4, xR - 4, 2, outline)
    cv.hline(xL + 2, xR - 2, 3, r_far)
    cv.set(xL + 2, 3, outline)
    cv.set(xR - 2, 3, outline)
    for ry in range(4, 8):
        cv.hline(xL + 1, xR - 1, ry, r_mid)
        cv.set(xL + 1, ry, outline)
        cv.set(xR - 1, ry, outline)
    # Longitudinal roof ribs
    rib_c = R[roof_ramp][1 if dark_mode else (2 if rusted else 4)]
    cv.hline(xL + 5, xR - 5, 5, rib_c)
    cv.hline(xL + 5, xR - 5, 7, r_near)
    # Bright front/near crown edge + 1px drip-rail shadow (Class A contract!)
    cv.hline(xL + 1, xR - 1, 8, r_near)
    cv.hline(xL + 1, xR - 1, 9, r_edge)
    cv.set(xL, 9, outline)
    cv.set(xR, 9, outline)
    drip_c = R[lower_ramp][0 if dark_mode else 1]
    cv.hline(xL, xR, 10, drip_c)

    # 2. Upper Cabin Wall (y=11..18)
    u_main = R[upper_ramp][1 if dark_mode else (3 if rusted else 5)]
    u_shade = R[upper_ramp][0 if dark_mode else (2 if rusted else 4)]
    for y in range(11, 19):
        # Slight rounded Showa windshield rake on front end (2px taper over cabin height)
        if facing == "right":
            rx = xR - (1 if y <= 12 else 0)
            lx = xL
        else:
            lx = xL + (1 if y <= 12 else 0)
            rx = xR
        cv.hline(lx, rx, y, u_main if y < 17 else u_shade)
        cv.set(lx, y, outline)
        cv.set(rx, y, outline)

    # 3. Lower Skirt Wall (y=19..26)
    belt_c = stripe_c or R[lower_ramp][2 if dark_mode else 3]
    l_hi = R[lower_ramp][2 if dark_mode else (3 if rusted else 4)]
    l_main = R[lower_ramp][1 if dark_mode else (2 if rusted else 3)]
    l_dark = R[lower_ramp][0 if dark_mode else 1]

    cv.hline(xL, xR, 19, belt_c)
    cv.hline(xL, xR, 20, R["steel"][4] if not (rusted or dark_mode) else R["cha"][3])
    for y in range(21, 27):
        col = l_hi if y == 21 else (l_main if y <= 24 else l_dark)
        cv.hline(xL, xR, y, col)
        cv.set(xL, y, outline)
        cv.set(xR, y, outline)
    # Undercarriage shadow bar
    cv.hline(xL + 2, xR - 2, 27, R["kuro"][0])

    # 4. Angled Front Windshield, Destination Roll & Rear Corner Glass + Bumpers/Lights
    if facing == "right":
        # Front wrap-around windshield at x=84..90
        w_glass = R["ink"][0] if (rusted or dark_mode) else R["glass"][2]
        cv.rect(84, 12, 90, 18, w_glass)
        if not rusted and not dark_mode:
            cv.vline(86, 13, 17, R["glass"][5])
            cv.vline(88, 13, 17, R["glass"][4])
            # Side mirror arm
            cv.hline(91, 93, 14, R["kuro"][1])
            cv.vline(93, 14, 17, R["steel"][4])
        else:
            # Dusty cracked corner shard glint on rusted windshield
            cv.set(85, 13, R["glass"][2])
            cv.set(86, 14, R["glass"][3])
            cv.set(89, 17, R["glass"][2])
            cv.hline(91, 92, 15, R["cha"][1])
        # Front destination roll brow
        dest_c = R["orange"][4] if not (rusted or dark_mode) else R["cha"][2]
        cv.hline(84, 89, 11, dest_c)
        # Headlamp + amber blinker + protruding bumper
        hl_c = R["yellow"][5] if not rusted else R["steel"][2]
        cv.rect(89, 21, 91, 23, hl_c)
        cv.set(88, 23, R["orange"][4] if not rusted else R["cha"][3])
        bmp_c = R["steel"][5] if not rusted else R["cha"][2]
        cv.rect(89, 24, 93, 26, bmp_c)
        cv.hline(89, 93, 26, R["steel"][2] if not rusted else R["cha"][0])
        # Rear corner window + tail lamp + rear bumper + engine louvers
        cv.rect(5, 12, 8, 17, w_glass)
        if rusted:
            cv.set(6, 13, R["glass"][2])
        cv.rect(4, 21, 5, 23, R["red"][3 if not rusted else 1])
        cv.rect(2, 25, 6, 26, bmp_c)
        for ly in (21, 23, 25):
            cv.hline(8, 13, ly, R["kuro"][1] if not rusted else R["cha"][1])
    else:
        # Facing LEFT: Front wrap-around windshield at x=5..11
        w_glass = R["ink"][0] if (rusted or dark_mode) else R["glass"][2]
        cv.rect(5, 12, 11, 18, w_glass)
        if not rusted and not dark_mode:
            cv.vline(7, 13, 17, R["glass"][5])
            cv.vline(9, 13, 17, R["glass"][4])
            cv.hline(2, 4, 14, R["kuro"][1])
            cv.vline(2, 14, 17, R["steel"][4])
        else:
            cv.set(7, 13, R["glass"][2])
            cv.set(8, 14, R["teal"][2])
            cv.hline(3, 4, 15, R["kuro"][2])
        dest_c = R["orange"][4] if not (rusted or dark_mode) else R["kuro"][2]
        cv.hline(6, 11, 11, dest_c)
        hl_c = R["yellow"][5] if not rusted else R["glass"][3]
        cv.rect(4, 21, 6, 23, hl_c)
        cv.set(7, 23, R["orange"][4] if not rusted else R["cha"][3])
        bmp_c = R["steel"][5] if not rusted else R["cha"][2]
        cv.rect(2, 24, 6, 26, bmp_c)
        cv.hline(2, 6, 26, R["steel"][2] if not rusted else R["cha"][0])
        # Rear right corner window + tail lamp + engine louvers
        cv.rect(87, 12, 90, 17, w_glass)
        if rusted:
            cv.set(88, 13, R["glass"][2])
        cv.rect(90, 21, 91, 23, R["red"][3 if not rusted else 2])
        cv.rect(89, 25, 93, 26, bmp_c)
        for ly in (21, 23, 25):
            cv.hline(82, 87, ly, R["kuro"][1] if not rusted else R["cha"][1])


def draw_roof_vent_pod(cv: Canvas, x0: int, y0: int, w: int = 8, rusted: bool = False) -> None:
    """Raised 3/4 Showa rounded roof ventilator hatch with bottom-right cast shadow."""
    top_c = R["cha"][3] if rusted else R["steel"][5]
    hi_c = R["cha"][4] if rusted else R["coolwhite"][5]
    face_c = R["cha"][2] if rusted else R["steel"][3]
    sh_c = R["cha"][1] if rusted else R["kuro"][2]
    cv.rect(x0, y0, x0 + w - 1, y0 + 2, top_c)
    cv.hline(x0 + 1, x0 + w - 2, y0, hi_c)
    cv.hline(x0, x0 + w - 1, y0 + 2, face_c)
    cv.hline(x0 + 1, x0 + w, y0 + 3, sh_c)
    cv.vline(x0 + w, y0 + 1, y0 + 3, sh_c)


def apply_rust_streaks(cv: Canvas, points: list[tuple[int, int, int]]) -> None:
    """Organic rust scabs & vertical rain-drip oxidation streaks (x, y, length)."""
    for rx, ry, ln in points:
        cv.set(rx, ry, R["cha"][2])
        if cv.get(rx + 1, ry)[3] == 255:
            cv.set(rx + 1, ry, R["rooftile"][3])
        for dy in range(1, ln + 1):
            if cv.get(rx, ry + dy)[3] == 255:
                cv.set(rx, ry + dy, R["cha"][3 if dy == 1 else 4])


def draw_weed_tufts(cv: Canvas, spans: list[tuple[int, int]], y_ground: int = 30, flowers: str = "dandelion") -> None:
    """Clustered pixel-art roadside weeds/grass blades around sunken tires."""
    for x0, x1 in spans:
        for x in range(x0, x1 + 1):
            h = 2 + ((x * 7 + 3) % 4)
            for dy in range(h):
                yy = y_ground - dy
                c = R["foliage"][1] if dy == 0 else (R["lawn"][2 + (x % 3)] if dy < h - 1 else R["foliage"][5])
                cv.set(x, yy, c)
            if flowers == "dandelion" and (x % 6 == 1):
                cv.set(x, y_ground - h, R["yellow"][5])
            elif flowers == "white" and (x % 7 == 2):
                cv.set(x, y_ground - h, R["white"][6])


# ---------------------------------------------------------------------------
# 1. jp-j02-bus-rust-ivy-s (6x2 = 96x32, bus-side)
# ---------------------------------------------------------------------------
def gen_bus_rust_ivy_s() -> None:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 91, 29)
    draw_showa_side_shell(
        cv,
        facing="right",
        roof_ramp="cream",
        upper_ramp="cream",
        lower_ramp="teal",
        stripe_c=R["midori"][3],
        rusted=True,
    )
    # Rusted roof vents
    draw_roof_vent_pod(cv, 20, 4, 8, rusted=True)
    draw_roof_vent_pod(cv, 54, 4, 8, rusted=True)

    # Cracked windows & rusted folding doors
    draw_window_pane(cv, 11, 12, 20, 18, mode="cracked", frame_c=R["cha"][2])
    draw_window_pane(cv, 23, 12, 32, 18, mode="cracked", frame_c=R["cha"][2])
    draw_bifold_door(cv, 35, 12, 43, 25, "teal", 2, rusted=True)
    draw_window_pane(cv, 46, 12, 56, 18, mode="cracked", frame_c=R["cha"][2])
    draw_window_pane(cv, 59, 12, 69, 18, mode="cracked", frame_c=R["cha"][2])
    draw_bifold_door(cv, 72, 12, 81, 25, "teal", 2, rusted=True)

    # Heavy rust corrosion patches & drips
    apply_rust_streaks(
        cv,
        [
            (12, 9, 4), (21, 18, 5), (32, 18, 4), (48, 8, 4),
            (57, 18, 5), (68, 9, 3), (70, 19, 4), (83, 18, 5),
            (15, 22, 3), (50, 21, 4), (63, 22, 3),
        ],
    )
    # Sunken flat tires
    draw_wheel_flat_rusted(cv, 23, 26)
    draw_wheel_flat_rusted(cv, 67, 26)

    # Lush multi-layered creeping ivy vines cascading across roof, rear & mid windows!
    ivy_blobs = [
        # Roof mat (left & center)
        (10, 3, 28, 9),
        (32, 2, 47, 8),
        # Hanging vine curtains down windows & rear corner
        (7, 8, 15, 21),
        (25, 8, 31, 17),
        (38, 7, 45, 16),
        (46, 5, 52, 13),
    ]
    for bx0, by0, bx1, by1 in ivy_blobs:
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                # Organic clustered leaf silhouette (not rectangular!)
                edge_dist = min(x - bx0, bx1 - x, y - by0, by1 - y)
                hval = (x * 13 + y * 29) % 11
                if edge_dist == 0 and hval > 5:
                    continue
                if y == by1 and hval > 3:
                    cv.set(x, y + 1, R["foliage"][2])  # trailing vine tendril
                tone = 5 if (y <= by0 + 1 and hval < 5) else (4 if hval < 4 else (3 if hval < 8 else 1))
                cv.set(x, y, R["foliage"][tone])
    # Vine runners reaching toward right roof & lower skirt
    for vx, vy in [(53, 6), (54, 7), (55, 7), (56, 8), (16, 22), (17, 23), (31, 18), (32, 19)]:
        cv.set(vx, vy, R["foliage"][3])
        cv.set(vx + 1, vy, R["moss"][3])

    # Wild weeds & yellow dandelions around wheels & bumper
    draw_weed_tufts(cv, [(4, 15), (18, 30), (59, 75), (84, 92)], y_ground=30, flowers="dandelion")
    cv.save("jp-j02-bus-rust-ivy-s")


# ---------------------------------------------------------------------------
# 2. jp-j02-bus-rust-shed-s (6x2 = 96x32, bus-side)
# ---------------------------------------------------------------------------
def gen_bus_rust_shed_s() -> None:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 91, 29)
    draw_showa_side_shell(
        cv,
        facing="right",
        roof_ramp="cream",
        upper_ramp="cream",
        lower_ramp="orange",
        stripe_c=R["rooftile"][3],
        rusted=True,
    )
    # Patched galvanized corrugated tin & blue waterproof tarp lashed over center-left roof!
    cv.rect(14, 3, 33, 8, R["steel"][3])
    for rx in range(15, 33, 2):
        cv.vline(rx, 3, 8, R["steel"][5])
    # Folded bright blue waterproof farm tarp draped over roof center (x=34..58, y=2..10)
    cv.rect(34, 2, 58, 9, R["blue"][3])
    cv.hline(35, 57, 3, R["blue"][5])
    cv.hline(34, 58, 8, R["blue"][4])
    cv.hline(35, 57, 10, R["blue"][1])  # tarp overhang shadow
    for rx in (38, 46, 54):
        cv.vline(rx, 2, 10, R["straw"][4])  # straw tie-down ropes!

    # Boarded storage windows (left & right)
    draw_window_pane(cv, 10, 12, 20, 18, mode="boarded", frame_c=R["cha"][2])
    draw_window_pane(cv, 23, 12, 33, 18, mode="boarded", frame_c=R["cha"][2])
    draw_window_pane(cv, 60, 12, 70, 18, mode="cracked", frame_c=R["cha"][2])
    draw_bifold_door(cv, 73, 12, 81, 25, "orange", 2, rusted=True)

    # WIDE-OPEN repurposed cargo doorway (x=36..57, y=11..26) revealing farm storage!
    cv.rect(36, 11, 57, 26, R["wood"][0])  # deep dark shed interior
    cv.box(36, 11, 57, 26, R["cha"][1])
    # Slid-back metal door panel on left edge (x=35..37)
    cv.rect(35, 11, 37, 26, R["orange"][2])
    cv.vline(37, 11, 26, R["cha"][4])
    # Stacked brown/cream fertilizer sacks ('肥料') inside doorway!
    for sy, c_top, c_mid, c_band in [
        (23, R["straw"][4], R["earth"][3], R["red"][3]),
        (20, R["cream"][4], R["straw"][3], R["green"][3]),
        (17, R["straw"][5], R["earth"][4], R["blue"][3]),
    ]:
        cv.rect(39, sy, 47, sy + 2, c_mid)
        cv.hline(40, 46, sy, c_top)
        cv.hline(41, 45, sy + 1, c_band)
    # Wooden harvest crate & rolled blue tarp inside right half of doorway
    cv.rect(49, 19, 55, 25, R["cedar"][3])
    cv.box(49, 19, 55, 25, R["wood"][2])
    cv.hline(50, 54, 21, R["wood"][1])
    cv.hline(50, 54, 23, R["wood"][1])
    # Leaning farm hoe/shovel handle & diagonal wooden prop stick
    for k in range(10):
        cv.set(49 + (k // 3), 13 + k, R["cedar"][5])
    cv.rect(48, 12, 50, 13, R["steel"][4])  # shovel blade

    # Wheels removed — resting on concrete cinderblocks + paddy grass!
    draw_wheel_flat_rusted(cv, 22, 26, missing=True)
    draw_wheel_flat_rusted(cv, 67, 26, missing=True)
    # Extra blue plastic harvest crate stacked outside front bumper (x=86..93, y=24..30)
    cv.rect(86, 24, 93, 29, R["blue"][3])
    cv.hline(86, 93, 24, R["blue"][5])
    cv.box(86, 25, 93, 29, R["blue"][1])

    apply_rust_streaks(cv, [(12, 19, 5), (26, 19, 4), (62, 18, 5), (71, 9, 4)])
    draw_weed_tufts(cv, [(5, 16), (29, 36), (56, 62)], y_ground=30, flowers="white")
    cv.save("jp-j02-bus-rust-shed-s")


# ---------------------------------------------------------------------------
# 3. jp-j02-bus-rust-base-s (6x2 = 96x32, bus-side)
# ---------------------------------------------------------------------------
def gen_bus_rust_base_s() -> None:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 91, 29)
    draw_showa_side_shell(
        cv,
        facing="right",
        roof_ramp="cream",
        upper_ramp="cream",
        lower_ramp="tile",
        stripe_c=R["blue"][3],
        rusted=True,
    )
    # Kids' rooftop lookout mat (wooden planks) + tiny red secret-base pennant flag (y=0..8)!
    cv.rect(28, 3, 46, 8, R["cedar"][3])
    for py in (4, 6):
        cv.hline(29, 45, py, R["wood"][2])
    cv.box(28, 3, 46, 8, R["wood"][1])
    # Flag stick & fluttering red pennant at x=45, y=0..5
    cv.vline(45, 0, 6, R["wood"][2])
    cv.hline(46, 50, 0, R["red"][4])
    cv.hline(46, 49, 1, R["red"][3])
    cv.hline(46, 47, 2, R["yellow"][4])
    draw_roof_vent_pod(cv, 60, 4, 7, rusted=True)

    # Hand-painted kids' yellow & crimson adventure stripes/star along rusty blue lower flank!
    cv.hline(14, 49, 22, R["yellow"][4])
    cv.hline(16, 47, 23, R["red"][3])
    # Hand-painted yellow star emblem at x=30..32, y=21..24
    cv.set(31, 21, R["yellow"][5])
    cv.hline(30, 32, 22, R["yellow"][5])
    cv.set(31, 23, R["yellow"][4])

    # Warm golden lantern light glowing inside the secret-base windows!
    draw_window_pane(cv, 11, 12, 21, 18, mode="warm_glow", frame_c=R["cha"][2])
    draw_window_pane(cv, 24, 12, 35, 18, mode="warm_glow", frame_c=R["cha"][2])
    draw_window_pane(cv, 38, 12, 49, 18, mode="warm_glow", frame_c=R["cha"][2])
    draw_window_pane(cv, 63, 12, 72, 18, mode="cracked", frame_c=R["cha"][2])
    draw_bifold_door(cv, 74, 12, 81, 25, "tile", 3, rusted=True)

    # Open kids' entry doorway at x=52..60 with warm lantern interior + inverted crate step!
    cv.rect(52, 12, 60, 25, R["wood"][1])
    cv.rect(53, 13, 59, 21, R["orange"][3])
    cv.rect(54, 14, 58, 18, R["yellow"][4])
    cv.set(56, 15, R["cream"][6])  # hanging lantern core!
    cv.box(52, 12, 60, 25, R["cha"][1])
    # Wooden/yellow milk-crate step placed right outside open door (x=52..60, y=26..30)
    cv.rect(52, 26, 60, 27, R["yellow"][4])
    cv.rect(52, 28, 60, 30, R["yellow"][2])
    cv.vline(54, 28, 30, R["yellow"][1])
    cv.vline(58, 28, 30, R["yellow"][1])

    # Flat sunken tires
    draw_wheel_flat_rusted(cv, 22, 26)
    draw_wheel_flat_rusted(cv, 68, 26)

    # Kid's parked sky-blue bicycle leaning against rear left corner (x=4..16, y=22..30)
    for wx in (6, 14):
        for dx, dy in [(-1, -2), (0, -2), (1, -2), (-2, -1), (2, -1), (-2, 0), (2, 0), (-1, 1), (0, 1), (1, 1)]:
            cv.set(wx + dx, 28 + dy, R["kuro"][1])
        cv.set(wx, 28 - 1, R["steel"][5])
    cv.hline(7, 13, 26, R["blue"][4])
    cv.set(9, 25, R["blue"][5])
    cv.set(11, 25, R["blue"][4])
    cv.set(13, 24, R["steel"][5])  # handlebars
    cv.set(8, 24, R["wood"][2])  # saddle

    apply_rust_streaks(cv, [(22, 9, 3), (36, 18, 4), (62, 9, 4), (82, 19, 4)])
    draw_weed_tufts(cv, [(17, 20), (46, 51), (74, 86)], y_ground=30, flowers="dandelion")
    cv.save("jp-j02-bus-rust-base-s")


# ---------------------------------------------------------------------------
# 4. jp-j02-bus-rust-horror-s (6x2 = 96x32, bus-side, FACING LEFT)
# ---------------------------------------------------------------------------
def gen_bus_rust_horror_s() -> None:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 91, 29, dark_night=True)
    draw_showa_side_shell(
        cv,
        facing="left",
        roof_ramp="kawara",
        upper_ramp="stone",
        lower_ramp="maple",
        stripe_c=R["cha"][1],
        rusted=True,
        dark_mode=True,
    )
    # Corroded dark roof vents & dark moss/blood-rust stains on roof
    draw_roof_vent_pod(cv, 28, 4, 8, rusted=True)
    draw_roof_vent_pod(cv, 62, 4, 8, rusted=True)
    cv.rect(40, 4, 52, 7, R["cha"][1])
    cv.hline(42, 50, 5, R["maple"][1])

    # Eerie pale cyan-green glowing windows + dark silhouette watching from middle window!
    draw_bifold_door(cv, 14, 12, 22, 25, "maple", 1, rusted=True)
    draw_window_pane(cv, 25, 12, 35, 18, mode="horror_glow", frame_c=R["ink"][1])
    draw_window_pane(cv, 38, 12, 49, 18, mode="horror_figure", frame_c=R["ink"][1])
    draw_window_pane(cv, 52, 12, 62, 18, mode="horror_glow", frame_c=R["ink"][1])
    draw_bifold_door(cv, 65, 12, 73, 25, "maple", 1, rusted=True)
    draw_window_pane(cv, 76, 12, 85, 18, mode="cracked", frame_c=R["ink"][1])

    # Eerie glowing front destination roll & faint ghostly cyan headlamp on LEFT nose
    cv.hline(6, 11, 11, R["teal"][4])
    cv.rect(4, 21, 6, 23, R["teal"][5])
    cv.set(3, 22, R["teal"][3])

    # Flickering amber-crimson hazard tail light at RIGHT rear (x=88..93, y=20..24)!
    cv.rect(89, 20, 92, 23, R["red"][4])
    cv.rect(90, 21, 91, 22, R["yellow"][5])
    for gx, gy in [(88, 21), (88, 22), (93, 21), (93, 22), (90, 19), (91, 24)]:
        cv.set(gx, gy, R["orange"][4])

    # Dark heavy rust drips
    for rx, ry, ln in [(24, 9, 5), (36, 18, 6), (50, 18, 6), (63, 9, 5), (75, 18, 6), (86, 18, 5)]:
        for dy in range(ln):
            cv.set(rx, ry + dy, R["maple"][0 if dy > 2 else 2])

    # Flat sunken tires
    draw_wheel_flat_rusted(cv, 28, 26)
    draw_wheel_flat_rusted(cv, 73, 26)

    # Vivid crimson spider lilies (Higanbana / 彼岸花) blooming around wheels & dark grass!
    lily_xs = [8, 11, 21, 24, 33, 36, 66, 69, 78, 81, 88]
    for lx in lily_xs:
        stem_h = 2 + (lx % 3)
        for sy in range(stem_h):
            cv.set(lx, 30 - sy, R["foliage"][0 if sy == 0 else 1])
        fy = 30 - stem_h
        # Spider-lily flared crimson petals
        cv.set(lx, fy, R["red"][4])
        cv.set(lx - 1, fy, R["red"][3])
        cv.set(lx + 1, fy, R["red"][3])
        cv.set(lx, fy - 1, R["red"][5])
        if lx % 2 == 0:
            cv.set(lx - 1, fy - 1, R["maple"][4])
        else:
            cv.set(lx + 1, fy - 1, R["maple"][4])
    cv.save("jp-j02-bus-rust-horror-s")


# ---------------------------------------------------------------------------
# 5. jp-j02-bus-rust-front-n (2x4 = 32x64, bus-nose)
# ---------------------------------------------------------------------------
def gen_bus_rust_front_n() -> None:
    cv = Canvas(32, 64)
    xL, xR = 4, 26  # 23px crisp straight vertical sides; right shadow at x=27..28
    out = R["cha"][0]

    # Right-side & bottom ground cast shadow
    cv.vline(27, 8, 61, R["kuro"][0])
    cv.vline(28, 11, 60, R["asphalt"][1])
    cv.hline(6, 27, 62, R["kuro"][0])

    # 1. Long 3/4 Rusted & Mossy Roof Top Plane (y=2..38)
    cv.hline(xL + 3, xR - 3, 2, out)
    cv.hline(xL + 1, xR - 1, 3, R["cream"][2])
    cv.set(xL + 1, 3, out)
    cv.set(xR - 1, 3, out)
    for y in range(4, 39):
        for x in range(xL, xR + 1):
            if x in (xL, xR):
                cv.set(x, y, out)
            elif x == xL + 1:
                cv.set(x, y, R["teal"][2])  # left roof gutter trim
            elif x == xR - 1:
                cv.set(x, y, R["teal"][1])  # right roof gutter trim
            else:
                # Weathered cream roof slab with subtle crown
                c = R["cream"][4] if 8 <= x <= 18 else R["cream"][3]
                cv.set(x, y, c)
    # Transverse roof panel seams
    for sy in (11, 20, 29, 36):
        cv.hline(xL + 2, xR - 2, sy, R["cha"][2])

    # Two corroded Showa roof ventilator pods (y=12..17 and y=23..28)
    for vy in (12, 23):
        cv.rect(9, vy, 21, vy + 4, R["cha"][3])
        cv.hline(10, 20, vy, R["cream"][4])
        cv.rect(11, vy + 1, 14, vy + 3, R["ink"][0])  # dark rusted vent grate
        cv.rect(16, vy + 1, 19, vy + 3, R["cha"][1])
        cv.hline(10, 22, vy + 5, R["cha"][1])

    # Creeping green moss & flaky rust scabs across roof
    moss_patches = [(6, 5, 12, 10), (16, 17, 23, 22), (7, 29, 14, 35)]
    for mx0, my0, mx1, my1 in moss_patches:
        for y in range(my0, my1 + 1):
            for x in range(mx0, mx1 + 1):
                if ((x * 11 + y * 17) % 7) < 5:
                    cv.set(x, y, R["moss"][2 + ((x + y) % 3)])
    for rx, ry in [(18, 7), (19, 8), (8, 16), (9, 17), (20, 32), (21, 33), (15, 34)]:
        cv.set(rx, ry, R["rooftile"][2])
        cv.set(rx, ry + 1, R["cha"][3])

    # 2. Front Roof Brow & Faded Destination Roll (y=39..43)
    cv.hline(xL + 1, xR - 1, 39, R["cream"][4])
    cv.hline(xL, xR, 40, R["cha"][1])
    cv.rect(xL, 41, xR, 43, R["teal"][2])
    cv.set(xL, 41, out)
    cv.set(xR, 41, out)
    # Cracked dark destination board
    cv.rect(8, 41, 22, 43, R["ink"][0])
    cv.hline(10, 16, 42, R["cream"][2])  # faded illegible kanji trace
    cv.set(6, 41, R["orange"][2])
    cv.set(24, 41, R["cha"][2])

    # 3. Cracked Twin Rounded Showa Windshield + Drooping Side Mirrors (y=44..51)
    cv.rect(xL, 44, xR, 51, R["cream"][3])
    cv.vline(xL, 44, 51, out)
    cv.vline(xR, 44, 51, out)
    # Left pane: spiderweb cracked glass; Right pane: dark murky cavity
    cv.rect(6, 44, 14, 51, R["glass"][1])
    cv.rect(16, 44, 24, 51, R["ink"][0])
    cv.vline(15, 44, 51, R["cha"][2])  # center divider bar
    # Asymmetric jagged impact fracture on left windshield + murky shard glint on right
    for cx, cy in [(9, 48), (8, 47), (7, 45), (10, 47), (12, 46), (13, 45), (9, 49), (8, 50), (11, 49)]:
        cv.set(cx, cy, R["coolwhite"][4])
    cv.set(9, 48, R["white"][6])
    cv.set(18, 46, R["glass"][2])
    cv.set(19, 45, R["glass"][3])
    cv.hline(18, 22, 50, R["cha"][2])  # broken wiper
    # Bent rusted side mirrors (left drooping at y=46..50, right broken stub)
    cv.hline(2, 3, 46, R["cha"][1])
    cv.rect(1, 47, 2, 50, R["cha"][2])
    cv.hline(27, 28, 45, R["cha"][1])
    cv.set(29, 46, R["cha"][2])

    # 4. Rusted Front Nose, Hollow Headlamp, Grille & Sunken Bumper (y=52..61)
    cv.hline(xL + 1, xR - 1, 52, R["cream"][4])
    for y in range(53, 59):
        cv.hline(xL, xR, y, R["teal"][2 if y < 56 else 1])
        cv.set(xL, y, out)
        cv.set(xR, y, out)
    # Rust patches on nose
    cv.rect(10, 53, 14, 55, R["cha"][3])
    cv.rect(19, 54, 22, 56, R["rooftile"][2])
    # Left headlamp: cracked cloudy lens; Right headlamp: hollow dark socket!
    cv.rect(6, 55, 8, 57, R["steel"][3])
    cv.set(7, 56, R["coolwhite"][4])
    cv.rect(22, 55, 24, 57, R["ink"][0])
    cv.set(22, 55, R["cha"][2])
    # Rusted grille slats & tilted faded plate
    cv.hline(11, 19, 55, R["ink"][0])
    cv.hline(11, 19, 57, R["ink"][0])
    cv.rect(13, 58, 17, 60, R["cream"][2])
    cv.set(15, 59, R["green"][1])

    # Slightly sagging rusted bumper (left sunken flat tire!)
    cv.hline(4, 15, 60, R["cha"][2])
    cv.hline(16, 26, 59, R["cha"][3])
    cv.hline(16, 26, 60, R["cha"][1])
    # Left sunken wheel vs right tire
    cv.rect(5, 61, 9, 62, R["kuro"][0])
    cv.rect(21, 60, 25, 62, R["kuro"][1])

    # Overgrown grass & weeds sprouting over the rusted bumper (y=58..63)
    draw_weed_tufts(cv, [(3, 12), (18, 27)], y_ground=62, flowers="dandelion")
    cv.save("jp-j02-bus-rust-front-n")


# ---------------------------------------------------------------------------
# 6. jp-j02-bus-rust-snow-s (6x2 = 96x32, bus-side — Showa Bonnet Bus in Snow!)
# ---------------------------------------------------------------------------
def gen_bus_rust_snow_s() -> None:
    """Melancholic winter rural Japan abandoned rusted Showa bonnet bus blanketed in thick white snow."""
    cv = Canvas(96, 32)
    xL, xC = 4, 75  # Cabin x=4..75, protruding vintage Showa bonnet hood x=76..90!
    out = R["cha"][0]

    # Winter blue-grey snow shadow along ground
    cv.hline(5, 93, 30, R["coolwhite"][1])
    cv.hline(4, 92, 29, R["coolwhite"][2])

    # 1. Rusted Cabin Lower Body (weathered crimson-rust & faded cream)
    for y in range(11, 19):
        cv.hline(xL, xC, y, R["cream"][3])
        cv.set(xL, y, out)
        cv.set(xC, y, out)
    for y in range(19, 27):
        cv.hline(xL, xC, y, R["aka"][3 if y <= 21 else 2])
        cv.set(xL, y, out)
        cv.set(xC, y, out)
    # Angled cabin windshield at x=72..75
    cv.rect(72, 12, 75, 18, R["tile"][1])
    cv.vline(74, 13, 17, R["coolwhite"][4])

    # Protruding vintage Showa rounded engine bonnet hood (x=76..90, y=17..26)!
    cv.rect(76, 18, 90, 26, R["aka"][2])
    cv.box(76, 18, 90, 26, out)
    for lx in range(78, 86, 2):
        cv.vline(lx, 20, 23, R["cha"][1])  # rusted bonnet side engine louvers
    cv.rect(89, 20, 91, 22, R["tile"][3])  # frosted round headlamp
    cv.rect(89, 24, 92, 26, R["steel"][3])  # snow-dusted bumper

    # Frosted windows & rusted folding door
    draw_window_pane(cv, 10, 12, 20, 18, mode="frosted", frame_c=R["cha"][2])
    draw_window_pane(cv, 23, 12, 33, 18, mode="frosted", frame_c=R["cha"][2])
    draw_window_pane(cv, 36, 12, 46, 18, mode="frosted", frame_c=R["cha"][2])
    draw_window_pane(cv, 49, 12, 58, 18, mode="frosted", frame_c=R["cha"][2])
    draw_bifold_door(cv, 61, 12, 69, 25, "aka", 2, rusted=True)

    # Frosted snow ledges along every window sill (y=18..19)
    for sx0, sx1 in [(10, 20), (23, 33), (36, 46), (49, 58)]:
        cv.hline(sx0, sx1, 18, R["white"][6])
        cv.hline(sx0 + 1, sx1 - 1, 19, R["coolwhite"][3])

    # 2. Thick Crisp White Snow Blanket across entire 3/4 Roof (y=1..11) + Bonnet Hood (y=15..19)!
    cv.hline(xL + 4, xC - 3, 1, R["coolwhite"][2])
    cv.hline(xL + 2, xC - 1, 2, R["coolwhite"][4])
    for y in range(3, 9):
        cv.hline(xL + 1, xC, y, R["white"][6] if y <= 5 else R["white"][5])
        cv.set(xL, y, R["coolwhite"][2])
        cv.set(xC + 1, y, R["coolwhite"][2])
    # Soft 3D sculpted snow drift contours across the roof pillow
    cv.hline(10, 34, 6, R["coolwhite"][4])
    cv.hline(42, 68, 7, R["coolwhite"][4])
    cv.hline(14, 26, 4, R["coolwhite"][5])
    # Sculpted snow pillow contours & buried roof-vent bumps
    cv.rect(22, 2, 30, 4, R["white"][6])
    cv.hline(23, 30, 5, R["coolwhite"][3])
    cv.rect(50, 2, 58, 4, R["white"][6])
    cv.hline(51, 58, 5, R["coolwhite"][3])
    # Thick overhanging snow cornice + tiny icicles along roof drip-rail (y=9..12)
    cv.hline(xL, xC + 1, 9, R["white"][6])
    cv.hline(xL, xC + 1, 10, R["coolwhite"][4])
    for ix in (9, 15, 22, 29, 38, 45, 54, 63, 70):
        cv.set(ix, 11, R["coolwhite"][3])
        if ix in (15, 38, 63):
            cv.set(ix, 12, R["coolwhite"][5])  # icicle tip!
    # Thick snow drift blanket over the protruding bonnet hood (x=76..90, y=15..19)
    cv.hline(77, 88, 15, R["coolwhite"][3])
    cv.rect(76, 16, 90, 18, R["white"][6])
    cv.hline(76, 90, 19, R["coolwhite"][4])

    # Sunken wheels half-buried under deep sculpted white snowbanks (y=25..30)!
    draw_wheel_flat_rusted(cv, 21, 26)
    draw_wheel_flat_rusted(cv, 79, 26)
    apply_rust_streaks(cv, [(21, 20, 4), (35, 20, 4), (48, 20, 5), (71, 19, 4)])

    # Gently undulating natural snowbank mounds (3~5px wide swells, no 1px sawtooth)
    for x in range(3, 94):
        mound = (x // 4 + (x // 9)) % 3
        ty = 26 if mound == 0 else 27
        if 18 <= x <= 25 or 75 <= x <= 84:
            ty = 26  # drifted slightly higher against sunken wheels
        cv.set(x, ty, R["white"][6])
        for y in range(ty + 1, 30):
            cv.set(x, y, R["white"][5] if y == ty + 1 else R["coolwhite"][4])
    cv.save("jp-j02-bus-rust-snow-s")


# ---------------------------------------------------------------------------
# 7. jp-j02-bus-showa-grn-s (6x2 = 96x32, bus-side)
# ---------------------------------------------------------------------------
def gen_bus_showa_grn_s() -> None:
    """Active retro Showa cream-and-forest-green Japanese local route bus facing right."""
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 91, 29)
    draw_showa_side_shell(
        cv,
        facing="right",
        roof_ramp="cream",
        upper_ramp="cream",
        lower_ramp="foliage",
        stripe_c=R["green"][3],
        rusted=False,
    )
    # Crisp Showa rounded roof vent pods
    draw_roof_vent_pod(cv, 19, 4, 8)
    draw_roof_vent_pod(cv, 46, 4, 8)
    draw_roof_vent_pod(cv, 70, 4, 7)

    # Classic cream speed pinstripe across the deep forest-green skirt
    cv.hline(6, 88, 23, R["cream"][5])

    # Passenger windows, folding rear & front doors, and glowing amber side destination roll!
    draw_window_pane(cv, 10, 12, 20, 18, mode="clean", frame_c=R["steel"][3])
    draw_bifold_door(cv, 23, 12, 31, 25, "foliage", 2)
    # Side amber destination roll window ('ワンマン' / local route) next to door!
    cv.rect(33, 12, 38, 16, R["kuro"][1])
    cv.rect(34, 13, 37, 15, R["orange"][4])
    cv.set(35, 14, R["yellow"][5])
    cv.rect(33, 17, 38, 18, R["green"][3])  # green 'ワンマン' badge
    draw_window_pane(cv, 40, 12, 50, 18, mode="clean", frame_c=R["steel"][3])
    draw_window_pane(cv, 53, 12, 63, 18, mode="clean", frame_c=R["steel"][3])
    draw_window_pane(cv, 65, 12, 72, 18, mode="clean", frame_c=R["steel"][3])
    draw_bifold_door(cv, 74, 12, 82, 25, "foliage", 2)

    # Extra bright front amber destination roll at brow (x=84..89, y=11..12)
    cv.rect(84, 11, 89, 12, R["orange"][4])
    cv.hline(85, 88, 11, R["yellow"][5])

    # Clean round wheels with classic silver-green Showa hubs
    draw_wheel_clean(cv, 18, 26, radius=4, hub_ramp="steel")
    draw_wheel_clean(cv, 67, 26, radius=4, hub_ramp="steel")
    cv.save("jp-j02-bus-showa-grn-s")


# ---------------------------------------------------------------------------
# 8. jp-j02-bus-showa-red-s (6x2 = 96x32, bus-side, FACING LEFT)
# ---------------------------------------------------------------------------
def gen_bus_showa_red_s() -> None:
    """Classic active Japanese provincial cream-and-vermilion mountain route bus facing left."""
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 91, 29)
    draw_showa_side_shell(
        cv,
        facing="left",
        roof_ramp="kinari",
        upper_ramp="cream",
        lower_ramp="red",
        stripe_c=R["orange"][3],
        rusted=False,
    )
    # 3 vintage roof vent pods + front amber roof marker
    draw_roof_vent_pod(cv, 18, 4, 7)
    draw_roof_vent_pod(cv, 43, 4, 8)
    draw_roof_vent_pod(cv, 68, 4, 8)
    cv.set(8, 3, R["orange"][4])

    # Provincial Showa angled "swallow-wing" cream & chrome livery flash on vermilion skirt
    cv.hline(8, 89, 23, R["cream"][5])
    cv.hline(10, 26, 22, R["cream"][6])
    cv.hline(8, 90, 20, R["steel"][5])  # bright chrome rub-rail

    # Vintage twin headlamps on the 3/4 left nose + gleaming extended chrome bumper!
    cv.rect(4, 21, 7, 23, R["steel"][4])
    cv.set(4, 22, R["yellow"][5])
    cv.set(6, 22, R["white"][6])
    cv.rect(2, 24, 8, 26, R["steel"][6])
    cv.hline(2, 8, 26, R["steel"][3])

    # Left curb-side Japanese folding doors + clean mountain-route windows
    draw_bifold_door(cv, 13, 12, 21, 25, "red", 3)
    draw_window_pane(cv, 24, 12, 34, 18, mode="clean", frame_c=R["steel"][4])
    draw_window_pane(cv, 37, 12, 47, 18, mode="clean", frame_c=R["steel"][4])
    draw_window_pane(cv, 50, 12, 59, 18, mode="clean", frame_c=R["steel"][4])
    # Side route roll next to rear folding door
    cv.rect(61, 12, 65, 16, R["kuro"][1])
    cv.rect(62, 13, 64, 15, R["cream"][6])
    draw_bifold_door(cv, 67, 12, 75, 25, "red", 3)
    draw_window_pane(cv, 77, 12, 85, 18, mode="clean", frame_c=R["steel"][4])

    # Crisp wheels with red-center retro hubcaps
    draw_wheel_clean(cv, 28, 26, radius=4, hub_ramp="steel")
    cv.set(28, 26, R["red"][3])
    draw_wheel_clean(cv, 78, 26, radius=4, hub_ramp="steel")
    cv.set(78, 26, R["red"][3])
    cv.save("jp-j02-bus-showa-red-s")


# ---------------------------------------------------------------------------
# 9. jp-j02-bus-showa-front-n (2x4 = 32x64, bus-nose)
# ---------------------------------------------------------------------------
def gen_bus_showa_front_n() -> None:
    """Active retro cream-and-green Japanese local bus parked facing down (32x64)."""
    cv = Canvas(32, 64)
    xL, xR = 4, 26
    out = R["kuro"][1]

    # Right-side & bottom ground cast shadow
    cv.vline(27, 7, 61, R["kuro"][0])
    cv.vline(28, 10, 60, R["asphalt"][1])
    cv.hline(6, 27, 62, R["kuro"][0])

    # 1. Long Curved 3/4 Cream Roof Plane (y=2..38)
    cv.hline(xL + 3, xR - 3, 2, out)
    cv.hline(xL + 1, xR - 1, 3, R["cream"][4])
    cv.set(xL + 1, 3, out)
    cv.set(xR - 1, 3, out)
    for y in range(4, 39):
        for x in range(xL, xR + 1):
            if x in (xL, xR):
                cv.set(x, y, out)
            elif x == xL + 1:
                cv.set(x, y, R["foliage"][3])  # forest-green roof gutter
            elif x == xR - 1:
                cv.set(x, y, R["foliage"][2])
            elif x <= xL + 3:
                cv.set(x, y, R["cream"][6])  # top-left sunlit crown
            elif x >= xR - 3:
                cv.set(x, y, R["cream"][4])  # right slope shade
            else:
                cv.set(x, y, R["cream"][5])
    # Crisp roof panel seams
    for sy in (10, 20, 30, 36):
        cv.hline(xL + 2, xR - 2, sy, R["cream"][3])

    # Twin raised Showa roof ventilator pods (y=12..17 and y=23..28)
    for vy in (12, 23):
        cv.rect(9, vy, 21, vy + 4, R["coolwhite"][4])
        cv.hline(10, 20, vy, R["white"][6])
        cv.rect(11, vy + 1, 14, vy + 3, R["steel"][2])
        cv.rect(16, vy + 1, 19, vy + 3, R["steel"][2])
        cv.hline(9, 21, vy + 4, R["steel"][3])
        cv.hline(10, 22, vy + 5, R["cream"][2])
        cv.vline(22, vy + 1, vy + 5, R["cream"][2])

    # 2. Front Roof Brow, Marker Lights & Destination Board (y=39..43)
    cv.hline(xL + 1, xR - 1, 39, R["cream"][6])
    cv.hline(xL, xR, 40, R["foliage"][2])
    cv.rect(xL, 41, xR, 43, R["foliage"][3])
    cv.set(xL, 41, out)
    cv.set(xR, 41, out)
    # Amber destination board ('方向幕')
    cv.rect(8, 40, 22, 43, R["kuro"][1])
    cv.rect(9, 41, 21, 42, R["orange"][4])
    for kx in (11, 13, 15, 18, 19):
        cv.set(kx, 41, R["yellow"][5])
    # Corner marker lights
    cv.set(6, 41, R["green"][4])
    cv.set(24, 41, R["green"][4])

    # 3. Classic Twin Rounded Windshield + Wide Side Mirrors (y=44..51)
    cv.rect(xL, 44, xR, 51, R["cream"][5])
    cv.vline(xL, 44, 51, out)
    cv.vline(xR, 44, 51, out)
    cv.rect(6, 44, 14, 51, R["glass"][2])
    cv.rect(16, 44, 24, 51, R["glass"][1])
    cv.vline(15, 44, 51, R["cream"][4])  # center windshield pillar
    # Bright diagonal sky reflection streaks across both panes
    for k in range(6):
        cv.set(7 + k, 50 - k, R["glass"][5])
        if 8 + k <= 14:
            cv.set(8 + k, 50 - k, R["glass"][4])
        cv.set(17 + k, 50 - k, R["glass"][5])
    # Steering wheel hint & dual wipers
    cv.hline(19, 22, 49, R["kuro"][2])
    cv.hline(7, 12, 51, R["kuro"][1])
    cv.hline(17, 22, 51, R["kuro"][1])
    # Wide protruding Showa side mirrors (x=1..3 and x=27..29 at y=44..49)
    cv.hline(1, 3, 44, R["kuro"][1])
    cv.rect(1, 45, 2, 49, R["foliage"][2])
    cv.set(1, 46, R["steel"][5])
    cv.hline(27, 29, 44, R["kuro"][1])
    cv.rect(28, 45, 29, 49, R["foliage"][2])
    cv.set(29, 46, R["steel"][5])

    # 4. Front Nose Livery, Silver Wing Emblem, Round Headlamps & Chrome Bumper (y=52..61)
    cv.hline(xL + 1, xR - 1, 52, R["cream"][6])
    cv.hline(xL + 1, xR - 1, 53, R["cream"][5])
    for y in range(54, 59):
        cv.hline(xL, xR, y, R["foliage"][3 if y <= 56 else 2])
        cv.set(xL, y, out)
        cv.set(xR, y, out)
    # Classic silver wing emblem & center badge
    cv.hline(11, 19, 54, R["steel"][5])
    cv.set(15, 54, R["yellow"][4])
    # Twin round vintage headlamps + amber blinkers
    for hx in (6, 22):
        cv.rect(hx, 55, hx + 2, 57, R["steel"][5])
        cv.set(hx + 1, 56, R["white"][6])
    cv.set(9, 57, R["orange"][4])
    cv.set(21, 57, R["orange"][4])
    # Center grille slats & Japanese commercial green license plate ('緑ナンバー')
    cv.hline(11, 19, 56, R["kuro"][1])
    cv.rect(13, 58, 17, 60, R["foliage"][2])
    cv.set(14, 59, R["white"][6])
    cv.set(16, 59, R["white"][6])

    # Gleaming chrome front bumper & tires
    cv.hline(4, 26, 59, R["steel"][6])
    cv.hline(4, 26, 60, R["steel"][3])
    cv.rect(5, 60, 9, 62, R["kuro"][1])
    cv.rect(21, 60, 25, 62, R["kuro"][1])
    cv.save("jp-j02-bus-showa-front-n")


# ---------------------------------------------------------------------------
# 10. jp-j02-bus-rural-micro-s (5x2 = 80x32, truck-side)
# ---------------------------------------------------------------------------
def gen_bus_rural_micro_s() -> None:
    """Cute compact Japanese rural village shuttle microbus (5x2 = 80x32 px) facing right."""
    cv = Canvas(80, 32)
    xL, xR = 4, 75
    out = R["kuro"][1]

    draw_ground_shadow_side(cv, 4, 75, 29)

    # 1. 3/4 Pearl-White Roof Top Plane (y=3..9, 7px deep!) + Rooftop AC Pod
    cv.hline(xL + 3, xR - 5, 3, out)
    cv.hline(xL + 1, xR - 4, 4, R["coolwhite"][3])
    cv.set(xL + 1, 4, out)
    cv.set(xR - 4, 4, out)
    for y in range(5, 9):
        rx = xR - (3 if y == 5 else (2 if y <= 7 else 1))
        cv.hline(xL + 1, rx, y, R["white"][5] if y < 8 else R["white"][6])
        cv.set(xL, y, out)
        cv.set(rx, y, out)
    cv.hline(xL + 4, xR - 6, 6, R["coolwhite"][4])  # subtle roof rib
    cv.hline(xL, xR - 1, 9, R["white"][6])  # bright front roof edge
    cv.hline(xL, xR, 10, R["blue"][3])  # sky-blue roof trim / drip shadow

    # Sleek white rooftop AC unit pod (x=25..45, y=2..6)
    cv.rect(25, 2, 45, 5, R["white"][6])
    cv.hline(26, 44, 2, R["coolwhite"][4])
    cv.hline(25, 45, 5, R["coolwhite"][3])
    cv.hline(26, 46, 6, R["coolwhite"][2])
    cv.vline(30, 3, 4, R["steel"][3])
    cv.vline(41, 3, 4, R["steel"][3])

    # 2. Panoramic Cabin & Cute Raked Microbus Front Nose (y=11..18)
    for y in range(11, 19):
        rx = xR - (2 if y <= 12 else (1 if y <= 14 else 0))
        cv.hline(xL, rx, y, R["white"][5])
        cv.set(xL, y, out)
        cv.set(rx, y, out)

    # 3. Pearl-White & Sky-Blue Ribbon Stripe Skirt (y=19..26)
    cv.hline(xL, xR, 19, R["blue"][4])
    cv.hline(xL, xR, 20, R["teal"][4])
    # Cheerful sweeping diagonal accent wave near rear (x=8..24)
    cv.hline(8, 22, 18, R["blue"][5])
    cv.hline(10, 26, 21, R["blue"][3])
    for y in range(21, 27):
        col = R["white"][5] if y <= 23 else R["coolwhite"][3]
        for x in range(xL + 1, xR):
            if y == 21 and 10 <= x <= 26:
                continue
            cv.set(x, y, col)
        cv.set(xL, y, out)
        cv.set(xR, y, out)
    cv.hline(xL + 2, xR - 2, 27, R["kuro"][0])

    # Panoramic dark-tinted windows + automatic center sliding glass door!
    draw_window_pane(cv, 7, 11, 17, 18, mode="micro", frame_c=R["kuro"][2])
    draw_window_pane(cv, 19, 11, 29, 18, mode="micro", frame_c=R["kuro"][2])
    draw_window_pane(cv, 31, 11, 40, 18, mode="micro", frame_c=R["kuro"][2])

    # Glazed sliding shuttle door (x=42..51, y=11..25) with lower child-view glass!
    cv.box(42, 11, 51, 25, R["kuro"][1])
    cv.rect(43, 12, 50, 18, R["glass"][1])
    cv.vline(46, 12, 24, R["kuro"][1])
    cv.set(44, 14, R["glass"][5])
    cv.set(45, 13, R["glass"][4])
    cv.rect(43, 19, 50, 20, R["blue"][4])
    cv.rect(44, 21, 49, 23, R["glass"][2])  # lower visibility step window

    # Driver side window & raked front windshield + side mirror
    draw_window_pane(cv, 53, 11, 64, 18, mode="micro", frame_c=R["kuro"][2])
    cv.rect(67, 12, 74, 18, R["glass"][1])
    cv.vline(69, 13, 17, R["glass"][5])
    cv.vline(71, 14, 17, R["glass"][4])
    # Amber LED community shuttle sign on windshield header
    cv.hline(67, 72, 11, R["orange"][4])
    # Side mirror
    cv.hline(75, 77, 14, R["kuro"][1])
    cv.vline(77, 14, 17, R["kuro"][2])

    # Front & rear lights + neat white/resin bumpers
    cv.rect(73, 21, 75, 23, R["white"][6])
    cv.set(72, 23, R["orange"][4])
    cv.rect(73, 24, 77, 26, R["coolwhite"][4])
    cv.rect(4, 20, 5, 23, R["red"][4])
    cv.rect(3, 24, 6, 26, R["coolwhite"][3])

    # Compact microbus wheels
    draw_wheel_clean(cv, 17, 26, radius=4, hub_ramp="steel")
    draw_wheel_clean(cv, 59, 26, radius=4, hub_ramp="steel")
    cv.save("jp-j02-bus-rural-micro-s")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor Labeled QA Contact Sheet
# ---------------------------------------------------------------------------
SPRITE_META = [
    ("jp-j02-bus-rust-ivy-s", "6x2 bus-side | Rust + Ivy"),
    ("jp-j02-bus-rust-shed-s", "6x2 bus-side | Farm Shed"),
    ("jp-j02-bus-rust-base-s", "6x2 bus-side | Secret Base"),
    ("jp-j02-bus-rust-horror-s", "6x2 bus-side | Horror + Lilies"),
    ("jp-j02-bus-rust-snow-s", "6x2 bus-side | Snow Bonnet"),
    ("jp-j02-bus-showa-grn-s", "6x2 bus-side | Showa Green"),
    ("jp-j02-bus-showa-red-s", "6x2 bus-side | Showa Red"),
    ("jp-j02-bus-rural-micro-s", "5x2 truck-side | Microbus"),
    ("jp-j02-bus-rust-front-n", "2x4 bus-nose | Rust Front"),
    ("jp-j02-bus-showa-front-n", "2x4 bus-nose | Showa Front"),
]


def build_preview_4x() -> None:
    cols = 2
    cell_w, cell_h = 432, 316
    rows = (len(SPRITE_META) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 24, rows * cell_h + 24), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for idx, (sid, label) in enumerate(SPRITE_META):
        r, c = divmod(idx, cols)
        ox = 12 + c * cell_w
        oy = 12 + r * cell_h
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 8, oy + cell_h - 8], fill=(44, 48, 64, 255), outline=(84, 92, 116, 255))

        im = Image.open(PIECES_DIR / f"{sid}.png").convert("RGBA")
        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)

        # Subtle 16px*4 = 64px tile checkerboard inside sprite area
        px = ox + (cell_w - up.width) // 2
        py = oy + 46 + (cell_h - 62 - up.height) // 2
        for ty in range(0, up.height, 64):
            for tx in range(0, up.width, 64):
                chk = (54, 58, 76, 255) if ((tx // 64 + ty // 64) % 2 == 0) else (48, 52, 68, 255)
                draw.rectangle([px + tx, py + ty, px + min(tx + 64, up.width) - 1, py + min(ty + 64, up.height) - 1], fill=chk)

        sheet.alpha_composite(up, (px, py))
        draw.text((ox + 14, oy + 12), f"{sid} ({im.width}x{im.height})", fill=(242, 236, 216, 255), font=font)
        draw.text((ox + 14, oy + 26), label, fill=(168, 196, 216, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_bus_rust_ivy_s()
    gen_bus_rust_shed_s()
    gen_bus_rust_base_s()
    gen_bus_rust_horror_s()
    gen_bus_rust_front_n()
    gen_bus_rust_snow_s()
    gen_bus_showa_grn_s()
    gen_bus_showa_red_s()
    gen_bus_showa_front_n()
    gen_bus_rural_micro_s()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
