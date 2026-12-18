#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b01_ball-net.

Generates 6 Gold-standard 3/4 top-down RPG outdoor objects for `jp-city`:
  1. jp-ogv2-ball-net.png         (64x80,  4x5) - Schoolyard baseball backstop / tall green wire mesh fence
  2. jp-ogv2-bldg-supermarket.png (224x96, 14x6) - Suburban Japanese neighborhood supermarket building
  3. jp-ogv2-bus-stop-sign.png    (16x48,  1x3) - Classic Japanese sidewalk bus stop pole & timetable
  4. jp-ogv2-door-machiya.png     (48x48,  3x3) - Kyoto/Tokyo wooden machiya koshi lattice entrance facade
  5. jp-ogv2-door-noren.png       (32x48,  2x3) - Traditional restaurant doorway with split noren & lantern
  6. jp-ogv2-fujidana.png         (80x64,  5x4) - Park wooden wisteria trellis pergola (fujidana) with bench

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
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-ball-net.png (64x80, 4x5) - Schoolyard Baseball Backstop / Ball-Net
# =============================================================================
def gen_ball_net() -> Path:
    c = Canvas(64, 80)
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]
    conc, pave = R["concrete"], R["pavement"]
    grn, fol, mid, moss = R["green"], R["foliage"], R["midori"], R["moss"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]

    # --- 1) Grounded base shadow (bottom-right & cast mesh teeth, y=74..78) ---
    for y in range(74, 79):
        for x in range(1, 64):
            if y == 78:
                # Subtle diagonal cast-net shadow rhythm along ground front
                if x < 3 or (x % 3 == 1 and x not in (3, 4, 31, 32, 60, 61)):
                    continue
                c.shadow(x, y, inner=False)
            elif y == 77:
                c.shadow(x, y, inner=(x not in (1, 63)))
            else:
                c.shadow(x, y, inner=True)
    # Right-edge cast pole shadow
    for y in range(68, 78):
        c.shadow(63, y, inner=False)

    # --- 2) Lower Protective Sand/Baseball Kickboard (y=66..73) ---
    # Treated cedar plank kickboards framed in galvanized steel channels between footings
    for bx0, bx1 in [(6, 28), (35, 57)]:
        # Top steel U-channel lip (3/4 sunlit top edge)
        c.hline(bx0, bx1, 66, steel[5])
        c.set(bx0, 66, steel[6])
        c.set(bx1, 66, steel[3])
        # Two courses of treated schoolyard baseboard planks (y=67..72)
        for y in range(67, 73):
            for x in range(bx0, bx1 + 1):
                lit = 1 if x < bx0 + 10 else (0 if x < bx1 - 5 else -1)
                if y == 69:
                    # Horizontal plank groove
                    c.set(x, y, wood[2] if lit >= 0 else wood[1])
                elif y == 67:
                    c.set(x, y, cedar[4] if lit > 0 else (cedar[3] if lit == 0 else wood[3]))
                elif y == 72:
                    c.set(x, y, wood[1])
                else:
                    grain = ((x * 3 + y) % 5 == 0)
                    idx = max(1, min(4, 3 + lit - (1 if grain else 0)))
                    c.set(x, y, wood[idx + 1] if (y in (68, 70) and not grain) else cedar[idx])
        # Galvanized L-brackets bolting kickboard to posts
        for kx in (bx0, bx1):
            c.vline(kx, 67, 72, steel[4] if kx == bx0 else steel[2])
            c.set(kx, 68, cw[5])
            c.set(kx, 71, cw[4])
        # Bottom steel channel & curb shadow
        c.hline(bx0, bx1, 73, steel[1])
        c.hline(bx0, bx1, 74, dw[0])

    # Seamless left/right continuation stubs (x=0, x=63) for side-by-side tiling
    c.set(0, 66, steel[4])
    c.vline(0, 67, 72, wood[3])
    c.set(0, 73, steel[1])

    # --- 3) Precast Concrete Post Anchor Footings (基礎ブロック, y=70..75) ---
    footings = [(0, 6), (29, 34), (58, 62)]
    for fx0, fx1 in footings:
        # 3/4 sunlit concrete pedestal top (y=70..71)
        c.hline(fx0, fx1, 70, conc[2])
        if fx1 - fx0 >= 4:
            c.hline(fx0 + 1, fx1 - 1, 70, conc[5])
        for x in range(fx0, fx1 + 1):
            if x == fx0:
                c.set(x, 71, conc[6])
            elif x == fx1:
                c.set(x, 71, conc[3])
            else:
                c.set(x, 71, conc[6] if x <= (fx0 + fx1) // 2 else conc[5])
        # Steel anchor baseplate & bolts at pole foot
        mid_f = (fx0 + fx1) // 2
        c.hline(max(fx0, mid_f - 1), min(fx1, mid_f + 1), 70, steel[4])
        c.set(max(fx0, mid_f - 1), 71, steel[5])
        c.set(min(fx1, mid_f + 1), 71, steel[2])
        # Shaded vertical concrete block front (y=72..74)
        for y in range(72, 75):
            for x in range(fx0, fx1 + 1):
                if x == fx0 and fx0 > 0:
                    c.set(x, y, conc[2])
                elif x == fx1:
                    c.set(x, y, pave[0])
                elif x <= mid_f:
                    c.set(x, y, conc[4] if y == 72 else conc[3])
                else:
                    c.set(x, y, conc[3] if y == 72 else conc[2])
        c.hline(fx0, fx1, 75, pave[0])

    # --- 4) Crisp Transparent 3/4 Top Angled Baffle Mesh (y=3..12) ---
    # Angled forward safety hood catches brighter top-left sky illumination!
    for bay_x0, bay_x1 in [(5, 29), (34, 58)]:
        for y in range(4, 13):
            for x in range(bay_x0, bay_x1 + 1):
                # Slanted 3x3 / 4x3 foreshortened diamond mesh for the 3/4 top baffle
                d1 = (x + y * 2) % 4 == 0
                d2 = (x - y * 2) % 4 == 0
                if not (d1 or d2):
                    continue  # Crisp transparent sky aperture!
                lit_zone = (x < 24) or (34 <= x < 46 and y < 9)
                if d1 and d2:
                    c.set(x, y, grn[5] if lit_zone else mid[5])
                elif d2:
                    c.set(x, y, fol[6] if (lit_zone and y < 8) else (grn[4] if lit_zone else fol[4]))
                else:
                    c.set(x, y, grn[3] if lit_zone else mid[3])
        # Reinforced green perimeter rope along top & bottom of hood
        for x in range(bay_x0, bay_x1 + 1):
            if x % 2 == 0:
                c.set(x, 4, grn[3])
                c.set(x, 12, grn[2])

    # --- 5) Crisp Transparent Vertical Green Ball-Guard Mesh (y=15..65) ---
    for bay_x0, bay_x1 in [(5, 29), (34, 58)]:
        # Outer reinforced woven green border rope around upper & lower sub-panels
        for y in range(15, 66):
            c.set(bay_x0, y, grn[2] if y % 3 != 0 else fol[1])
            c.set(bay_x1, y, fol[1] if y % 3 != 0 else grn[0])
        for ry in (15, 38, 41, 65):
            for x in range(bay_x0, bay_x1 + 1):
                c.set(x, ry, grn[2] if (x + ry) % 2 == 0 else fol[2])

        # Open transparent diamond wire/polyethylene mesh inside each bay
        for y in range(16, 65):
            if 38 <= y <= 41:
                continue  # Mid horizontal steel rail zone
            # Subtle horizontal steel tension wire at y=27 and y=53
            if y in (27, 53):
                for x in range(bay_x0 + 1, bay_x1):
                    c.set(x, y, steel[4] if x % 3 == 0 else mid[3])
                continue

            for x in range(bay_x0 + 1, bay_x1):
                s_down = (x - y) % 4 == 0  # '\' strand catching top-left sun
                s_up = (x + y) % 4 == 0    # '/' crossing strand
                if not (s_down or s_up):
                    continue  # Genuine binary-0 transparent mesh hole!

                # Smooth 3/4 top-left to bottom-right illumination across the 64x80 net
                score = (64 - x) + (70 - y)  # range ~10..120
                if s_down and s_up:
                    # Braided knot highlight
                    if score > 88:
                        col = grn[5]
                    elif score > 55:
                        col = grn[4]
                    else:
                        col = mid[4]
                elif s_down:
                    if score > 92:
                        col = fol[5]
                    elif score > 62:
                        col = grn[3]
                    elif score > 35:
                        col = fol[3]
                    else:
                        col = mid[2]
                else:
                    if score > 88:
                        col = grn[3]
                    elif score > 54:
                        col = fol[2]
                    elif score > 28:
                        col = grn[1]
                    else:
                        col = fol[1]
                c.set(x, y, col)

        # Steel lacing ties binding net border to vertical & horizontal pipes
        for ly in range(18, 65, 6):
            if 38 <= ly <= 41:
                continue
            c.set(bay_x0, ly, steel[5])
            c.set(bay_x1, ly, steel[3])

    # --- 6) Horizontal Steel Rails & Diagonal Corner Bracing ---
    # Leading front-top bar of the 3/4 angled baffle hood (y=2..3, x=0..63)
    c.hline(0, 63, 2, steel[6])
    c.hline(0, 63, 3, steel[3])
    for x in range(4, 63, 8):
        c.set(x, 2, cw[5])
        c.set(x, 3, steel[2])

    # Main upper eave rail (y=13..14, x=0..63)
    c.hline(0, 63, 13, steel[5])
    c.hline(0, 63, 14, steel[2])
    # Mid horizontal stiffening pipe rail (y=39..40, x=0..63)
    c.hline(0, 63, 39, steel[5])
    c.hline(0, 63, 40, steel[2])

    # Diagonal tubular corner brace struts (方杖) at top of both bays
    for bx_start, step_x in [(5, 1), (29, -1), (34, 1), (58, -1)]:
        for i in range(8):
            bx = bx_start + i * step_x
            by = 22 - i
            c.set(bx, by, steel[5] if step_x == 1 else steel[4])
            c.set(bx, by + 1, steel[2] if step_x == 1 else steel[1])

    # --- 7) Three Tall Galvanized Steel Support Poles & Angled Hood Arms ---
    poles = [1, 30, 59]  # 4px wide each: px..px+3
    for idx_p, px in enumerate(poles):
        # Vertical cylindrical steel shaft (y=12..70)
        for y in range(12, 71):
            c.set(px, y, steel[2] if idx_p > 0 else steel[1])
            c.set(px + 1, y, cw[5] if (y < 38 and idx_p < 2) else steel[6])
            c.set(px + 2, y, steel[4] if idx_p < 2 else steel[3])
            c.set(px + 3, y, steel[1] if idx_p < 2 else steel[0])

        # Angled 3/4 top hood arm bracket rising from (px..px+3, y=12) to (px+1..px+3, y=2)
        for dy in range(11):
            ay = 12 - dy
            shift = (dy + 3) // 5  # subtle 3/4 slant (+0..+2px)
            ax = min(60, px + shift)
            c.set(ax, ay, steel[2])
            c.set(ax + 1, ay, cw[5] if dy > 4 else steel[6])
            c.set(ax + 2, ay, steel[4])
            if ax + 3 < 64:
                c.set(ax + 3, ay, steel[1])
        # Domed galvanized post cap at top of bracket (y=1..2)
        cap_x = min(60, px + 2)
        c.set(cap_x + 1, 1, cw[5])
        c.set(cap_x + 2, 1, steel[4])

        # Bolted steel clamp collars (バンド金具) at rail joints
        for cy in (13, 22, 39, 66):
            c.hline(px, px + 3, cy, steel[6])
            c.set(px, cy, steel[3])
            c.set(px + 3, cy, kuro[2])
            c.hline(px, px + 3, cy + 1, steel[2])
            c.set(px + 1, cy + 1, steel[5])

    return c.save("jp-ogv2-ball-net.png")


# =============================================================================
# 2. jp-ogv2-bldg-supermarket.png (224x96, 14x6) - Suburban Japanese Supermarket
# =============================================================================
def gen_bldg_supermarket() -> Path:
    c = Canvas(224, 96)
    conc, pave, asph = R["concrete"], R["pavement"], R["asphalt"]
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]
    glass, tile = R["glass"], R["tile"]
    white, cream, kinari = R["white"], R["cream"], R["kinari"]
    stone, flag = R["stone"], R["flagstone"]
    brk, aka, cha = R["brick"], R["aka"], R["cha"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    red, org, yel, maple = R["red"], R["orange"], R["yellow"], R["maple"]
    fol, grn, blue, navy = R["foliage"], R["green"], R["blue"], R["navy"]

    # --- 1) Grounded Base Shadow & Right Building Cast Shadow ---
    for y in range(91, 96):
        for x in range(3, 223):
            if y == 95 and (x < 6 or x > 221):
                continue
            c.shadow(x, y, inner=(y <= 93 and x <= 220))
    for y in range(35, 94):
        c.shadow(220, y, inner=True)
        c.shadow(221, y, inner=False)
        if y >= 50:
            c.shadow(222, y, inner=False)

    # --- 2) 3/4 Rooftop Slab, Concrete Parapet & HVAC Plant (y=3..31, x=3..219) ---
    # Recessed elastomeric waterproofed roof membrane (x=7..215, y=7..28)
    for y in range(7, 29):
        for x in range(7, 216):
            # Subtle top-left to bottom-right roof slab lighting + aggregate texture
            is_joint_x = (x - 7) % 26 == 0
            is_joint_y = (y == 18)
            if is_joint_x or is_joint_y:
                c.set(x, y, pave[2])
            elif ((x - 8) % 26 == 0) or (y == 19):
                c.set(x, y, pave[4] if x < 140 else pave[3])
            else:
                speck = ((x * 7 + y * 13) % 11 == 0)
                if x + y < 95:
                    col = conc[4] if not speck else pave[4]
                elif x + y < 175:
                    col = pave[4] if not speck else conc[3]
                else:
                    col = pave[3] if not speck else pave[2]
                c.set(x, y, col)

    # Cast inner parapet shadows onto roof deck (top y=7..8, left x=7..8)
    c.hline(7, 215, 7, pave[1])
    c.hline(7, 215, 8, pave[2])
    c.vline(7, 7, 28, pave[2])
    # Roof drainage scuppers / grates
    for gx in (10, 148, 211):
        c.rect(gx, 26, gx + 2, 27, asph[1])
        c.set(gx + 1, 26, steel[2])

    # Raised Perimeter Concrete Parapet (笠木, x=3..219, y=3..31)
    # Back parapet (y=3..6)
    c.hline(4, 218, 3, conc[1])
    c.hline(4, 218, 4, conc[6])
    c.hline(4, 218, 5, conc[5])
    c.hline(6, 216, 6, conc[2])
    # Left parapet (x=3..6, y=4..31)
    c.vline(3, 4, 31, conc[1])
    c.vline(4, 4, 31, conc[6])
    c.vline(5, 4, 31, conc[5])
    c.vline(6, 6, 29, conc[3])
    # Right parapet (x=216..219, y=4..31)
    c.vline(216, 6, 29, conc[2])
    c.vline(217, 4, 31, conc[5])
    c.vline(218, 4, 31, conc[4])
    c.vline(219, 4, 31, conc[0])
    # Coping seam joints along parapet every 20px
    for jx in range(20, 215, 20):
        c.set(jx, 4, conc[4]); c.set(jx, 5, conc[3])
    # Front parapet (y=29..31, flanking central sign tower)
    c.hline(6, 216, 29, conc[2])
    for x in range(4, 219):
        c.set(x, 30, conc[6] if x < 120 else conc[5])
        c.set(x, 31, conc[5] if x < 120 else conc[4])
    for jx in range(18, 215, 18):
        c.set(jx, 30, conc[4]); c.set(jx, 31, conc[3])

    # --- Rooftop Mechanical Equipment (Left Chiller Plant + Ducts + Right Units) ---
    # Helper for 3/4 commercial twin-fan HVAC chiller unit (18x14)
    def draw_hvac_chiller(ux: int, uy: int) -> None:
        # Roof cast shadow (bottom-right)
        c.rect(ux + 2, uy + 13, ux + 19, uy + 15, pave[1])
        c.vline(ux + 18, uy + 3, uy + 14, pave[1])
        c.vline(ux + 19, uy + 4, uy + 14, pave[2])
        # Vibration steel rail skids (uy+13)
        c.hline(ux + 1, ux + 16, uy + 13, kuro[1])
        # 3/4 Top metal deck (uy..uy+6, ux..ux+17)
        c.rect(ux, uy, ux + 17, uy + 6, cw[4])
        c.hline(ux, ux + 17, uy, steel[2])
        c.hline(ux + 1, ux + 16, uy + 1, cw[5])
        c.vline(ux, uy, uy + 12, steel[2])
        c.vline(ux + 17, uy, uy + 12, steel[1])
        c.hline(ux + 1, ux + 16, uy + 6, cw[5])
        # Twin recessed circular exhaust fans on top (centers ux+4, ux+12)
        for fx in (ux + 2, ux + 10):
            c.rect(fx, uy + 2, fx + 5, uy + 4, kuro[1])
            c.set(fx, uy + 2, steel[3]); c.set(fx + 5, uy + 2, steel[3])
            c.set(fx, uy + 4, steel[3]); c.set(fx + 5, uy + 4, steel[2])
            # Fan hub & blades
            c.set(fx + 2, uy + 3, steel[5]); c.set(fx + 3, uy + 3, steel[4])
            c.set(fx + 1, uy + 2, steel[4]); c.set(fx + 4, uy + 4, steel[3])
            c.set(fx + 4, uy + 2, steel[3]); c.set(fx + 1, uy + 4, steel[3])
        # Front vertical louvered cabinet (uy+7..uy+12)
        c.rect(ux + 1, uy + 7, ux + 16, uy + 12, cw[3])
        c.vline(ux + 8, uy + 7, uy + 12, steel[3])
        for ly in (uy + 8, uy + 10, uy + 11):
            c.hline(ux + 2, ux + 7, ly, steel[2])
            c.hline(ux + 10, ux + 14, ly, steel[2])
        # Service panel & warning plate on right compartment
        c.set(ux + 15, uy + 8, red[4])
        c.set(ux + 15, uy + 9, yel[4])
        c.hline(ux, ux + 17, uy + 12, steel[1])

    draw_hvac_chiller(14, 9)
    draw_hvac_chiller(36, 9)

    # Galvanized L-shaped sheet-metal ductwork (x=54..66, y=12..23)
    c.rect(55, 19, 67, 24, pave[1])  # duct shadow
    c.rect(54, 13, 64, 15, steel[5])  # horizontal trunk top
    c.hline(54, 64, 13, cw[5])
    c.rect(54, 16, 61, 18, steel[3])  # horizontal trunk front
    c.hline(54, 61, 18, steel[1])
    for sx in (56, 60):
        c.vline(sx, 13, 18, steel[4])
    # Downward elbow curb into roof slab (x=60..65, y=13..22)
    c.rect(60, 13, 65, 16, cw[5])
    c.rect(60, 17, 65, 22, steel[4])
    c.vline(65, 13, 22, steel[1])
    c.hline(59, 66, 22, steel[2])

    # Central Rooftop Signboard Rear Steel A-Frame Bracing (x=72..151, y=10..17)
    for sx in range(74, 150, 14):
        # Concrete ballast block on roof
        c.rect(sx - 1, 10, sx + 2, 12, conc[5])
        c.hline(sx - 1, sx + 2, 12, conc[2])
        # Slanted steel angle-iron strut from ballast down to back of signboard
        for dy in range(5):
            c.set(sx, 12 + dy, steel[5])
            c.set(sx + 1, 12 + dy, steel[2])
            c.shadow(sx + 2, 12 + dy)

    # Right Rooftop Utility Penthouse Curb + 3 Split-AC Condensers (x=158..210)
    # Utility hatch house (x=158..175, y=8..22)
    c.rect(160, 21, 178, 24, pave[1])
    c.vline(176, 10, 23, pave[1])
    c.rect(158, 8, 175, 13, steel[5])
    c.hline(158, 175, 8, steel[2])
    c.hline(159, 174, 9, cw[5])
    c.hline(158, 175, 13, cw[5])
    c.rect(158, 14, 175, 21, conc[4])
    c.vline(158, 8, 21, conc[2])
    c.vline(175, 8, 21, conc[1])
    c.hline(158, 175, 21, conc[1])
    # Metal access door on utility curb
    c.rect(164, 15, 169, 20, steel[3])
    c.vline(164, 15, 20, steel[5])
    c.set(168, 18, kuro[1])

    # 3 Compact Split-AC Outdoor Units (x=181..208, y=13..22)
    for ax in (181, 191, 201):
        c.rect(ax + 1, 22, ax + 8, 23, pave[1])
        c.rect(ax, 13, ax + 6, 15, cw[5])
        c.hline(ax, ax + 6, 13, steel[3])
        c.rect(ax, 16, ax + 6, 21, cw[3])
        c.vline(ax + 6, 13, 21, steel[1])
        # Circular dark fan grille on front
        c.rect(ax + 1, 17, ax + 3, 19, kuro[2])
        c.set(ax + 2, 18, steel[4])
        c.vline(ax + 5, 17, 20, steel[2])
        c.hline(ax, ax + 6, 21, kuro[2])
    # Insulated refrigerant pipe tray connecting the 3 units
    c.hline(176, 207, 20, steel[4])

    # --- 3) Full-Width Warm Supermarket Signage Fascia (y=32..48, x=2..219) ---
    c.hline(2, 219, 32, cw[5])
    c.hline(2, 219, 33, steel[3])
    c.vline(2, 32, 48, red[2])
    c.vline(219, 32, 48, maple[0])

    # Tri-band supermarket fascia: Vermilion top (34..36), Cream acrylic body (37..43), Fresh Green ribbon (44..46)
    for x in range(3, 219):
        lit = 1 if x < 90 else (0 if x < 165 else -1)
        seam = (x % 16 == 0)
        for y in range(34, 37):
            c.set(x, y, red[3 if seam else max(2, min(4, 3 + lit))])
        for y in range(37, 44):
            if seam:
                c.set(x, y, cream[4])
            else:
                c.set(x, y, white[6] if (y in (37, 38) and lit >= 0) else cream[6 if lit >= 0 else 5])
        for y in range(44, 47):
            c.set(x, y, fol[3 if seam else max(3, min(5, 4 + lit))])
    c.hline(2, 219, 47, dw[1])
    c.hline(2, 219, 48, dw[0])

    # Left Fascia Sub-Signage: Fresh Leaf Badge + Stylized Subtext + "営業中" Pill (x=8..63)
    # Green leaf & orange fruit icon (x=9..15, y=38..42)
    c.rect(10, 39, 13, 42, org[4])
    c.set(10, 39, org[5]); c.set(13, 42, red[3])
    c.set(11, 38, fol[5]); c.set(12, 37, fol[5]); c.set(13, 38, fol[4])
    # Pixel sub-kanji blocks "生鮮・青果" (x=18..44, y=38..42)
    for gx in (18, 24, 32, 38):
        c.rect(gx, 38, gx + 3, 42, cha[2])
        c.set(gx + 1, 39, cream[6]); c.set(gx + 2, 41, cream[6])
    c.set(29, 40, red[3])
    # Warm green/orange "FRESH" / hours badge (x=48..62, y=38..42)
    c.rect(48, 38, 62, 42, fol[3])
    c.hline(49, 61, 39, white[6])
    c.hline(49, 58, 41, yel[5])

    # Right Fascia Sub-Signage: Subtext + Blue "P" Parking Sign (x=160..213)
    for gx in (162, 168, 176, 182, 188):
        c.rect(gx, 38, gx + 3, 42, cha[2])
        c.set(gx + 1, 39, cream[6]); c.set(gx + 2, 41, cream[6])
    c.set(173, 40, red[3])
    # Crisp Blue Parking Sign [P ->] (x=197..211, y=36..44)
    c.rect(197, 36, 211, 44, blue[3])
    c.hline(197, 211, 36, white[6]); c.hline(197, 211, 44, blue[1])
    c.vline(197, 36, 44, white[6]); c.vline(211, 36, 44, blue[1])
    # Letter 'P' (x=199..203, y=38..42)
    c.vline(199, 38, 42, white[6])
    c.hline(200, 202, 38, white[6]); c.hline(200, 202, 40, white[6])
    c.set(203, 39, white[6])
    # Right arrow '->' (x=205..209, y=40)
    c.hline(205, 209, 40, yel[5])
    c.set(208, 39, yel[5]); c.set(208, 41, yel[5])

    # --- 4) Stepped Central Supermarket Tower Signboard ("スーパー", x=67..156, y=16..47) ---
    # Right cast shadow of raised tower onto right parapet & fascia
    c.vline(157, 19, 46, maple[0])
    c.vline(158, 21, 31, pave[1])

    # 3/4 Top metal cap of tower sign (y=17..20, x=67..156)
    c.hline(68, 155, 17, maple[1])
    c.hline(67, 156, 18, red[5])
    c.hline(67, 156, 19, red[4])
    c.hline(67, 156, 20, cw[5])
    # 4 Overhead gooseneck sign floodlights (y=15..18)
    for lx in (78, 99, 124, 145):
        c.rect(lx - 1, 15, lx + 1, 16, steel[5])
        c.set(lx, 17, yel[5])
        c.hline(lx - 2, lx + 2, 21, yel[5])  # warm light wash at top of board

    # Framed crimson-vermilion billboard face (x=67..156, y=21..46)
    c.rect(67, 21, 156, 46, red[2])
    c.vline(67, 18, 46, red[4])
    c.vline(156, 18, 46, maple[0])
    c.hline(67, 156, 46, maple[0])
    # Inner cream/gold molded sign bezel (x=70..153, y=22..44)
    c.hline(70, 153, 22, cream[6])
    c.hline(70, 153, 44, yel[3])
    c.vline(70, 22, 44, cream[6])
    c.vline(153, 22, 44, yel[3])

    # Warm backlit vermilion sign interior (x=71..152, y=23..43)
    for y in range(23, 44):
        for x in range(71, 153):
            if y < 27:
                col = red[4] if ((x + y) % 5 != 0) else org[4]
            elif y < 37:
                col = red[3] if (x < 135) else red[2]
            else:
                col = red[2] if (x < 130) else maple[2]
            c.set(x, y, col)

    # Cheerful Fresh Apple / Sprout Supermarket Crest on left of sign (x=75..87, y=26..40)
    # White circular emblem backing
    for y in range(26, 41):
        for x in range(74, 89):
            dx = x - 81
            dy = y - 33
            d2 = dx * dx + dy * dy
            if d2 <= 38:
                c.set(x, y, cream[6] if dx + dy < 2 else cream[4])
            elif d2 <= 47:
                c.set(x, y, yel[4])
    # Crisp red/orange apple + twin green leaves inside crest
    for y in range(31, 38):
        for x in range(78, 85):
            if (y in (31, 37)) and (x in (78, 84)):
                continue
            c.set(x, y, red[4] if x < 82 and y < 35 else red[3])
    c.set(79, 32, white[6])  # apple shine
    c.set(81, 30, wood[3])   # stem
    c.set(79, 29, fol[5]); c.set(80, 29, fol[6])
    c.set(82, 29, fol[5]); c.set(83, 28, fol[4]); c.set(83, 29, fol[4])

    # Bold 14px Katakana "スーパー" (x=93..148, y=26..40) with 1px maple[0] drop shadow!
    katakana_glyphs = [
        # 'ス' (12w x 14h at x=93, y=26)
        (93, 26, [
            "##########..",
            "##########..",
            ".......###..",
            "......###...",
            ".....###....",
            "....####....",
            "...######...",
            "..###..###..",
            ".###....###.",
            "###......###",
            "##........##",
        ]),
        # 'ー' (9w x 3h at x=107, y=31)
        (107, 31, [
            "#########",
            "#########",
        ]),
        # 'パ' (13w x 14h at x=119, y=25)
        (119, 25, [
            ".........###.",
            ".........#.#.",
            ".........###.",
            "..###...###..",
            "..###...###..",
            ".###.....###.",
            ".###.....###.",
            "###.......###",
            "###.......###",
            "##.........##",
            "#...........#",
        ]),
        # 'ー' (9w x 3h at x=135, y=31)
        (135, 31, [
            "#########",
            "#########",
        ]),
    ]
    # First pass: 1px bottom-right shadow
    for gx, gy, rows in katakana_glyphs:
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "#":
                    c.set(gx + rx + 1, gy + ry + 1, maple[0])
    # Second pass: Crisp white[6] / cream[5] bold strokes
    for gx, gy, rows in katakana_glyphs:
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "#":
                    c.set(gx + rx, gy + ry, white[6] if ry < len(rows) - 2 else cream[5])

    # --- 5) Rich Split-Brick Piers & Ceramic Tile Facade (y=49..91, x=3..219) ---
    # Base ceramic tile upper transom frieze (y=49..54, x=3..219)
    for y in range(49, 55):
        for x in range(3, 220):
            if y == 49:
                c.set(x, y, cream[2])
            else:
                flute = (x % 3 == 0)
                c.set(x, y, kinari[3] if flute else cream[5 if x < 140 else 4])

    # Structural Split-Brick Piers: x=3..12, x=79..84, x=140..145, x=212..219 (y=49..90)
    piers = [(3, 12), (79, 84), (140, 145), (212, 219)]
    for px0, px1 in piers:
        for y in range(49, 89):
            course = (y - 49) // 3
            is_mortar_h = ((y - 49) % 3 == 2)
            offset = 3 if (course % 2 == 1) else 0
            for x in range(px0, px1 + 1):
                if x == 3:
                    c.set(x, y, brk[2])
                    continue
                if x == 219:
                    c.set(x, y, brk[0])
                    continue
                if x == px0:
                    c.set(x, y, brk[5] if not is_mortar_h else stone[4])
                    continue
                if x == px1:
                    c.set(x, y, brk[1])
                    continue
                is_mortar_v = ((x + offset) % 5 == 0)
                if is_mortar_h or is_mortar_v:
                    c.set(x, y, stone[3] if x < 160 else stone[2])
                else:
                    var = (x * 3 + course * 5) % 4
                    if var == 0:
                        c.set(x, y, aka[5] if x < 150 else aka[4])
                    elif var == 1:
                        c.set(x, y, brk[4])
                    else:
                        c.set(x, y, brk[3] if x > 150 else aka[4])
        # Concrete plinth base at bottom of each pier (y=89..91)
        c.hline(px0, px1, 89, stone[5])
        c.hline(px0, px1, 90, stone[3])
        c.hline(px0, px1, 91, stone[1])

    # Continuous sidewalk/foundation concrete apron across x=3..219, y=90..91
    c.hline(3, 219, 90, conc[4])
    c.hline(3, 219, 91, pave[1])

    # --- 6) LEFT BAY (x=13..78): Striped Produce Awning + Window + Sale Bins + Vending Machine ---
    # 6a) 3/4 Striped Green & Cream Fabric Awning (x=11..79, y=52..61)
    c.hline(11, 79, 52, steel[3])  # awning wall bar
    for y in range(53, 62):
        for x in range(11, 80):
            stripe = ((x - 11) // 4) % 2 == 0
            if y <= 58:
                # 3/4 sloped sunlit fabric plane
                shade = 0 if y < 57 else -1
                if stripe:
                    c.set(x, y, fol[5 + shade] if x < 55 else grn[4 + shade])
                else:
                    c.set(x, y, cream[6 + shade] if x < 55 else cream[5 + shade])
            elif y <= 60:
                # Vertical front valance
                c.set(x, y, grn[2] if stripe else cream[3])
            else:
                # Scalloped awning fringe at y=61
                if ((x - 11) % 4) in (1, 2):
                    c.set(x, y, grn[1] if stripe else cream[2])
    c.hline(12, 78, 62, dw[0])  # under-awning shadow

    # 6b) Illuminated Produce & Grocery Window (x=14..60, y=63..80)
    c.rect(14, 63, 60, 80, steel[4])  # aluminum window frame
    c.hline(14, 60, 80, steel[2])
    # 3 Window Panes: (15..29), (31..44), (46..59), y=64..79
    for wx0, wx1 in [(15, 29), (31, 44), (46, 59)]:
        # Warm supermarket interior ceiling glow + stocked shelves
        c.rect(wx0, 64, wx1, 79, cream[4])
        c.hline(wx0, wx1, 64, glass[2])
        c.hline(wx0 + 1, wx1 - 1, 65, yel[5])  # interior fluorescent tube!
        c.hline(wx0, wx1, 66, cream[5])
        # Interior grocery shelf rows (y=69..70, 73..74, 77..78)
        for sy, cols in [
            (69, [red[4], org[4], yel[4], fol[4], red[3]]),
            (73, [fol[5], grn[4], org[5], red[4], blue[4]]),
            (77, [cream[5], org[4], fol[4], yel[4], red[3]]),
        ]:
            c.hline(wx0, wx1, sy + 1, wood[3])
            for x in range(wx0 + 1, wx1):
                c.set(x, sy, cols[(x - wx0) % len(cols)])
        # Diagonal exterior glass reflection streak
        for d in range(4):
            c.set(wx0 + 1 + d, 68 - (d // 2), cw[5])
            c.set(wx0 + 2 + d, 72 - (d // 2), glass[6])

    # Hanging "SALE / 特売" Window Posters (x=18..23 and x=35..40, y=66..71)
    for px in (18, 35):
        c.rect(px, 66, px + 4, 71, yel[5])
        c.hline(px, px + 4, 66, red[4])
        c.hline(px + 1, px + 3, 68, red[3])
        c.hline(px + 1, px + 3, 70, red[3])

    # Lower tiled wall apron behind outdoor bins (x=13..61, y=81..89)
    c.rect(13, 81, 61, 89, cream[3])
    for y in range(82, 89, 2):
        c.hline(13, 61, y, stone[4])

    # 6c) Outdoor Slanted Produce Sale Racks (特売ワゴン, x=15..58, y=76..90)
    # Rack 1 (x=15..35): Mikan oranges & red apples + price cards
    # Rack 2 (x=37..57): Fresh cabbages, daikon radishes & greens + cardboard boxes below
    for rx0, rx1, mode in [(15, 35, "fruit"), (37, 57, "veg")]:
        # Slanted green steel tray frame (y=77..83)
        c.rect(rx0, 77, rx1, 83, grn[2])
        c.hline(rx0, rx1, 77, grn[4])
        c.hline(rx0, rx1, 83, fol[1])
        c.vline(rx0, 77, 90, steel[4])
        c.vline(rx1, 77, 90, steel[2])
        # Under-rack stacked cardboard stock boxes (y=84..89)
        c.rect(rx0 + 1, 84, rx1 - 1, 89, dw[1])
        for bx in (rx0 + 2, rx0 + 11):
            c.rect(bx, 85, bx + 7, 89, cedar[4])
            c.hline(bx, bx + 7, 85, cedar[5])
            c.hline(bx + 1, bx + 6, 87, red[3] if mode == "fruit" else grn[3])
            c.vline(bx + 7, 85, 89, wood[2])

        # Lush piled produce inside tray (y=77..82)
        if mode == "fruit":
            # Left half: Mikan tangerines, Right half: Glossy red apples
            for y in range(78, 83):
                for x in range(rx0 + 1, rx0 + 10):
                    c.set(x, y, org[5] if (x + y) % 3 == 0 else (org[4] if (x + y) % 2 == 0 else org[3]))
                c.set(rx0 + 10, y, wood[3])  # crate divider
                for x in range(rx0 + 11, rx1):
                    c.set(x, y, red[5] if (x + y) % 4 == 0 else (red[4] if (x + y) % 2 == 0 else red[2]))
        else:
            # Left half: Round green cabbages, Right half: White daikon roots with leafy tops
            for y in range(78, 83):
                for x in range(rx0 + 1, rx0 + 10):
                    c.set(x, y, fol[6] if (x + y) % 4 == 0 else (fol[4] if (x + y) % 2 == 0 else grn[3]))
                c.set(rx0 + 10, y, wood[3])
                for x in range(rx0 + 11, rx1):
                    if y <= 79:
                        c.set(x, y, fol[5] if x % 2 == 0 else fol[3])
                    else:
                        c.set(x, y, white[6] if x % 2 == 0 else white[4])

        # Crisp white/red "¥100 / 特売" pop-up price cards sticking up above produce (y=74..76)
        for tx in (rx0 + 4, rx0 + 14):
            c.rect(tx, 74, tx + 3, 76, white[6])
            c.hline(tx, tx + 3, 74, red[4])
            c.set(tx + 1, 75, red[3])

    # 6d) Classic Red & White Beverage Vending Machine (自販機, x=62..77, y=64..90)
    c.vline(78, 66, 90, pave[0])  # cast right shadow
    c.rect(62, 64, 77, 66, white[6])  # 3/4 top face
    c.hline(62, 77, 64, steel[4])
    c.rect(62, 67, 77, 89, white[5])  # main cabinet
    c.vline(62, 65, 89, white[6])
    c.vline(77, 65, 89, steel[2])
    c.rect(63, 67, 76, 69, red[4])    # red brand canopy header
    c.hline(65, 73, 68, white[6])
    # Illuminated drink sample case (x=64..75, y=70..78)
    c.rect(64, 70, 75, 78, navy[0])
    c.hline(64, 75, 74, steel[4])
    can_cols = [red[4], blue[4], grn[4], org[4], yel[5]]
    for idx_c, cx_can in enumerate(range(65, 75, 2)):
        cc = can_cols[idx_c % len(can_cols)]
        c.vline(cx_can, 71, 73, cc)
        c.vline(cx_can, 75, 77, can_cols[(idx_c + 2) % len(can_cols)])
    # Coin slot, glowing buttons & dark dispense slot
    c.hline(64, 75, 80, steel[4])
    c.set(73, 81, red[4]); c.set(74, 81, grn[4]); c.set(65, 81, yel[4])
    c.rect(65, 84, 74, 87, kuro[1])
    c.hline(65, 74, 84, steel[3])
    c.hline(62, 77, 89, kuro[1])

    # --- 7) CENTER BAY (x=85..139): Modern Entrance Marquee & Automatic Glass Doors ---
    # 7a) 3/4 Brushed Aluminum & Glass Skylight Canopy (x=83..141, y=52..59)
    c.rect(83, 52, 141, 56, glass[5])
    c.hline(83, 141, 52, steel[4])
    for rx in range(83, 142, 8):
        c.vline(rx, 52, 56, steel[5])
        if rx + 2 <= 140:
            c.set(rx + 2, 53, cw[5])
            c.set(rx + 3, 54, cw[5])
    c.hline(82, 142, 57, cw[5])     # front aluminum fascia highlight
    c.hline(82, 142, 58, steel[4])
    c.hline(83, 141, 59, kuro[1])   # canopy underside shadow

    # 7b) Automatic Sliding Glass Door Assembly (x=85..139, y=60..89)
    c.rect(85, 60, 139, 89, kuro[2])  # dark anodized aluminum frame
    # Upper glass transom (y=61..66) showing bright interior supermarket ceiling lights
    for tx0, tx1 in [(87, 102), (104, 120), (122, 137)]:
        c.rect(tx0, 61, tx1, 66, glass[3])
        c.hline(tx0 + 2, tx1 - 2, 62, yel[5])
        c.hline(tx0 + 1, tx1 - 1, 63, cream[5])
    # Automatic door header bar & black motion sensor pod (y=67..68)
    c.hline(85, 139, 67, steel[4])
    c.hline(85, 139, 68, kuro[1])
    c.rect(108, 67, 116, 68, kuro[0])
    c.set(112, 67, grn[5])  # active green sensor LED!

    # 4 Glass Door Panels: Left Sidelight (87..98), Left Door (100..111), Right Door (113..124), Right Sidelight (126..137)
    door_panes = [
        (87, 98, False),
        (100, 111, True),
        (113, 124, True),
        (126, 137, False),
    ]
    for dx0, dx1, is_sliding in door_panes:
        for y in range(69, 88):
            for x in range(dx0, dx1 + 1):
                # Warm illuminated checkout/aisle glow visible through upper/inner glass, cooler sky tint below
                if is_sliding and y < 78:
                    col = cream[4] if y < 73 else glass[4]
                elif y < 74:
                    col = glass[4]
                elif y < 83:
                    col = glass[3]
                else:
                    col = glass[2]
                # Crisp diagonal specular glass reflection
                diag = (x - dx0) + (y - 69)
                if diag in (5, 6, 14):
                    col = glass[6] if diag == 5 else glass[5]
                c.set(x, y, col)

        # Horizontal red/white/blue "自動ドア" safety decal band across y=79..80
        c.hline(dx0, dx1, 79, white[6])
        c.hline(dx0, dx1, 80, red[4] if is_sliding else blue[4])
        if is_sliding:
            c.rect(dx0 + 4, 78, dx0 + 7, 81, red[4])
            c.rect(dx0 + 5, 79, dx0 + 6, 80, white[6])
        # Stainless-steel bottom kickplate (y=88..89)
        c.hline(dx0, dx1, 88, steel[5])
        c.hline(dx0, dx1, 89, steel[3])

    # Center sliding door seam (x=112) with warm interior aisle glimpse
    c.vline(112, 69, 89, kuro[0])
    # Dark entrance welcome mat (x=98..126, y=90..92) + Twin yellow safety bollards
    c.rect(98, 90, 126, 92, tile[1])
    c.hline(99, 125, 91, tile[2])
    for bx in (86, 137):
        c.vline(bx, 83, 91, yel[5])
        c.vline(bx + 1, 83, 91, yel[3])
        c.hline(bx, bx + 1, 85, kuro[1])
        c.set(bx, 83, cw[5])

    # --- 8) RIGHT BAY (x=146..211): Polycarbonate Shelter + Window + Cart Corral + Bikes ---
    # 8a) 3/4 Translucent Polycarbonate Shelter Canopy (駐輪・カート屋根, x=145..214, y=53..61)
    c.hline(145, 214, 53, steel[4])
    for y in range(54, 60):
        for x in range(145, 215):
            rib = ((x - 145) % 6 == 0)
            if rib:
                c.set(x, y, steel[5] if y < 58 else steel[3])
            else:
                c.set(x, y, glass[6] if (y in (54, 55) and (x % 6 in (1, 2))) else (glass[5] if y < 58 else tile[4]))
    c.hline(145, 214, 60, steel[5])  # front gutter beam
    c.hline(145, 214, 61, tile[1])   # canopy shadow

    # 8b) Illuminated Grocery Display Window behind shelter (x=149..209, y=62..78)
    c.rect(149, 62, 209, 78, steel[4])
    for wx0, wx1 in [(150, 168), (170, 188), (190, 208)]:
        c.rect(wx0, 63, wx1, 77, cream[4])
        c.hline(wx0 + 1, wx1 - 1, 64, yel[5])
        # Interior stocked shelves
        for sy, sc in [(68, org[4]), (72, fol[4]), (76, blue[4])]:
            c.hline(wx0 + 1, wx1 - 1, sy, sc)
            c.hline(wx0 + 1, wx1 - 1, sy + 1, wood[3])
        for d in range(3):
            c.set(wx0 + 2 + d, 67 - (d // 2), cw[5])
    # Lower tiled wall behind carts & bikes (x=146..211, y=79..89)
    c.rect(146, 79, 211, 89, cream[3])
    for y in range(81, 89, 2):
        c.hline(146, 211, y, stone[4])

    # Slim steel shelter canopy posts at x=147, 179, 211 (y=60..90)
    for spx in (147, 179, 211):
        c.vline(spx, 60, 90, steel[5])
        c.vline(spx + 1, 60, 90, steel[2])

    # 8c) Stainless-Steel Nested Shopping-Cart Corral (カート置場, x=150..177, y=75..90)
    # Small blue "カート" plaque
    c.rect(150, 74, 156, 77, blue[3])
    c.hline(151, 155, 75, white[6])
    # Tubular stainless corral rail
    c.hline(150, 177, 80, cw[5])
    c.vline(150, 78, 90, steel[5])
    c.vline(177, 80, 90, steel[4])
    # 4 Nested wire shopping carts (x=152..175, y=78..90)
    for idx_cart, cx_c in enumerate(range(153, 170, 4)):
        # Red plastic push handle bar
        c.vline(cx_c, 78, 80, red[4])
        c.set(cx_c + 1, 78, red[5])
        # Gleaming 3/4 wire-mesh basket (cx_c+1 .. cx_c+6, y=79..85)
        for y in range(79, 86):
            for x in range(cx_c + 1, cx_c + 7):
                if y == 79:
                    c.set(x, y, cw[5])
                elif (x + y) % 2 == 0:
                    c.set(x, y, steel[5] if y < 83 else steel[4])
                elif y == 85:
                    c.set(x, y, steel[3])
        # Lower tubular undercarriage & swivel caster wheels (y=86..90)
        c.hline(cx_c + 1, cx_c + 6, 87, steel[4])
        c.set(cx_c + 1, 89, kuro[1]); c.set(cx_c + 1, 90, kuro[0])
        c.set(cx_c + 5, 89, kuro[1]); c.set(cx_c + 5, 90, kuro[0])

    # 8d) Two Parked Suburban Mama-Chari Bicycles (x=183..209, y=76..90)
    def draw_parked_bike(bx: int, frame_ramp: list[tuple[int, int, int, int]], bag_col: tuple[int, int, int, int]) -> None:
        # Rear wheel (bx..bx+4, y=83..90) & Front wheel (bx+6..bx+10, y=82..89)
        for wx, wy in [(bx, 84), (bx + 6, 83)]:
            c.rect(wx, wy, wx + 3, wy + 5, kuro[1])
            c.rect(wx + 1, wy + 1, wx + 2, wy + 4, steel[5])
            c.set(wx, wy, stone[4])  # rounded corner restore to wall
            c.set(wx + 3, wy, stone[4])
        # Step-through mama-chari frame
        c.set(bx + 2, 85, frame_ramp[4])
        c.set(bx + 3, 84, frame_ramp[4])
        c.set(bx + 4, 83, frame_ramp[5])
        c.set(bx + 5, 82, frame_ramp[5])
        c.vline(bx + 6, 78, 83, steel[5])  # head tube / stem
        # Saddle (bx+1..bx+3, y=81)
        c.hline(bx + 1, bx + 3, 81, wood[2])
        c.set(bx + 2, 82, steel[4])
        # Chrome handlebars (bx+4..bx+8, y=76..77)
        c.hline(bx + 4, bx + 8, 76, cw[5])
        c.set(bx + 4, 77, kuro[2]); c.set(bx + 8, 77, kuro[2])
        # Front wire basket + grocery bag peeking out (bx+6..bx+9, y=78..81)
        c.rect(bx + 6, 79, bx + 9, 81, steel[4])
        c.hline(bx + 7, bx + 8, 78, bag_col)

    draw_parked_bike(183, blue, cream[6])
    draw_parked_bike(197, red, fol[5])

    return c.save("jp-ogv2-bldg-supermarket.png")


# =============================================================================
# 3. jp-ogv2-bus-stop-sign.png (16x48, 1x3) - Classic Japanese Bus Stop Pole
# =============================================================================
def gen_bus_stop_sign() -> Path:
    c = Canvas(16, 48)
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]
    conc, pave = R["concrete"], R["pavement"]
    white, cream, glass = R["white"], R["cream"], R["glass"]
    blue, navy, red, yel, pnk = R["blue"], R["navy"], R["red"], R["yellow"], R["pink"]

    # --- 1) Grounded Base Shadow (bottom-right, y=43..47, x=4..15) ---
    for y in range(44, 48):
        for x in range(4, 15):
            if y == 47 and (x < 6 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 46 and x <= 13))
    for y in range(42, 46):
        c.shadow(13, y, inner=True)
        c.shadow(14, y, inner=False)

    # --- 2) Heavy Precast Concrete Pedestal Base (x=3..12, y=39..45) ---
    # 3/4 Sunlit circular/octagonal concrete top (y=39..41)
    c.hline(5, 10, 39, conc[3])
    c.hline(4, 11, 40, conc[6])
    c.set(10, 40, conc[5]); c.set(11, 40, conc[4])
    c.hline(3, 12, 41, conc[5])
    c.set(3, 41, conc[3]); c.set(4, 41, conc[6]); c.set(11, 41, conc[4]); c.set(12, 41, conc[2])
    # Steel pole mounting flange on top of concrete
    c.hline(6, 9, 40, steel[4])
    c.set(6, 40, steel[6]); c.set(9, 40, steel[2])

    # Shaded vertical concrete drum front (y=42..44, x=3..12)
    for y in range(42, 45):
        c.set(3, y, conc[2])
        c.set(4, y, conc[5] if y == 42 else conc[4])
        c.set(5, y, conc[4])
        c.set(6, y, conc[4] if y == 42 else conc[3])
        c.set(7, y, conc[3])
        c.set(8, y, conc[3] if y == 42 else conc[2])
        c.set(9, y, conc[2])
        c.set(10, y, conc[2] if y == 42 else conc[1])
        c.set(11, y, conc[1])
        c.set(12, y, pave[0])
    # Rounded bottom concrete rim (y=45)
    c.hline(4, 11, 45, pave[0])
    c.hline(5, 8, 45, conc[1])

    # --- 3) Cylindrical Painted Steel Pole (x=6..9, y=13..40) ---
    for y in range(13, 40):
        c.set(6, y, steel[5])
        c.set(7, y, cw[5] if y < 34 else steel[6])
        c.set(8, y, steel[3])
        c.set(9, y, steel[1])
    # Yellow/dark safety reflector band on lower shaft (y=34..35)
    c.set(6, 34, yel[5]); c.set(7, 34, yel[5]); c.set(8, 34, yel[3]); c.set(9, 34, kuro[2])
    c.set(6, 35, kuro[2]); c.set(7, 35, yel[4]); c.set(8, 35, kuro[1]); c.set(9, 35, kuro[0])

    # --- 4) 3/4 Framed Glass Timetable & Route Case (x=3..12, y=17..30) ---
    # 3/4 Top aluminum box ledge (y=17)
    c.hline(3, 11, 17, cw[5])
    c.set(3, 17, steel[5]); c.set(11, 17, steel[4]); c.set(12, 17, steel[2])
    # Left sunlit frame, right 3/4 depth side, and bottom sill
    c.vline(3, 18, 30, steel[5])
    c.vline(11, 18, 30, steel[3])
    c.vline(12, 18, 30, steel[1])
    c.hline(3, 12, 30, steel[1])
    c.hline(4, 10, 29, steel[4])

    # Glass-covered timetable sheet inside (x=4..10, y=18..28)
    c.rect(4, 18, 10, 28, white[6])
    # Blue municipal route header + red route badge (y=18..19)
    c.hline(4, 10, 18, blue[4])
    c.hline(4, 10, 19, blue[3])
    c.set(4, 18, red[4]); c.set(5, 18, red[4])
    c.set(4, 19, red[3]); c.set(5, 19, white[6])
    c.set(8, 18, white[6]); c.set(9, 18, white[6])
    # Weekend shaded column on right (x=9..10: Sat blue tint, Sun pink tint)
    c.vline(9, 20, 28, glass[6])
    c.vline(10, 20, 28, pnk[5])
    # Crisp horizontal schedule grid rows (y=21, 23, 25, 27)
    for ry in (21, 23, 25, 27):
        c.set(5, ry, navy[2])
        c.set(6, ry, steel[3])
        c.set(7, ry, navy[2])
        c.set(9, ry, blue[3])
    # Diagonal protective glass specular glint (top-left)
    c.set(4, 21, cw[5]); c.set(5, 20, cw[5]); c.set(4, 22, glass[6])

    # --- 5) Classic Round Japanese Bus Stop Sign Cap (x=2..13, y=1..13) ---
    # Top finial bolt & neck collar clamp
    c.hline(6, 8, 1, steel[5]); c.set(9, 1, steel[2])
    c.hline(5, 10, 13, steel[4]); c.set(5, 13, steel[5]); c.set(10, 13, steel[1])
    c.hline(6, 9, 14, steel[2])

    # 3/4 Right metallic rim thickness of the circular sign plate (x=13, y=4..10)
    for y in range(4, 11):
        c.set(13, y, steel[1] if y < 8 else steel[0])
    c.set(12, 3, steel[2]); c.set(12, 11, steel[0])

    # Main 11x11 circular sign disc centered at (7, 7), x=2..12, y=2..12
    for y in range(2, 13):
        for x in range(2, 13):
            dx = x - 7
            dy = y - 7
            d2 = dx * dx + dy * dy
            if d2 > 29:
                continue
            if d2 >= 20:
                # Metallic outer bezel ring (top-left sunlit -> bottom-right dark)
                if dx + dy < -2:
                    c.set(x, y, cw[5])
                elif dx + dy <= 2:
                    c.set(x, y, steel[5] if dy < 0 else steel[3])
                else:
                    c.set(x, y, steel[1])
            else:
                # Enamel bus-stop face: Royal-blue top & bottom caps + White center band
                if y <= 5:
                    c.set(x, y, blue[4] if x <= 7 else (blue[3] if x <= 9 else navy[2]))
                elif y <= 8:
                    c.set(x, y, white[6] if x <= 9 else white[4])
                else:
                    c.set(x, y, blue[3] if x <= 7 else (blue[2] if x <= 9 else navy[1]))

    # Top municipal emblem dot & Center miniature pixel bus / red-stripe icon
    c.set(7, 4, white[6])
    # Miniature red/white/glass bus silhouette in center white band (x=5..9, y=6..8)
    c.hline(5, 9, 6, red[4])
    c.set(5, 7, glass[5]); c.set(6, 7, glass[6])  # bus windshield
    c.set(7, 7, red[4]); c.set(8, 7, red[3]); c.set(9, 7, red[2])
    c.set(6, 8, kuro[2]); c.set(8, 8, kuro[2])    # bus wheels

    return c.save("jp-ogv2-bus-stop-sign.png")


# =============================================================================
# 4. jp-ogv2-door-machiya.png (48x48, 3x3) - Kyoto/Tokyo Machiya Koshi Entrance
# =============================================================================
def gen_door_machiya() -> Path:
    c = Canvas(48, 48)
    kawara, moss = R["kawara"], R["moss"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    yel, org, cream = R["yellow"], R["orange"], R["cream"]
    stone, flag, kuro = R["stone"], R["flagstone"], R["kuro"]
    fol, blue, navy = R["foliage"], R["blue"], R["navy"]

    # --- 1) Grounded Base Shadow & Right Eave Cast Shadow ---
    for x in range(1, 47):
        c.shadow(x, 47, inner=(2 <= x <= 45))
    c.shadow(0, 47, inner=False)
    c.shadow(47, 47, inner=False)
    for y in range(4, 47):
        c.shadow(47, y, inner=(y >= 12))

    # --- 2) Sloped Kawara Tiled Mini-Eave Overhang (小庇, y=1..13, x=0..46) ---
    # Timber wall-join flashing bar (y=1..2)
    c.hline(1, 46, 1, dw[1])
    c.hline(1, 46, 2, wood[4])
    c.hline(32, 46, 2, wood[3])

    # 3/4 Smoked-clay kawara tile courses (y=3..11, x=0..46)
    for y in range(3, 11):
        course_step = (y in (5, 8))
        for x in range(0, 47):
            if x == 0:
                c.set(x, y, kawara[2] if y < 8 else kawara[3])
                continue
            if x == 46:
                c.set(x, y, kawara[0])
                continue
            mod = x % 3
            lit_bias = 1 if x < 18 else (0 if x < 34 else -1)
            if mod == 1:
                # Rounded marugawara ridge roll
                idx = min(7, max(3, 5 + lit_bias + (1 if y in (4, 7, 10) else 0)))
                if course_step:
                    idx = max(2, idx - 2)
                c.set(x, y, kawara[idx])
            elif mod == 0:
                # Concave hiragawara pan
                idx = max(1, min(4, 3 + lit_bias - (1 if course_step else 0)))
                c.set(x, y, kawara[idx])
            else:
                # Shaded right side of ridge roll
                idx = max(1, min(3, 2 + lit_bias))
                c.set(x, y, kawara[idx])

    # Subtle Kyoto moss flecks on weathered tiles (echoing Gold tabako/teishoku refs)
    for mx, my, mc in [
        (8, 8, moss[4]), (9, 9, moss[3]), (10, 9, moss[2]),
        (34, 9, moss[3]), (35, 10, moss[2]),
    ]:
        c.set(mx, my, mc)

    # Round nokimarugawara eave-end tiles along y=11
    for x in range(0, 47):
        if x in (0, 46):
            c.set(x, 11, kawara[1] if x == 0 else kawara[0])
        elif x % 3 == 1:
            c.set(x, 11, kawara[6] if x < 32 else kawara[5])
        elif x % 3 == 0:
            c.set(x, 11, kawara[3] if x < 32 else kawara[2])
        else:
            c.set(x, 11, kawara[0])

    # Under-eave shadow cavity & protruding cedar rafter tails (垂木, y=12..13)
    c.rect(1, 12, 46, 13, dw[0])
    for rx in range(2, 45, 4):
        c.set(rx, 12, cedar[5] if rx < 30 else cedar[4])
        c.set(rx + 1, 12, wood[3])
        c.set(rx, 13, wood[2])
        c.set(rx + 1, 13, dw[1])

    # --- 3) Heavy Dark-Timber Outer Posts, Lintel & Transom (y=14..43, x=1..46) ---
    # Outer vertical machiya posts: Left x=1..5, Right x=42..46
    for y in range(14, 44):
        # Left post
        c.set(1, y, dw[1])
        c.set(2, y, wood[4] if y < 32 else wood[3])
        c.set(3, y, wood[3] if (y % 4 != 0) else wood[2])
        c.set(4, y, wood[2])
        c.set(5, y, dw[1])
        # Right post
        c.set(42, y, dw[2])
        c.set(43, y, wood[3] if y < 28 else wood[2])
        c.set(44, y, wood[2])
        c.set(45, y, dw[1])
        c.set(46, y, dw[0])

    # Wooden house nameplate (表札) mounted on left post (x=2..4, y=21..27)
    c.rect(2, 21, 4, 27, cedar[3])
    c.vline(3, 22, 26, cedar[6])
    c.set(3, 23, dw[2])
    c.set(3, 25, dw[2])

    # Upper lintel & kamoi beams (y=14..15 and y=19, x=5..42)
    c.hline(5, 42, 14, wood[4])
    c.hline(5, 42, 15, dw[2])
    c.hline(5, 42, 19, wood[4])
    c.hline(30, 42, 19, wood[3])

    # Fine vertical ranma transom lattice (欄間, y=16..18, x=6..41)
    for y in range(16, 19):
        for x in range(6, 42):
            if x % 2 == 0:
                c.set(x, y, dw[2] if y > 16 else dw[1])
            else:
                # Soft dimmed amber interior glow up under the transom
                c.set(x, y, org[3] if (14 <= x <= 34 and y == 17) else cha[4])

    # --- 4) Twin Sliding Dark-Timber Koshi Lattice Doors (格子引戸, y=20..43, x=6..41) ---
    # Left Leaf (x=6..23, front) & Right Leaf (x=24..41, recessed 1px with overlap shadow)
    for leaf_idx, (lx0, lx1) in enumerate([(6, 23), (24, 41)]):
        recess = (leaf_idx == 1)
        frame_hi = wood[3] if recess else wood[4]
        frame_mid = dw[3] if recess else wood[3]
        frame_lo = dw[1] if recess else dw[2]

        # Door outer frame stiles (2px left/right) & top/bottom rails
        c.rect(lx0, 20, lx1, 43, frame_mid)
        c.vline(lx0, 20, 43, dw[0] if recess else frame_hi)
        c.vline(lx0 + 1, 20, 43, frame_hi if recess else frame_mid)
        c.vline(lx1 - 1, 20, 43, frame_mid)
        c.vline(lx1, 20, 43, dw[1])
        c.hline(lx0 + 1, lx1 - 1, 20, frame_hi)
        c.hline(lx0 + 1, lx1 - 1, 21, frame_lo)

        # Backlit Shoji + Vertical Koshi Lattice Zone (y=22..35, inner 14px: lx0+2 .. lx1-2)
        ix0, ix1 = lx0 + 2, lx1 - 2
        cx_leaf = (ix0 + ix1) / 2.0
        for y in range(22, 36):
            for x in range(ix0, ix1 + 1):
                dx = x - ix0  # 0..13
                is_v_slat = dx in (2, 5, 8, 11)
                is_h_rail = y in (26, 31)
                if is_h_rail:
                    c.set(x, y, wood[3] if not recess else dw[3])
                elif is_v_slat:
                    # Crisp dark-timber koshi slat catching subtle warm interior rim light
                    near_glow = (24 <= y <= 30) and (dx in (5, 8))
                    c.set(x, y, wood[2] if near_glow else (dw[2] if not recess else dw[1]))
                else:
                    # Warm golden Kyoto lantern shoji glow (brightest center-upper, warm amber edges)
                    dist = abs(x - cx_leaf) * 0.85 + abs(y - 27.0) * 0.9
                    if recess:
                        dist += 1.2
                    if dist < 3.4:
                        col = cream[6]
                    elif dist < 5.6:
                        col = yel[5]
                    elif dist < 7.8:
                        col = yel[4]
                    elif dist < 9.8:
                        col = org[4]
                    else:
                        col = org[3]
                    c.set(x, y, col)

        # Molded waist rail (中桟, y=36..37)
        c.hline(lx0 + 1, lx1 - 1, 36, cedar[4] if not recess else wood[4])
        c.hline(lx0 + 1, lx1 - 1, 37, dw[2])

        # Lower Solid Cedar Waist Panels (腰板, y=38..42)
        mid_stile = lx0 + 8
        for y in range(38, 43):
            for x in range(ix0, ix1 + 1):
                if x in (mid_stile, mid_stile + 1):
                    c.set(x, y, frame_mid if x == mid_stile else frame_lo)
                elif y == 38:
                    c.set(x, y, dw[1])
                else:
                    plank = (x + (1 if recess else 0)) % 3
                    if plank == 0:
                        c.set(x, y, cedar[3] if not recess else wood[3])
                    elif plank == 1:
                        c.set(x, y, wood[4] if not recess else wood[3])
                    else:
                        c.set(x, y, wood[2])
        # Bottom rail & wooden track groove (y=43)
        c.hline(lx0, lx1, 43, dw[1])

    # Recessed oxidized-metal sliding door pulls (引手) near center meeting stiles
    c.rect(21, 29, 22, 31, kuro[1]); c.set(21, 30, yel[4])
    c.rect(25, 29, 26, 31, kuro[1]); c.set(25, 30, yel[3])

    # --- 5) Dressed Mikage Granite Threshold Step (敷石, y=44..46, x=1..46) ---
    for x in range(1, 47):
        if x in (15, 32):
            c.set(x, 44, stone[3])
            c.set(x, 45, stone[2])
        else:
            c.set(x, 44, stone[6] if x < 24 else stone[5])
            c.set(x, 45, stone[5] if x < 28 else stone[4])
        c.set(x, 46, stone[2] if x < 26 else stone[1])
    c.set(1, 44, stone[4]); c.set(46, 44, stone[2])
    c.set(1, 46, stone[1]); c.set(46, 46, stone[0])

    # --- 6) Glazed Blue Ceramic Planter Pot with Manicured Shrub (x=41..46, y=37..45) ---
    # Lush manicured green shrub crown (y=37..41)
    shrub_px = [
        (42, 37, fol[5]), (43, 37, fol[6]), (44, 37, fol[4]),
        (41, 38, fol[5]), (42, 38, fol[6]), (43, 38, fol[4]), (44, 38, fol[3]), (45, 38, fol[2]),
        (41, 39, fol[4]), (42, 39, fol[5]), (43, 39, fol[3]), (44, 39, fol[4]), (45, 39, fol[1]),
        (41, 40, fol[3]), (42, 40, fol[3]), (43, 40, fol[2]), (44, 40, fol[2]), (45, 40, fol[1]),
        (42, 41, fol[2]), (43, 41, wood[3]), (44, 41, fol[1]),
    ]
    for sx, sy, sc in shrub_px:
        c.set(sx, sy, sc)
    # Glazed cobalt-blue ceramic pot (y=42..45, x=41..45)
    c.hline(41, 45, 42, blue[5])
    c.set(45, 42, blue[3])
    for py in (43, 44):
        c.set(41, py, blue[4])
        c.set(42, py, blue[5] if py == 43 else blue[4])
        c.set(43, py, blue[3])
        c.set(44, py, blue[2])
        c.set(45, py, navy[1])
    c.hline(42, 44, 45, navy[0])

    return c.save("jp-ogv2-door-machiya.png")


# =============================================================================
# 5. jp-ogv2-door-noren.png (32x48, 2x3) - Traditional Shop Doorway with Noren
# =============================================================================
def gen_door_noren() -> Path:
    c = Canvas(32, 48)
    ibushi, kawara = R["ibushi"], R["kawara"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    straw, moss = R["straw"], R["moss"]
    navy, red, maple, white = R["navy"], R["red"], R["maple"], R["white"]
    yel, org, cream = R["yellow"], R["orange"], R["cream"]
    glass, cw = R["glass"], R["coolwhite"]
    stone, blue, kuro = R["stone"], R["blue"], R["kuro"]

    # --- 1) Grounded Base Shadow & Right Eave Cast Shadow ---
    for x in range(1, 31):
        c.shadow(x, 47, inner=(2 <= x <= 29))
    c.shadow(31, 47, inner=False)
    for y in range(4, 47):
        c.shadow(31, y, inner=(y >= 11))

    # --- 2) Compact Smoked-Tile Mini-Eave (小庇, y=2..9, x=1..30) ---
    c.hline(1, 30, 2, wood[3])
    c.hline(2, 29, 2, cedar[4])
    for y in range(3, 7):
        for x in range(1, 31):
            if x == 1:
                c.set(x, y, ibushi[3])
            elif x == 30:
                c.set(x, y, ibushi[0])
            else:
                mod = x % 3
                lit = 1 if x < 16 else 0
                if mod == 1:
                    c.set(x, y, ibushi[6 if (lit and y in (4, 6)) else (5 if lit else 4)])
                elif mod == 0:
                    c.set(x, y, ibushi[3 + lit])
                else:
                    c.set(x, y, ibushi[2 if lit else 1])
    # Round eave-end tiles (y=7) & cedar rafter tails (y=8..9)
    for x in range(1, 31):
        if x in (1, 30):
            c.set(x, 7, ibushi[1] if x == 1 else ibushi[0])
        elif x % 3 == 1:
            c.set(x, 7, ibushi[6] if x < 22 else ibushi[5])
        else:
            c.set(x, 7, ibushi[1])
    c.rect(2, 8, 29, 9, dw[0])
    for rx in range(3, 29, 4):
        c.set(rx, 8, cedar[5] if rx < 20 else cedar[4])
        c.set(rx + 1, 8, wood[3])
        c.set(rx, 9, wood[2])

    # --- 3) Warm Hinoki/Cedar Timber Doorframe (x=2..29, y=10..43) ---
    c.hline(2, 29, 10, cedar[4])
    c.hline(2, 29, 11, wood[2])
    for y in range(10, 44):
        # Left hinoki post (x=2..4)
        c.set(2, y, wood[1])
        c.set(3, y, cedar[5] if y < 32 else cedar[4])
        c.set(4, y, cedar[4] if y < 28 else wood[4])
        # Right hinoki post (x=27..29)
        c.set(27, y, wood[2])
        c.set(28, y, cedar[4] if y < 28 else cedar[3])
        c.set(29, y, wood[2])
        c.set(30, y, dw[0])

    # --- 4) Sliding Glass & Cedar Lattice Door (硝子格子引戸, y=13..43, x=5..26) ---
    # Drawn full height first so warm interior light naturally peeks through the noren slits!
    for leaf_idx, (lx0, lx1) in enumerate([(5, 15), (16, 26)]):
        recess = (leaf_idx == 1)
        c.rect(lx0, 12, lx1, 43, cedar[4] if not recess else cedar[3])
        c.vline(lx0, 12, 43, dw[1] if recess else cedar[5])
        c.vline(lx1, 12, 43, wood[2])

        # Upper & middle glazed glass lattice window (y=14..37, x=lx0+1 .. lx1-1)
        for y in range(14, 38):
            for x in range(lx0 + 1, lx1):
                is_v_bar = (x - lx0) in (3, 6, 8)
                is_h_bar = y in (26, 30, 34)
                if is_h_bar or is_v_bar:
                    c.set(x, y, cedar[4] if not recess else wood[4])
                else:
                    # Warm glowing restaurant interior mixed with cool exterior glass glints
                    diag = (x - lx0) + (y - 26)
                    if y < 26:
                        # Upper throat behind noren slits: warm inviting lantern light!
                        c.set(x, y, yel[5] if y < 21 else org[4])
                    elif diag in (3, 4):
                        c.set(x, y, cw[5] if diag == 3 else glass[5])
                    elif (x + y) % 5 == 0:
                        c.set(x, y, glass[4])
                    else:
                        c.set(x, y, yel[4] if y < 32 else (org[4] if not recess else org[3]))

        # Lower solid hinoki kick-boards (腰板, y=38..42)
        c.hline(lx0 + 1, lx1 - 1, 38, cedar[5] if not recess else cedar[4])
        for y in range(39, 43):
            for x in range(lx0 + 1, lx1):
                c.set(x, y, cedar[3] if (x % 2 == 0) else wood[4])
        c.hline(lx0, lx1, 43, dw[1])

    # Brass/darkwood sliding door pulls
    c.vline(14, 32, 33, kuro[1]); c.set(14, 32, yel[4])
    c.vline(17, 32, 33, kuro[1]); c.set(17, 32, yel[3])

    # --- 5) Bamboo Pole (y=12) & Draped Indigo/Vermilion Split Noren (y=13..25) ---
    # Iron bracket hooks & natural bamboo pole (暖簾棒, x=4..27, y=12)
    c.set(4, 12, kuro[2]); c.set(27, 12, kuro[1])
    for x in range(5, 27):
        c.set(x, 12, moss[4] if x in (9, 16, 22) else (straw[5] if x < 18 else straw[4]))

    # Cast shadow of hanging noren hem onto sliding door below (y=26)
    for x in range(5, 27):
        if x not in (12, 19):
            c.set(x, 26, dw[0])

    # 3 Split Noren Flaps: (5..11), (13..18), (20..26), joined at top loops y=13
    c.set(12, 13, dw[0]); c.set(19, 13, dw[0])
    flaps = [(5, 11), (13, 18), (20, 26)]
    for fx0, fx1 in flaps:
        fw = fx1 - fx0 + 1
        mid_x = (fx0 + fx1) // 2
        for y in range(13, 26):
            for x in range(fx0, fx1 + 1):
                dx = x - fx0
                # Soft draped cloth wave along bottom hem (y=25)
                if y == 25 and dx in (0, fw - 1):
                    continue
                # Cloth fold lighting (sunlit left fold -> mid -> shaded right edge)
                if y <= 21:
                    # Deep indigo dyed cotton upper body
                    if y == 13 and dx % 2 == 1:
                        col = navy[4]  # top rod sleeve loops
                    elif dx == 0:
                        col = navy[4] if y < 20 else navy[3]
                    elif dx == 1:
                        col = navy[3]
                    elif dx == fw - 1:
                        col = navy[1]
                    else:
                        col = navy[2]
                else:
                    # Bold vermilion-crimson lower accent border (y=22..25)!
                    if y == 22:
                        col = white[5] if (dx % 2 == 0) else red[4]  # crisp sashiko stitch line
                    elif dx == 0:
                        col = red[4]
                    elif dx == fw - 1:
                        col = maple[1]
                    elif y == 25:
                        col = maple[2]
                    else:
                        col = red[3] if dx < fw - 2 else red[2]
                c.set(x, y, col)

        # Crisp white dyed shop crest (家紋 / 染め抜き紋) in center of indigo zone (y=16..19)
        c.set(mid_x, 16, white[6])
        c.set(mid_x - 1, 17, white[6]); c.set(mid_x + 1, 17, white[5])
        c.set(mid_x - 1, 18, white[5]); c.set(mid_x + 1, 18, white[4])
        c.set(mid_x, 19, white[5])

    # Small vermilion seal stamp (落款) on upper-right of rightmost noren flap
    c.rect(24, 14, 25, 15, red[4])

    # --- 6) Small Glowing Chochin Paper Lantern on Left Post (提灯, x=0..5, y=12..23) ---
    c.hline(1, 3, 12, kuro[2])  # iron hanger arm
    c.hline(1, 4, 13, kuro[2]); c.set(2, 13, kuro[4])  # top lacquer cap
    lantern_rows = [
        (14, 1, [red[3], org[5], org[4], red[2]]),
        (15, 0, [red[2], org[4], yel[5], yel[5], org[4], red[2]]),
        (16, 0, [red[3], yel[4], red[2], cream[6], yel[5], org[3]]),
        (17, 0, [org[3], yel[5], cream[6], red[2], yel[5], red[2]]),
        (18, 0, [red[3], yel[5], red[2], cream[6], yel[4], org[3]]),
        (19, 0, [red[2], org[4], yel[5], yel[5], org[4], red[2]]),
        (20, 1, [red[2], org[3], org[4], red[1]]),
    ]
    for ly, lx_start, cols in lantern_rows:
        for dx, col in enumerate(cols):
            c.set(lx_start + dx, ly, col)
    c.hline(1, 4, 21, kuro[1]); c.set(2, 21, kuro[3])  # bottom lacquer cap
    c.set(2, 22, red[3])  # tiny crimson tassel
    # Warm golden lantern light spill onto adjacent left cedar post (x=4, y=15..19)
    for ly in range(15, 20):
        c.set(4, ly, cedar[6])

    # --- 7) Granite Threshold Step & Purifying Morijio Salt Cone (y=42..46) ---
    for x in range(1, 31):
        c.set(x, 44, stone[6] if x < 16 else stone[5])
        c.set(x, 45, stone[5] if x < 18 else stone[4])
        c.set(x, 46, stone[2] if x < 18 else stone[1])
    c.set(1, 46, stone[1]); c.set(30, 46, stone[0])
    # Tiny auspicious white morijio salt cone on blue saucer by right post (x=27..29, y=42..44)
    c.set(28, 42, white[6])
    c.set(27, 43, white[6]); c.set(28, 43, white[5]); c.set(29, 43, white[4])
    c.hline(27, 29, 44, blue[4])

    return c.save("jp-ogv2-door-noren.png")


# =============================================================================
# 6. jp-ogv2-fujidana.png (80x64, 5x4) - Park Wooden Wisteria Trellis & Bench
# =============================================================================
def gen_fujidana() -> Path:
    c = Canvas(80, 64)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    fol, grn, lawn, moss = R["foliage"], R["green"], R["lawn"], R["moss"]
    navy, pnk, white, ink = R["navy"], R["pink"], R["white"], R["ink"]
    stone, kuro = R["stone"], R["kuro"]

    # --- 1) Dappled Pergola Ground Shadow (y=48..61, x=6..77) ---
    for y in range(48, 62):
        for x in range(6, 78):
            # Rounded organic pergola ground shadow shifted slightly bottom-right
            dx = (x - 42.0) / 35.5
            dy = (y - 54.5) / 6.8
            d2 = dx * dx + dy * dy
            if d2 > 1.02:
                continue
            # Dappled sunlit openings near outer edge
            dapple = ((x * 5 + y * 9) % 13 == 0) and d2 > 0.55
            if dapple:
                continue
            c.shadow(x, y, inner=(d2 < 0.76))

    # --- 2) Back-Row Cedar Posts & Rear Crossbeam in 3/4 Depth (y=26..51) ---
    c.hline(14, 65, 27, dw[2])
    c.hline(14, 65, 28, dw[1])
    for rpx in (15, 61):
        for y in range(28, 50):
            c.set(rpx, y, dw[1])
            c.set(rpx + 1, y, wood[3] if y < 38 else wood[2])
            c.set(rpx + 2, y, wood[2] if y < 38 else wood[1])
            c.set(rpx + 3, y, dw[0])
        # Rear granite footing stone (y=49..51)
        c.hline(rpx - 1, rpx + 4, 49, stone[4])
        c.hline(rpx - 1, rpx + 4, 50, stone[2])
        c.hline(rpx - 1, rpx + 4, 51, stone[0])
    # Rear diagonal knee braces
    for i in range(5):
        c.set(18 + i, 32 - i, wood[2])
        c.set(61 - i, 32 - i, wood[2])

    # --- 3) Shaded Inner/Rear Tier of Hanging Wisteria Racemes (y=26..40) ---
    # Hanging under the interior pergola ceiling behind the front beam for rich 3D depth!
    rear_racemes = [
        (13, 27, 10, "violet"), (19, 27, 12, "pink"), (24, 27, 9, "violet"),
        (30, 27, 13, "violet"), (35, 27, 10, "pink"), (41, 27, 12, "violet"),
        (46, 27, 9, "pink"),    (52, 27, 13, "violet"), (57, 27, 10, "violet"),
        (65, 27, 11, "pink"),
    ]
    for rx, ry0, length, kind in rear_racemes:
        for dy in range(length):
            y = ry0 + dy
            half_w = 1 if dy < length - 3 else 0
            for ox in range(-half_w, half_w + 1):
                if kind == "violet":
                    col = navy[3] if (ox <= 0 and dy % 2 == 0) else (navy[2] if dy < length - 2 else ink[2])
                else:
                    col = pnk[3] if (ox <= 0 and dy % 2 == 0) else (pnk[2] if dy < length - 2 else ink[2])
                c.set(rx + ox, y, col)

    # --- 4) Shaded Park Wooden Bench Underneath (아래 벤치, x=23..56, y=43..56) ---
    # Bench iron/darkwood support uprights (x=26..27, 39..40, 52..53)
    for lx in (26, 39, 52):
        c.vline(lx, 43, 55, kuro[2])
        c.vline(lx + 1, 43, 55, kuro[1])
    # Slatted wooden backrest (y=43..46, x=24..55)
    for by in (43, 45):
        for x in range(24, 56):
            sun_patch = (27 <= x <= 35) or (43 <= x <= 47)
            c.set(x, by, cedar[5] if sun_patch else cedar[4])
            c.set(x, by + 1, wood[3] if sun_patch else wood[2])
        c.set(24, by, wood[1]); c.set(55, by, wood[0])

    # 3/4 Slatted Cedar Seat Plane (y=47..50, x=23..56)
    for y in range(47, 50):
        for x in range(23, 57):
            sun_patch = (25 <= x <= 37 and y <= 48) or (42 <= x <= 48 and y == 47)
            if y == 48 and x % 5 == 0:
                c.set(x, y, wood[3])  # subtle plank gap rhythm
            elif sun_patch:
                c.set(x, y, cedar[6] if y == 47 else cedar[5])
            else:
                c.set(x, y, cedar[4] if y == 47 else (wood[4] if x < 46 else wood[3]))
    # Seat front thickness lip (y=50) & cast-iron armrests
    c.hline(23, 56, 50, wood[1])
    c.hline(24, 38, 50, wood[2])
    c.vline(23, 46, 50, kuro[3]); c.vline(56, 46, 50, kuro[1])
    # Front bench legs & horizontal stretcher
    for fx in (25, 53):
        c.vline(fx, 51, 56, kuro[3])
        c.vline(fx + 1, 51, 56, kuro[1])
    c.hline(27, 52, 53, dw[1])

    # Scattered fallen pink/lavender wisteria petals on shaded ground
    for px_f, py_f, pcol in [
        (19, 55, pnk[4]), (21, 57, navy[5]), (31, 58, pnk[5]),
        (36, 56, navy[4]), (45, 58, pnk[4]), (50, 57, white[5]),
        (59, 55, navy[5]), (62, 57, pnk[4]),
    ]:
        c.set(px_f, py_f, pcol)

    # --- 5) Sturdy Front Cedar Posts, Climbing Vine Trunks & Pergola Beams ---
    # Front-Left Post (x=8..12) & Front-Right Post (x=67..71), y=24..56
    for idx_p, px in enumerate((8, 67)):
        for y in range(25, 56):
            c.set(px, y, wood[1])
            c.set(px + 1, y, cedar[5] if idx_p == 0 else cedar[4])
            c.set(px + 2, y, cedar[4] if (y % 5 != 0) else wood[4])
            c.set(px + 3, y, wood[3] if idx_p == 0 else wood[2])
            c.set(px + 4, y, wood[0])
        # Twisting woody wisteria vine stem spiraling up each front post!
        for y in range(26, 55):
            vx = px + 1 + int(((y // 3) + idx_p) % 3)
            if (y + idx_p) % 2 == 0:
                c.set(vx, y, cha[4] if vx <= px + 2 else cha[2])
                if y % 6 == 0:
                    c.set(vx - 1 if idx_p == 0 else vx + 1, y, fol[4] if idx_p == 0 else fol[3])

        # Dressed granite pillar base stones (束石, y=55..58)
        c.hline(px - 1, px + 5, 55, stone[5] if idx_p == 0 else stone[4])
        c.set(px - 1, 55, stone[6]); c.set(px + 5, 55, stone[3])
        c.hline(px - 1, px + 5, 56, stone[4] if idx_p == 0 else stone[3])
        c.hline(px - 1, px + 5, 57, stone[2] if idx_p == 0 else stone[1])
        c.hline(px - 1, px + 5, 58, stone[0])

    # Front diagonal cedar knee braces (方杖, y=26..32)
    for i in range(6):
        c.set(13 + i, 32 - i, cedar[4]); c.set(13 + i, 33 - i, wood[2])
        c.set(66 - i, 32 - i, cedar[3]); c.set(66 - i, 33 - i, wood[1])

    # Exposed outer pergola crossbeams & notched cedar beam ends (x=2..77, y=14..26)
    # Upper/back crossbeam tips peeking out on left & right of canopy
    c.rect(4, 13, 8, 15, cedar[4]); c.hline(4, 8, 15, wood[1])
    c.rect(71, 13, 75, 15, wood[3]); c.hline(71, 75, 15, wood[0])
    # Main front cedar header beam (桁, x=2..77, y=24..26)
    c.hline(3, 76, 24, cedar[5])
    c.hline(45, 76, 24, cedar[4])
    c.hline(2, 77, 25, wood[4])
    c.hline(45, 77, 25, wood[3])
    c.hline(3, 76, 26, wood[1])
    # Bright end-grain notches at left/right beam ends
    c.rect(2, 24, 3, 25, cedar[6])
    c.rect(76, 24, 77, 25, wood[2])

    # --- 6) Lush Clustered 3/4 Green Wisteria Leaf Canopy (y=2..24, x=4..75) ---
    # Exposed wooden trellis slats in small outer gaps before leaf clusters overlap
    for y in range(7, 24, 4):
        c.hline(6, 73, y, wood[2])
    for x in range(7, 74, 6):
        c.vline(x, 6, 24, cedar[4] if x < 42 else wood[3])

    # Multi-layered leaf mound clusters (mc-c-city-tree-keyaki cluster grammar: NO flat box!)
    mounds = [
        # Back-top crown mounds
        (17, 9, 8.0, 5.2, 1),
        (29, 7, 9.0, 5.5, 1),
        (41, 6, 9.5, 5.5, 1),
        (53, 7, 9.0, 5.5, 0),
        (64, 9, 8.0, 5.0, 0),
        # Mid-trellis lush mounds
        (11, 15, 7.5, 5.5, 1),
        (23, 14, 9.0, 6.0, 1),
        (36, 13, 9.5, 6.2, 1),
        (48, 14, 9.5, 6.0, 0),
        (60, 14, 8.5, 5.8, 0),
        (69, 16, 7.0, 5.2, -1),
        # Front-eave overlapping leaf clusters
        (15, 20, 7.8, 4.5, 1),
        (28, 20, 8.8, 4.8, 1),
        (41, 20, 9.2, 4.8, 0),
        (54, 20, 8.8, 4.8, 0),
        (65, 20, 7.5, 4.5, -1),
    ]
    for mx, my, rx_m, ry_m, bias in mounds:
        ix0 = max(4, int(mx - rx_m - 1))
        ix1 = min(75, int(mx + rx_m + 1))
        iy0 = max(2, int(my - ry_m - 1))
        iy1 = min(24, int(my + ry_m + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - mx) / rx_m
                dy = (y - my) / ry_m
                # Organic ruffled leaf-cluster silhouette (deterministic 2-3px tufts)
                ruffle = 0.14 if (((x // 2) * 7 + (y // 2) * 11) % 5 in (0, 2)) else -0.06
                d2 = dx * dx + dy * dy
                if d2 > 1.0 + ruffle:
                    continue
                if d2 > 0.78 + ruffle:
                    # Outer cluster rim / deep leaf-pocket shadow between mounds
                    if dx + dy < -0.25:
                        col = fol[3] if bias >= 0 else fol[2]
                    elif dy > 0.35 or dx > 0.45:
                        col = fol[0] if y > 18 else fol[1]
                    else:
                        col = fol[2]
                else:
                    # Sunlit upper-left crown -> mid leaf pocket -> lower crevice
                    illum = -(dx * 0.75 + dy * 0.85) + (0.18 * bias)
                    tuft = ((x // 2 + y) % 3 == 0)
                    if illum > 0.48:
                        col = fol[6] if tuft else fol[5]
                    elif illum > 0.12:
                        col = fol[5] if tuft else fol[4]
                    elif illum > -0.22:
                        col = lawn[3] if tuft else fol[3]
                    else:
                        col = fol[2] if tuft else fol[1]
                c.set(x, y, col)

    # Protruding front cedar rafter ends peeking cleanly along y=23..24 between front leaf tufts
    for rx in range(9, 72, 7):
        c.rect(rx, 23, rx + 1, 24, cedar[6] if rx < 45 else cedar[5])
        c.set(rx + 2, 24, wood[2])

    # Blooming wisteria flower clusters nestled on the sunlit 3/4 canopy top (y=6..19)
    top_blooms = [
        (16, 11, "violet"), (25, 9, "pink"), (34, 11, "violet"),
        (43, 8, "violet"),  (49, 13, "pink"), (57, 10, "violet"),
        (64, 13, "pink"),   (21, 16, "violet"), (39, 16, "pink"), (54, 17, "violet"),
    ]
    for bx, by, bkind in top_blooms:
        if bkind == "violet":
            pts = [
                (0, 0, white[6]), (1, 0, navy[5]), (-1, 1, navy[5]),
                (0, 1, navy[4]), (1, 1, navy[4]), (2, 1, navy[3]),
                (0, 2, navy[4]), (1, 2, navy[3]),
            ]
        else:
            pts = [
                (0, 0, white[6]), (1, 0, pnk[5]), (-1, 1, pnk[5]),
                (0, 1, pnk[4]), (1, 1, pnk[3]), (2, 1, pnk[2]),
                (0, 2, pnk[4]), (1, 2, pnk[3]),
            ]
        for ox, oy, bcol in pts:
            c.set(bx + ox, by + oy, bcol)

    # --- 7) Cascading Foreground Wisteria Flower Racemes (藤の花房, y=22..41) ---
    # 15 lush pendulous flower cones draping over the front cedar beam in alternating violet & pink-lilac!
    front_racemes = [
        (7,  23, 12, "violet"),
        (12, 22, 15, "pink"),
        (17, 23, 11, "violet"),
        (21, 22, 16, "violet"),
        (26, 23, 13, "pink"),
        (31, 22, 17, "violet"),
        (36, 23, 12, "pink"),
        (40, 22, 16, "violet"),
        (45, 23, 14, "pink"),
        (50, 22, 17, "violet"),
        (55, 23, 12, "violet"),
        (59, 22, 15, "pink"),
        (64, 23, 11, "violet"),
        (68, 22, 14, "pink"),
        (73, 23, 11, "violet"),
    ]
    for rx, ry0, length, kind in front_racemes:
        # Green stem & calyx cap where raceme emerges from foliage
        c.set(rx, ry0 - 1, fol[5] if rx < 45 else fol[4])
        c.set(rx - 1, ry0, fol[4]); c.set(rx + 1, ry0, fol[2])

        for dy in range(length):
            y = ry0 + dy
            prog = dy / float(max(1, length - 1))  # 0.0 top -> 1.0 tip
            if prog < 0.28:
                w_left, w_right = -2, 2
            elif prog < 0.62:
                w_left, w_right = -1, 1
            elif prog < 0.85:
                w_left, w_right = -1, 0
            else:
                w_left, w_right = 0, 0

            for ox in range(w_left, w_right + 1):
                # Ruffled individual pea-blossom florets along the cone
                if abs(ox) == 2 and (dy % 2 == 1):
                    continue
                floret_hi = (ox <= 0) and ((dy + abs(ox)) % 2 == 0)
                if prog >= 0.9:
                    # Delicate pale unopened bud tip
                    col = pnk[5] if kind == "pink" else white[5]
                elif kind == "violet":
                    if ox < 0 or (ox == 0 and floret_hi and prog < 0.45):
                        col = white[6] if (dy <= 1 and ox < 0) else navy[5]
                    elif ox == 0:
                        col = navy[4] if floret_hi else navy[3]
                    else:
                        col = navy[3] if dy % 2 == 0 else ink[2]
                else:
                    if ox < 0 or (ox == 0 and floret_hi and prog < 0.45):
                        col = white[6] if (dy <= 1 and ox < 0) else pnk[5]
                    elif ox == 0:
                        col = pnk[4] if floret_hi else pnk[3]
                    else:
                        col = pnk[2] if dy % 2 == 0 else ink[2]
                c.set(rx + ox, y, col)

    return c.save("jp-ogv2-fujidana.png")


def main() -> None:
    funcs = [
        gen_ball_net,
        gen_bldg_supermarket,
        gen_bus_stop_sign,
        gen_door_machiya,
        gen_door_noren,
        gen_fujidana,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
