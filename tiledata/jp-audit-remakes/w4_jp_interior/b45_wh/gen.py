#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 45 (b45_wh).

Generates 6 Gold-standard 3/4 top-down RPG harbor warehouse & interior objects:
  1. jp-ogv2-in-wh-container-v-blue.png  (32x112, 2x7) - 20ft container (vertical, blue)
  2. jp-ogv2-in-wh-container-v-green.png (32x112, 2x7) - 20ft container (vertical, green)
  3. jp-ogv2-in-wh-container-h.png       (96x48,  6x3) - 20ft container (horizontal, faded red)
  4. jp-ogv2-in-wh-container-h-blue.png  (96x48,  6x3) - 20ft container (horizontal, faded blue)
  5. jp-ogv2-in-wh-container-h-green.png (96x48,  6x3) - 20ft container (horizontal, faded green)
  6. jp-ogv2-in-window-sash-small.png    (16x16,  1x1) - Small frosted aluminum sash window

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pure black pixels).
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


# =============================================================================
# Container Color Schemes (fable-city locked maritime enamel + sun-bleached fade)
# =============================================================================
def get_container_scheme(variant: str) -> dict[str, tuple[int, int, int, int]]:
    if variant == "blue":
        blue, navy, tile = R["blue"], R["navy"], R["tile"]
        cha, wood = R["cha"], R["wood"]
        return {
            "out": navy[0],        # #0e1030 deep indigo-steel contour
            "deep": blue[0],       # #101a40 deep recessed shadow
            "dark": blue[1],       # #1c3068 dark groove / right post shadow
            "shd": tile[2],        # #3e5070 desaturated maritime shadow
            "mid": blue[2],        # #2c4c90 rich container blue
            "lit": blue[3],        # #4470b0 sunlit blue rib face
            "hi": blue[4],         # #6c98cc bright rib bevel
            "sun": blue[5],        # #a0c0e0 crisp top-left specular edge
            "fade_mid": tile[3],   # #546a88 sun-bleached sea-salt blue
            "fade_lit": tile[4],   # #7088a0 chalky faded roof blue
            "fade_hi": tile[5],    # #92a8b8 bleached crest sheen
            "rust_dk": wood[2],    # #4a2e2c dark corten oxide
            "rust_md": cha[3],     # #77423a medium rust streak
            "rust_lt": cha[4],     # #95593f warm rust edge
        }
    if variant == "green":
        grn, teal, mid = R["green"], R["teal"], R["midori"]
        cha, wood = R["cha"], R["wood"]
        return {
            "out": grn[0],         # #0e2a2c deep forest-teal contour
            "deep": mid[0],        # #12222c deep recessed shadow
            "dark": grn[1],        # #164838 dark groove
            "shd": mid[2],         # #2a4e48 desaturated pine shadow
            "mid": grn[2],         # #247048 rich harbor green enamel
            "lit": grn[3],         # #3c9858 sunlit green rib face
            "hi": grn[4],          # #68bc74 bright rib bevel
            "sun": mid[6],         # #a8c49a sun-warmed top-left edge
            "fade_mid": mid[3],    # #3d6a5a sun-bleached harbor green
            "fade_lit": mid[4],    # #588868 chalky weathered sage-green
            "fade_hi": mid[5],     # #7ea67e bleached roof crest
            "rust_dk": wood[2],    # #4a2e2c dark corten oxide
            "rust_md": cha[3],     # #77423a medium rust streak
            "rust_lt": cha[4],     # #95593f warm rust edge
        }
    if variant == "red":
        red, mpl, brk, aka = R["red"], R["maple"], R["brick"], R["aka"]
        cha, wood = R["cha"], R["wood"]
        return {
            "out": mpl[0],         # #2c1024 deep oxide-plum contour
            "deep": red[0],        # #3a1030 deep recessed shadow
            "dark": mpl[1],        # #4c1428 dark groove
            "shd": brk[2],         # #6b2c2b weathered oxide shadow
            "mid": red[2],         # #8e2a30 maritime oxide red
            "lit": red[3],         # #b84434 sunlit red rib face
            "hi": aka[5],          # #c87850 faded warm red bevel
            "sun": brk[6],         # #dc9c74 sunlit bleached rail highlight
            "fade_mid": brk[3],    # #893437 sun-faded dusty red
            "fade_lit": brk[4],    # #a8503e chalky weathered terracotta-red
            "fade_hi": brk[5],     # #c47452 sun-bleached crest sheen
            "rust_dk": wood[1],    # #33202a dark oxide pit
            "rust_md": cha[2],     # #5a2e33 rust streak
            "rust_lt": cha[4],     # #95593f orange-brown rust stain
        }
    raise ValueError(f"Unknown container variant: {variant}")


def draw_corner_casting_top(c: Canvas, x0: int, y0: int, left_side: bool) -> None:
    """Draw a 4x4 ISO cast-steel corner block seen from 3/4 top view."""
    steel, kuro = R["steel"], R["kuro"]
    hi = steel[5] if left_side else steel[4]
    mid = steel[4] if left_side else steel[3]
    shd = steel[2] if left_side else steel[1]
    out = steel[1] if left_side else steel[0]

    c.rect(x0, y0, x0 + 3, y0 + 3, mid)
    c.hline(x0, x0 + 3, y0, out)
    if left_side:
        c.vline(x0, y0, y0 + 3, shd)
        c.set(x0, y0, out)
        c.set(x0 + 1, y0 + 1, steel[6])
        c.set(x0 + 3, y0 + 1, mid)
        c.vline(x0 + 3, y0 + 1, y0 + 3, shd)
    else:
        c.vline(x0, y0 + 1, y0 + 3, hi)
        c.vline(x0 + 3, y0, y0 + 3, out)
    c.hline(x0 + 1, x0 + 2, y0 + 3, shd)
    # Oblong twist-lock aperture hole
    c.set(x0 + 1, y0 + 2, kuro[0])
    c.set(x0 + 2, y0 + 2, steel[0])


def draw_corner_casting_front_top(c: Canvas, x0: int, y0: int, left_side: bool) -> None:
    """Draw a 4x4 front-upper ISO corner casting (2px top face + 2px front face)."""
    steel, kuro = R["steel"], R["kuro"]
    # Top 2px plane (y0..y0+1)
    c.hline(x0, x0 + 3, y0, steel[4] if left_side else steel[3])
    c.set(x0 + 1, y0, kuro[0])
    c.set(x0 + 2, y0, steel[0])
    c.hline(x0, x0 + 3, y0 + 1, steel[6] if left_side else steel[5])
    if left_side:
        c.set(x0, y0, steel[2])
        c.set(x0, y0 + 1, steel[4])
    else:
        c.set(x0 + 3, y0, steel[0])
        c.set(x0 + 3, y0 + 1, steel[1])
    # Front 2px vertical face (y0+2..y0+3)
    c.hline(x0, x0 + 3, y0 + 2, steel[3] if left_side else steel[2])
    c.set(x0 + 1, y0 + 2, kuro[0])
    c.set(x0 + 2, y0 + 2, steel[1])
    c.hline(x0, x0 + 3, y0 + 3, steel[1] if left_side else steel[0])
    if not left_side:
        c.set(x0 + 3, y0 + 2, steel[0])


def draw_corner_casting_bottom(c: Canvas, x0: int, y0: int, left_side: bool, h: int = 3) -> None:
    """Draw a 4x3 or 4x4 bottom ISO corner casting with front aperture."""
    steel, kuro = R["steel"], R["kuro"]
    c.rect(x0, y0, x0 + 3, y0 + h - 1, steel[2] if left_side else steel[1])
    c.hline(x0, x0 + 3, y0, steel[4] if left_side else steel[3])
    if left_side:
        c.vline(x0, y0, y0 + h - 1, steel[1])
        c.set(x0 + 1, y0, steel[5])
    else:
        c.vline(x0 + 3, y0, y0 + h - 1, steel[0])
    c.hline(x0, x0 + 3, y0 + h - 1, kuro[0])
    # Front twist-lock / lashing slot
    slot_y = y0 + 1
    c.set(x0 + 1, slot_y, kuro[0])
    c.set(x0 + 2, slot_y, steel[0])


# =============================================================================
# 1 & 2. Vertical 20ft Shipping Containers (32x112, 2x7) - Blue & Green
# =============================================================================
def gen_wh_container_v(filename: str, variant: str) -> Path:
    c = Canvas(32, 112)
    P = get_container_scheme(variant)
    steel, kuro = R["steel"], R["kuro"]

    # --- Opaque Ground Contact Shadow (bottom y=108..110 + right x=31) ---
    for y in range(108, 111):
        for x in range(2, 32):
            if y == 110 and (x < 4 or x > 30):
                continue
            c.shadow(x, y, inner=(y <= 109 and x <= 30))
    for y in range(4, 110):
        c.shadow(31, y, inner=(5 <= y <= 108))

    # --- Rear Header Beam & Rear Corner Castings (y=1..4, x=1..30) ---
    draw_corner_casting_top(c, 1, 1, left_side=True)
    draw_corner_casting_top(c, 27, 1, left_side=False)
    c.hline(5, 26, 1, P["out"])
    for x in range(5, 27):
        c.set(x, 2, P["hi"] if x < 17 else P["lit"])
        c.set(x, 3, P["dark"] if x > 18 else P["shd"])
        c.set(x, 4, P["deep"])

    # --- Left & Right Long Tubular Roof Rails (y=5..81) ---
    weld_ys = {20, 36, 52, 68}
    for y in range(5, 82):
        # Left sunlit tubular rail (x=1..3)
        c.set(1, y, P["dark"] if y < 56 else P["out"])
        if y in weld_ys:
            c.set(2, y, P["mid"])
            c.set(3, y, P["dark"])
        else:
            c.set(2, y, P["sun"] if y < 34 else (P["hi"] if y < 66 else P["lit"]))
            c.set(3, y, P["lit"] if y < 38 else P["mid"])

        # Right shaded tubular rail (x=28..30)
        c.set(28, y, P["deep"])
        if y in weld_ys:
            c.set(29, y, P["dark"])
        else:
            c.set(29, y, P["mid"] if y < 30 else P["shd"])
        c.set(30, y, P["out"])

    # --- Pressed Transverse Corrugated Roof Panels (x=4..27, y=5..81) ---
    panel_seams = {20, 36, 52, 68}
    for y in range(5, 82):
        # Recessed gutter channels along left (x=4) and right (x=27)
        c.set(4, y, P["shd"] if y < 44 else P["dark"])
        c.set(27, y, P["deep"] if y % 2 == 0 else P["dark"])

        if y in panel_seams:
            # Welded transverse sheet seam between the 5 corten panels
            for x in range(5, 27):
                c.set(x, y, P["dark"] if x < 19 else P["deep"])
            c.set(6, y, P["mid"])
            c.set(15, y, P["mid"])
            continue

        phase = (y - 5) % 4
        for x in range(5, 27):
            # Sun-bleached diagonal highlight zone across upper-left-to-center roof
            sun_zone = (10 <= y <= 46) and (6 <= x <= 19) and ((x + y // 2) < 35)
            right_falloff = x >= 22
            lower_falloff = y >= 62

            if phase == 0:
                # Sunlit north slope of pressed transverse rib
                if sun_zone:
                    col = P["sun"] if x < 13 else P["fade_hi"]
                elif right_falloff:
                    col = P["mid"] if lower_falloff else P["lit"]
                else:
                    col = P["hi"] if x < 16 else P["lit"]
            elif phase == 1:
                # Broad raised rib crest
                if sun_zone:
                    col = P["fade_hi"] if (x + y) % 3 == 0 else P["fade_lit"]
                elif right_falloff:
                    col = P["shd"] if lower_falloff else P["mid"]
                else:
                    col = P["lit"] if (x < 15 and not lower_falloff) else P["mid"]
            elif phase == 2:
                # Shaded south underside slope of rib
                col = P["deep"] if right_falloff else (P["dark"] if x > 14 or lower_falloff else P["shd"])
            else:
                # Recessed trough valley between ribs
                if sun_zone:
                    col = P["fade_mid"]
                elif right_falloff or lower_falloff:
                    col = P["dark"]
                else:
                    col = P["mid"] if x < 11 else P["shd"]
            c.set(x, y, col)

    # Clustered organic harbor rust & salt-weathering marks in roof valleys (no 1px noise!)
    if variant == "blue":
        rust_clusters = [
            # Near rear-right weld & gutter
            [(24, 12, P["rust_lt"]), (25, 12, P["rust_md"]), (26, 12, P["rust_dk"]), (25, 11, P["fade_mid"])],
            # Left gutter seam rust at y=36
            [(4, 35, P["rust_md"]), (5, 36, P["rust_dk"]), (6, 36, P["rust_md"]), (5, 37, P["rust_lt"])],
            # Mid-lower trough patina at y=56
            [(19, 56, P["rust_lt"]), (20, 56, P["rust_md"]), (21, 56, P["rust_md"]), (21, 55, P["rust_dk"])],
            # Near front-left casting at y=79..80
            [(4, 80, P["rust_dk"]), (5, 80, P["rust_md"]), (6, 80, P["rust_lt"]), (4, 79, P["rust_md"])],
        ]
    else:
        rust_clusters = [
            # Near rear-left gutter at y=16
            [(4, 16, P["rust_dk"]), (5, 16, P["rust_md"]), (6, 16, P["rust_lt"]), (5, 15, P["fade_mid"])],
            # Right seam weld rust at y=36
            [(23, 36, P["rust_lt"]), (24, 36, P["rust_md"]), (25, 36, P["rust_dk"]), (26, 35, P["rust_md"])],
            # Left-center trough scuff at y=60
            [(8, 60, P["rust_lt"]), (9, 60, P["rust_md"]), (10, 60, P["fade_mid"])],
            # Near front-right casting at y=79..80
            [(24, 80, P["rust_lt"]), (25, 80, P["rust_md"]), (26, 80, P["rust_dk"]), (26, 79, P["rust_md"])],
        ]
    for cluster in rust_clusters:
        for rx, ry, rcol in cluster:
            c.set(rx, ry, rcol)

    # --- Front Top Header Beam & Front-Top Corner Castings (y=82..85, x=1..30) ---
    draw_corner_casting_front_top(c, 1, 82, left_side=True)
    draw_corner_casting_front_top(c, 27, 82, left_side=False)
    c.hline(5, 26, 82, P["dark"])
    for x in range(5, 27):
        c.set(x, 83, P["sun"] if x < 17 else P["hi"])
        c.set(x, 84, P["mid"] if x < 18 else P["shd"])
        c.set(x, 85, P["out"])  # deep rain-drip brow shadow over double doors

    # Upper cam-lock keeper brackets along header (x=7, 12, 19, 24)
    for bx in (7, 12, 19, 24):
        c.set(bx, 84, steel[5])
        c.set(bx, 85, steel[3])

    # --- South Double Cargo Doors (y=86..104, x=1..30) ---
    # Left & right vertical steel corner posts
    for y in range(86, 105):
        c.set(1, y, P["out"])
        c.set(2, y, P["lit"] if y < 98 else P["mid"])
        c.set(3, y, P["dark"])

        c.set(28, y, P["deep"])
        c.set(29, y, P["shd"] if y < 95 else P["dark"])
        c.set(30, y, P["out"])

    # Recessed Left Door (x=4..14) & Right Door (x=17..27) + Rubber Center Gasket (x=15..16)
    for y in range(86, 105):
        # Rubber center weatherseal & overlapping door astragal
        c.set(15, y, kuro[0] if y < 88 else kuro[1])
        c.set(16, y, P["dark"] if y < 88 else P["mid"])

        for x in list(range(4, 15)) + list(range(17, 28)):
            if y == 86:
                col = P["deep"]
            elif y == 87:
                col = P["dark"]
            elif y == 104:
                col = P["deep"]
            else:
                # Pressed horizontal stiffener panels on cargo doors
                rib = (y - 88) % 4
                is_right_door = x >= 17
                if rib == 0:
                    col = P["mid"] if is_right_door else P["lit"]
                elif rib == 1:
                    col = P["shd"] if is_right_door else P["mid"]
                elif rib == 2:
                    col = P["dark"]
                else:
                    col = P["dark"] if is_right_door else P["shd"]
            c.set(x, y, col)

    # 4 Heavy Pin Hinges per side (y=88..89, 93..94, 98..99, 102..103)
    for hy in (88, 93, 98, 102):
        # Left door hinges
        c.set(2, hy, steel[5]); c.set(3, hy, steel[4]); c.set(4, hy, steel[3])
        c.set(2, hy + 1, steel[2]); c.set(3, hy + 1, P["rust_md"] if hy == 102 else steel[2])
        # Right door hinges
        c.set(27, hy, steel[3]); c.set(28, hy, steel[4]); c.set(29, hy, steel[3])
        c.set(28, hy + 1, P["rust_md"] if hy == 98 else steel[1]); c.set(29, hy + 1, steel[1])

    # 4 Galvanized Vertical Locking Bars (x=7, 12 on left door; x=19, 24 on right door)
    for idx, bx in enumerate((7, 12, 19, 24)):
        lit_bar = idx < 2
        for y in range(86, 105):
            # 1px crisp cast shadow to the right of each vertical locking rod
            if bx + 1 not in (15, 28):
                c.set(bx + 1, y, P["out"] if y < 90 else P["deep"])
            if y == 86:
                c.set(bx, y, steel[4])
            elif 89 <= y <= 93:
                c.set(bx, y, steel[6] if lit_bar else steel[5])
            else:
                c.set(bx, y, steel[5] if lit_bar else steel[4])

        # Upper & lower guide clamp brackets
        for cy in (90, 101):
            c.set(bx - 1, cy, steel[3])
            c.set(bx, cy, steel[6] if lit_bar else steel[5])
            c.set(bx + 1, cy, steel[2])

        # Hinged cam-lock handles + retainer catches at y=96..98
        h_dir = 1 if idx in (0, 2) else -1
        c.set(bx, 96, steel[6])
        c.set(bx, 97, steel[5])
        c.set(bx + h_dir, 97, steel[6] if lit_bar else steel[5])
        c.set(bx + h_dir * 2, 97, steel[4])
        c.set(bx + h_dir, 98, kuro[2])  # dark handle grip / retainer shadow

    # --- Bottom Threshold Sill & Bottom Corner Castings (y=105..107, x=1..30) ---
    draw_corner_casting_bottom(c, 1, 105, left_side=True, h=3)
    draw_corner_casting_bottom(c, 27, 105, left_side=False, h=3)
    for x in range(5, 27):
        c.set(x, 105, steel[3] if x < 17 else steel[2])
        c.set(x, 106, kuro[2] if x < 18 else kuro[1])
        c.set(x, 107, kuro[0])
    # Bottom cam-lock keepers & subtle sill rust
    for bx in (7, 12, 19, 24):
        c.set(bx, 105, steel[5])
        c.set(bx, 106, steel[3])
    c.set(10, 105, P["rust_md"])
    c.set(21, 105, P["rust_dk"])

    return c.save(filename)


# =============================================================================
# 3, 4 & 5. Horizontal 20ft Shipping Containers (96x48, 6x3) - Red, Blue, Green
# =============================================================================
def gen_wh_container_h(filename: str, variant: str) -> Path:
    c = Canvas(96, 48)
    P = get_container_scheme(variant)
    steel, kuro = R["steel"], R["kuro"]

    # --- Opaque Ground Contact Shadow (bottom y=45..47 + right x=95) ---
    for y in range(45, 48):
        for x in range(2, 96):
            if y == 47 and (x < 5 or x > 94):
                continue
            c.shadow(x, y, inner=(y <= 46 and x <= 94))
    for y in range(4, 47):
        c.shadow(95, y, inner=(5 <= y <= 45))

    # --- Rear Top Rail & Rear Corner Castings (y=1..4, x=1..94) ---
    draw_corner_casting_top(c, 1, 1, left_side=True)
    draw_corner_casting_top(c, 91, 1, left_side=False)
    c.hline(5, 90, 1, P["out"])
    for x in range(5, 91):
        c.set(x, 2, P["hi"] if x < 54 else P["lit"])
        c.set(x, 3, P["shd"] if x < 60 else P["dark"])

    # --- Left & Right Roof End Rails (y=5..17) ---
    for y in range(5, 18):
        # Left sunlit end rail (x=1..3)
        c.set(1, y, P["dark"] if y < 14 else P["out"])
        c.set(2, y, P["sun"] if y < 12 else P["hi"])
        c.set(3, y, P["mid"])
        # Right shaded end rail (x=92..94)
        c.set(92, y, P["deep"])
        c.set(93, y, P["shd"] if y < 11 else P["dark"])
        c.set(94, y, P["out"])

    # --- 3/4 Roof Deck with Pressed Transverse Ribs (x=4..91, y=4..17) ---
    weld_xs = {22, 40, 57, 75}
    for y in range(4, 18):
        for x in range(4, 92):
            if y == 4:
                c.set(x, y, P["dark"] if x > 62 else P["shd"])
                continue
            if y == 17:
                # Front recessed roof gutter before front top rail
                c.set(x, y, P["deep"] if x > 64 else P["dark"])
                continue
            if x in (4, 91):
                c.set(x, y, P["shd"] if x == 4 else P["deep"])
                continue
            if x in weld_xs:
                # Welded seam between the 5 corten steel roof sheets
                c.set(x, y, P["dark"] if y < 12 else P["deep"])
                if y in (6, 13):
                    c.set(x, y, P["mid"])
                continue

            phase = (x - 5) % 4
            # Sun-bleached diagonal patch across upper-left-to-center roof
            sun_bleach = (8 <= x <= 62) and (5 <= y <= 13) and ((x + y * 2) < 80)
            right_shade = x >= 72

            if phase == 0:
                # Left sunlit bevel of raised roof rib
                if sun_bleach:
                    col = P["sun"] if (x < 34 and y < 10) else P["fade_hi"]
                elif right_shade:
                    col = P["mid"]
                else:
                    col = P["hi"] if y < 12 else P["lit"]
            elif phase == 1:
                # Broad flat crest of raised roof rib
                if sun_bleach:
                    col = P["fade_hi"] if (x + y) % 3 == 0 else P["fade_lit"]
                elif right_shade:
                    col = P["shd"] if y > 12 else P["mid"]
                else:
                    col = P["lit"] if y < 11 else P["mid"]
            elif phase == 2:
                # Right shaded bevel of roof rib
                col = P["deep"] if right_shade else (P["dark"] if y > 11 else P["shd"])
            else:
                # Recessed valley trough
                if sun_bleach and y < 10:
                    col = P["fade_mid"]
                elif right_shade or y >= 14:
                    col = P["dark"]
                else:
                    col = P["shd"]
            c.set(x, y, col)

    # Organic pooled rust & weathered patina in roof valleys (distinct per variant)
    if variant == "red":
        roof_rust = [
            [(15, 14, P["rust_lt"]), (16, 15, P["rust_md"]), (16, 16, P["rust_dk"]), (17, 16, P["rust_md"])],
            [(39, 7, P["rust_lt"]), (40, 7, P["rust_md"]), (40, 8, P["rust_dk"]), (41, 8, P["rust_lt"])],
            [(67, 13, P["rust_lt"]), (68, 14, P["rust_md"]), (68, 15, P["rust_dk"]), (69, 15, P["rust_md"])],
            [(86, 15, P["rust_md"]), (87, 16, P["rust_dk"]), (88, 16, P["rust_md"])],
        ]
    elif variant == "blue":
        roof_rust = [
            [(11, 15, P["rust_md"]), (12, 16, P["rust_dk"]), (13, 16, P["rust_lt"])],
            [(22, 9, P["rust_md"]), (22, 10, P["rust_dk"]), (23, 10, P["rust_lt"])],
            [(56, 14, P["rust_lt"]), (57, 15, P["rust_dk"]), (57, 16, P["rust_md"]), (58, 16, P["rust_lt"])],
            [(80, 12, P["rust_lt"]), (80, 13, P["rust_md"]), (80, 14, P["rust_dk"])],
        ]
    else:
        roof_rust = [
            [(19, 13, P["rust_lt"]), (20, 14, P["rust_md"]), (20, 15, P["rust_dk"])],
            [(44, 15, P["rust_lt"]), (44, 16, P["rust_dk"]), (45, 16, P["rust_md"])],
            [(74, 8, P["rust_lt"]), (75, 9, P["rust_dk"]), (75, 10, P["rust_md"])],
            [(87, 14, P["rust_lt"]), (88, 15, P["rust_md"]), (88, 16, P["rust_dk"])],
        ]
    for cluster in roof_rust:
        for rx, ry, rcol in cluster:
            c.set(rx, ry, rcol)

    # --- Front Upper Box Rail & Front-Top Corner Castings (y=18..21, x=1..94) ---
    draw_corner_casting_front_top(c, 1, 18, left_side=True)
    draw_corner_casting_front_top(c, 91, 18, left_side=False)
    for x in range(5, 91):
        c.set(x, 18, P["shd"] if x < 50 else P["dark"])
        # Bright sunlit top edge of upper box rail with sun-faded highlights
        if 14 <= x <= 48 and (x % 7 != 0):
            c.set(x, 19, P["sun"])
        elif x < 70:
            c.set(x, 19, P["hi"])
        else:
            c.set(x, 19, P["fade_lit"] if x < 82 else P["lit"])
        c.set(x, 20, P["mid"] if x < 58 else P["shd"])
        c.set(x, 21, P["out"])  # crisp overhang shadow line above corrugated side wall

    # Small rust nicks along front upper rail
    rail_nicks = [(18, P["rust_md"]), (46, P["rust_lt"]), (69, P["rust_md"]), (83, P["rust_dk"])]
    if variant == "blue":
        rail_nicks = [(13, P["rust_md"]), (37, P["rust_lt"]), (61, P["rust_md"]), (79, P["rust_dk"])]
    elif variant == "green":
        rail_nicks = [(24, P["rust_lt"]), (51, P["rust_md"]), (73, P["rust_dk"]), (86, P["rust_md"])]
    for nx, ncol in rail_nicks:
        c.set(nx, 19, P["fade_lit"])
        c.set(nx, 20, ncol)

    # --- South Vertical Corrugated Side Wall (y=22..41, x=1..94) ---
    # Left & right tubular corner posts (x=1..4 and x=91..94)
    for y in range(22, 41):
        c.set(1, y, P["out"])
        c.set(2, y, P["hi"] if y < 31 else P["lit"])
        c.set(3, y, P["mid"] if y < 34 else P["shd"])
        c.set(4, y, P["dark"])

        c.set(91, y, P["deep"])
        c.set(92, y, P["mid"] if y < 29 else P["shd"])
        c.set(93, y, P["dark"])
        c.set(94, y, P["out"])

    # Pressed vertical corten-steel side corrugations (x=5..90, y=22..41)
    for y in range(22, 42):
        for x in range(5, 91):
            phase = (x - 5) % 4
            right_dim = x >= 72
            faded_band = (16 <= x <= 54) and (24 <= y <= 33)

            # Zig-zag 3D cast shadow directly under the upper box rail at y=22..23
            if y == 22:
                if phase in (0, 1):
                    col = P["shd"] if not right_dim else P["dark"]
                else:
                    col = P["out"]
                c.set(x, y, col)
                continue
            if y == 23 and phase == 3:
                c.set(x, y, P["out"] if right_dim else P["deep"])
                continue
            if y == 41:
                # Bottom recessed shadow & dirt bounce along sill joint
                col = P["shd"] if phase in (0, 1) and not right_dim else P["deep"]
                c.set(x, y, col)
                continue

            if phase == 0:
                # Left sunlit bevel of vertical corrugation
                if faded_band and y < 30:
                    col = P["fade_hi"]
                elif right_dim:
                    col = P["lit"] if y < 29 else P["mid"]
                else:
                    col = P["hi"] if y < 31 else P["lit"]
            elif phase == 1:
                # Protruding outer crest of vertical corrugation
                if faded_band:
                    col = P["fade_lit"] if (x + y) % 4 == 0 else P["lit"]
                elif right_dim:
                    col = P["mid"] if y < 32 else P["shd"]
                else:
                    col = P["lit"] if y < 28 else P["mid"]
            elif phase == 2:
                # Right shaded bevel of vertical corrugation
                col = P["deep"] if right_dim and y > 34 else (P["dark"] if y > 32 or right_dim else P["shd"])
            else:
                # Deep recessed vertical groove
                col = P["deep"] if (y > 35 or right_dim) else P["dark"]
            c.set(x, y, col)

    # Small ISO Ventilation Louver Grilles near upper-left & upper-right (zero text/logos!)
    for lx in (7, 84):
        right_louver = lx > 50
        c.rect(lx, 24, lx + 3, 28, P["mid"] if right_louver else P["lit"])
        c.hline(lx, lx + 3, 24, P["hi"] if not right_louver else P["lit"])
        c.vline(lx + 3, 24, 28, P["dark"])
        for vy in (25, 27):
            c.hline(lx + 1, lx + 2, vy, P["out"])

    # Authentic Vertical Rust Streaks (녹 물때) dripping down grooves & splash zone
    if variant == "red":
        streaks = [
            (18, 22, 28), (36, 22, 26), (46, 22, 31), (69, 22, 30), (83, 22, 29),
            (12, 36, 41), (28, 35, 41), (60, 36, 41), (76, 34, 41),
        ]
    elif variant == "blue":
        streaks = [
            (13, 22, 29), (25, 22, 26), (37, 22, 30), (61, 22, 32), (79, 22, 28),
            (16, 36, 41), (44, 35, 41), (68, 36, 41), (88, 35, 41),
        ]
    else:
        streaks = [
            (17, 22, 27), (24, 22, 30), (51, 22, 31), (73, 22, 29), (86, 22, 27),
            (9, 36, 41), (32, 35, 41), (56, 36, 41), (80, 34, 41),
        ]
    for sx, sy0, sy1 in streaks:
        for sy in range(sy0, sy1 + 1):
            t = (sy - sy0) / max(1, (sy1 - sy0))
            rcol = P["rust_dk"] if t < 0.35 else (P["rust_md"] if t < 0.75 else P["rust_lt"])
            c.set(sx, sy, rcol)
        if sy0 == 22:
            c.set(sx + 1, sy0 + 1, P["rust_dk"])

    # --- Bottom Sill Rail, Twin Forklift Pockets & Bottom Corner Castings (y=41..44) ---
    draw_corner_casting_bottom(c, 1, 41, left_side=True, h=4)
    draw_corner_casting_bottom(c, 91, 41, left_side=False, h=4)

    for x in range(5, 91):
        c.set(x, 42, P["mid"] if x < 55 else P["shd"])
        c.set(x, 43, P["dark"] if x < 60 else P["deep"])
        c.set(x, 44, P["out"])

    # Subtle rust scuffs along the bottom C-channel sill
    for rx in (12, 27, 48, 67, 81):
        c.set(rx, 42, P["rust_md"])
        c.set(rx + 1, 43, P["rust_dk"])

    # Twin ISO Forklift Tine Pockets (x=32..39 and x=56..63, y=42..44)
    for fx in (32, 56):
        c.hline(fx, fx + 7, 42, steel[4] if fx < 50 else steel[3])
        c.set(fx, 43, steel[3]); c.set(fx + 7, 43, steel[2])
        c.hline(fx + 1, fx + 6, 43, kuro[0])  # deep dark forklift tine slot
        c.hline(fx, fx + 7, 44, kuro[1])
        c.set(fx + 1, 44, kuro[0]); c.set(fx + 6, 44, kuro[0])

    return c.save(filename)


# =============================================================================
# 6. jp-ogv2-in-window-sash-small.png (16x16, 1x1) - Small Frosted Sash Window
# =============================================================================
def gen_window_sash_small() -> Path:
    c = Canvas(16, 16)
    steel, kuro = R["steel"], R["kuro"]
    cw, white = R["coolwhite"], R["white"]
    glass, tile = R["glass"], R["tile"]
    pave = R["pavement"]

    # --- Subtle Wall-Mount Depth Shadow (right jamb x=14 & under-sill y=15) ---
    for y in range(3, 13):
        c.set(14, y, pave[0] if y > 4 else pave[1])
    for x in range(2, 15):
        c.set(x, 15, pave[0] if 3 <= x <= 13 else pave[1])

    # --- Aluminum Outer Casing (x=2..13, y=2..12) ---
    # Top lintel contour & sunlit brushed-aluminum header
    c.hline(2, 13, 2, steel[1])
    c.set(12, 2, steel[0]); c.set(13, 2, steel[0])
    for x in range(2, 14):
        c.set(x, 3, cw[5] if x < 9 else (steel[5] if x < 12 else steel[3]))

    # Left & right anodized aluminum jamb stiles (x=2 and x=13)
    for y in range(3, 13):
        c.set(2, y, steel[4] if y < 9 else steel[3])
        c.set(13, y, steel[2] if y < 8 else steel[1])

    # Bottom inner sash track (y=12, x=2..13) with drainage weep slots
    for x in range(3, 13):
        c.set(x, 12, steel[4] if x < 9 else steel[3])
    c.set(4, 12, steel[1])
    c.set(11, 12, steel[1])

    # --- Double-Sliding Frosted Glass Panes (x=3..12, y=4..11) ---
    # Left pane (x=3..6, slightly recessed) & Right pane (x=9..12) + Center meeting stile (x=7..8)
    for y in range(4, 12):
        for x in range(3, 13):
            if x == 7:
                # Overlap shadow immediately left of center aluminum meeting stile
                c.set(x, y, tile[2] if y == 4 else tile[3])
                continue
            if x == 8:
                # Brushed aluminum vertical meeting stile
                c.set(x, y, steel[3] if y == 4 else (cw[4] if y < 9 else steel[5]))
                continue
            if y == 4:
                # Recessed upper track shadow across top of frosted glass
                c.set(x, y, tile[2] if x < 7 else tile[3])
                continue

            # Luminous milky frosted glass (すりガラス) with top-left daylight diffusion
            d = (x - 3) + (y - 5)
            if d <= 2:
                col = cw[5]
            elif d <= 4:
                col = glass[6] if (x + y) % 2 == 0 else cw[4]
            elif d <= 7:
                col = tile[6] if (x + y) % 2 == 0 else glass[5]
            else:
                col = tile[5] if (x + y) % 2 == 0 else tile[4]
            c.set(x, y, col)

    # Crisp diagonal frosted specular sheen on both panes
    c.set(4, 5, white[6]); c.set(3, 6, white[6]); c.set(5, 6, cw[5]); c.set(4, 7, cw[5])
    c.set(10, 5, white[6]); c.set(9, 6, cw[5]); c.set(11, 6, cw[4]); c.set(10, 7, glass[6])
    # Subtle lower-right frosted frame corner grounding
    c.set(6, 11, tile[4]); c.set(12, 11, tile[3])

    # Silver crescent sash latch (クレセント錠) on the center meeting rail at y=8
    c.set(7, 8, kuro[2])
    c.set(8, 8, white[6])
    c.set(8, 9, steel[3])

    # --- Protruding 3/4 Aluminum Window Sill (x=1..14, y=13..14) ---
    # y=13: Sunlit top ledge
    c.set(1, 13, steel[3])
    for x in range(2, 14):
        c.set(x, 13, white[5] if x < 8 else (cw[4] if x < 12 else steel[5]))
    c.set(14, 13, steel[2])

    # y=14: Front vertical lip of sill
    c.set(1, 14, steel[1])
    for x in range(2, 14):
        c.set(x, 14, steel[4] if x < 8 else steel[3])
    c.set(14, 14, steel[0])

    return c.save("jp-ogv2-in-window-sash-small.png")


def main() -> None:
    outputs = [
        gen_wh_container_v("jp-ogv2-in-wh-container-v-blue.png", "blue"),
        gen_wh_container_v("jp-ogv2-in-wh-container-v-green.png", "green"),
        gen_wh_container_h("jp-ogv2-in-wh-container-h.png", "red"),
        gen_wh_container_h("jp-ogv2-in-wh-container-h-blue.png", "blue"),
        gen_wh_container_h("jp-ogv2-in-wh-container-h-green.png", "green"),
        gen_window_sash_small(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
