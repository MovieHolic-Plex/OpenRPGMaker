#!/usr/bin/env python3
"""BoTW 2D Open-World Pilot — Batch 2: Great Plateau 3/4 Limestone Cliffs, 45° Corners, Cave Arch & Waterfall.

Carbon 4 Medium (`gemini-4-carbon`, `medium`) pixel-art generator locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, strict binary alpha 0|255).

Outputs (24 PNGs + 3x live 12x8 2-tier diorama `_qa_b2_assembled_3x.png`):
  1. Top Plateau Grass-Over-Limestone Rims (8 x 16x16 opaque):
     `rim_nw.png`, `rim_n.png`, `rim_ne.png`, `rim_w.png`, `rim_e.png`, `rim_sw.png`, `rim_s.png`, `rim_se.png`
  2. 2-Tile Tall Sculpted Stratified Limestone Cliff Faces (6 x 16x16 opaque):
     `face_top_l.png`, `face_top_m.png`, `face_top_r.png`, `face_bot_l.png`, `face_bot_m.png`, `face_bot_r.png`
  3. 45° Organic Diagonal Cliff Corners (4 x 16x16 RGBA, transparent outside diagonal rock edge):
     `diag_sw_top.png`, `diag_sw_bot.png`, `diag_se_top.png`, `diag_se_bot.png`
  4. Cliff-Punched Cave Entrance Arch (1 x 32x32 opaque):
     `cave_arch.png`
  5. 3/4 Waterfall Cascade (3 x 16x16; top & mid opaque, splash RGBA with transparent bottom/outer edges):
     `waterfall_top.png`, `waterfall_mid.png`, `waterfall_splash.png`
  6. Weathered Plateau Stone Stairs (2 x 16x16 opaque):
     `stair_top.png`, `stair_bot.png`
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(WORKSPACE / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/botw_pilot/b2_cliffs"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for name, cols in raw.items():
        out[name] = [
            (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols
        ]
    return out


R = _load_ramps()


def rc(name: str, idx: int) -> RGBA:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


class Grid:
    """Strict palette-locked RGBA pixel buffer (binary alpha 0 or 255)."""

    def __init__(self, w: int, h: int, fill: RGBA = CLEAR) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[fill for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        return self.px[max(0, min(self.h - 1, y))][max(0, min(self.w - 1, x))]

    def crop(self, x0: int, y0: int, w: int, h: int) -> Grid:
        sub = Grid(w, h, CLEAR)
        for y in range(h):
            for x in range(w):
                sub.px[y][x] = self.get(x0 + x, y0 + y)
        return sub

    def crop16(self, tx: int, ty: int) -> Grid:
        return self.crop(tx * 16, ty * 16, 16, 16)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        return im


# ============================================================================
# Calm Walkable Highland Grass (`hyrule-steppe` lawn[3] calm base, periodic 16)
# ============================================================================

def paint_hyrule_turf(g: Grid) -> None:
    """Warm sunlit BoTW highland grass matching `hyrule-steppe` (`lawn[3]` base)."""
    base = rc("lawn", 3)   # #4b8c3c calm highland grass base
    dark = rc("lawn", 2)   # #3d7b39 subtle woven turf blade shade
    lite = rc("lawn", 4)   # #5c9c3d sunlit woven turf blade

    for y in range(g.h):
        for x in range(g.w):
            g.set(x, y, base)

    dark_clusters = ((2, 3, 2), (10, 5, 2), (6, 9, 2), (13, 11, 2), (3, 14, 2))
    lite_clusters = ((3, 2, 2), (11, 4, 2), (7, 8, 2), (1, 12, 2), (9, 13, 2))

    for ty in range(0, g.h, 16):
        for tx in range(0, g.w, 16):
            for cx, cy, cw in dark_clusters:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, dark)
            for cx, cy, cw in lite_clusters:
                for dx in range(cw):
                    g.set(tx + ((cx + dx) % 16), ty + cy, lite)


# ============================================================================
# 1. Top Plateau Grass-Over-Limestone Rims (8 x 16x16 opaque)
# ============================================================================

PROF_N: tuple[int, ...] = (1, 1, 0, 0, 0, 1, 2, 1, 1, 0, 0, 1, 2, 1, 0, 1)
PROF_S: tuple[int, ...] = (1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 2, 1, 0, 0, 1, 1)
PROF_W: tuple[int, ...] = (1, 1, 0, 0, 1, 2, 1, 0, 0, 1, 2, 1, 1, 0, 1, 1)
PROF_E: tuple[int, ...] = (1, 0, 0, 1, 1, 2, 1, 0, 1, 2, 1, 0, 0, 1, 1, 1)


def build_plateau_rims() -> dict[str, Grid]:
    """Sculpt unified 48x48 Great Plateau top rim -> 8 seamless 16x16 rim_* tiles.
    Features organic overhanging grass tuft scallops (`lawn[4]`, `lawn[5]`, `moss[2]`)
    over subtle pale sun-bleached limestone caprock edges (`straw[4]`, `kinari[2]`, `earth[3]`)
    with ZERO dashed-fence artifacts along `rim_s`!
    """
    g = Grid(48, 48, rc("lawn", 3))
    paint_hyrule_turf(g)

    outer_ao = rc("lawn", 1)      # #2f6a36 grounded outer grass AO
    rim_shadow = rc("stone", 1)   # #4a3a52 dark limestone rim line
    turf_shadow = rc("lawn", 0)   # #163428 deep turf overhang line
    cap_pale = rc("straw", 4)     # #cabe7c sun-bleached straw-buff limestone edge
    cap_kin = rc("kinari", 2)     # #b8a49e pale weathered limestone edge
    cap_earth = rc("earth", 3)    # #9c7a5a warm ochre-limestone rim
    tuft_hi = rc("lawn", 5)       # #73b83e sunlit highland grass crest
    tuft_lit = rc("lawn", 4)      # #5c9c3d lit grass scallop
    tuft_base = rc("lawn", 3)     # #4b8c3c calm grass body
    tuft_shd = rc("lawn", 2)      # #3d7b39 shaded lower grass blade
    tuft_moss = rc("moss", 2)     # #566432 warm olive-moss grass brink

    # 1) Sculpt N, W, E outer plateau shoulders with rounded NW/NE corners
    for y in range(48):
        wy = PROF_W[y % 16] if y < 42 else 1
        ey = PROF_E[y % 16] if y < 42 else 1
        for x in range(48):
            nx = PROF_N[x % 16]
            dn = y - (1 + nx)
            dw = x - (1 + wy)
            de = (45 - ey) - x

            c_nw = (dn + dw) - 3 if (x < 10 and y < 10) else 999
            c_ne = (dn + de) - 3 if (x > 37 and y < 10) else 999
            d = min(dn, dw, de, c_nw, c_ne)

            if d < -1:
                pass
            elif d == -1:
                g.set(x, y, outer_ao)
            elif d == 0:
                if de <= min(dn, dw):
                    g.set(x, y, rim_shadow if (y % 4 != 1) else turf_shadow)
                else:
                    g.set(x, y, rim_shadow if ((x + y) % 4 == 0) else turf_shadow)
            elif d == 1:
                # Subtle glimpse of pale limestone caprock under overhanging grass tufts
                if de <= min(dn, dw):
                    g.set(x, y, cap_earth if (y % 6 in (2, 3)) else tuft_moss)
                elif dn <= dw:
                    g.set(x, y, cap_pale if (x % 7 in (2, 3)) else tuft_hi)
                else:
                    g.set(x, y, cap_kin if (y % 7 in (2, 3)) else tuft_hi)
            elif d == 2:
                if de <= min(dn, dw):
                    if y % 3 != 0:
                        g.set(x, y, tuft_moss if y % 2 == 0 else tuft_lit)
                elif dn <= dw:
                    if x % 4 != 0:
                        g.set(x, y, tuft_lit if x % 2 == 0 else tuft_hi)
                else:
                    if y % 4 != 0:
                        g.set(x, y, tuft_lit if y % 2 == 0 else tuft_hi)

    # 2) Sculpt Organic South Cliff Brink (`y = 44..47` -> `rim_sw`, `rim_s`, `rim_se` `y = 12..15`)
    #    100% continuous organic scalloped grass brink (ZERO vertical cream teeth poking into rim_s!)
    #    with only subtle 1px warm straw-limestone edge glints at y=47 (`y=15`)!
    brink_wave: tuple[int, ...] = (
        45, 45, 46, 46, 45, 44, 44, 45, 46, 46, 45, 44, 45, 46, 46, 45,
    )
    for x in range(3, 45):
        xm = x % 16
        by = brink_wave[xm]  # 44, 45, or 46
        g.set(x, by, tuft_hi if xm in (1, 2, 5, 6, 10, 11, 14) else tuft_lit)
        if by == 44:
            g.set(x, 45, tuft_lit)
            g.set(x, 46, tuft_base)
            g.set(x, 47, tuft_moss if xm == 5 else tuft_shd)
        elif by == 45:
            g.set(x, 46, tuft_lit if xm % 2 == 0 else tuft_base)
            g.set(x, 47, tuft_moss if xm % 3 != 0 else tuft_shd)
        else:
            # by == 46: shallow grass scallop — subtle warm moss/straw brink edge at y=47
            g.set(x, 47, cap_pale if xm in (3, 9) else tuft_moss)

    # Chamfered / Rounded SW corner turn (`x = 0..5, y = 41..47`) -> seamlessly feeds BOTH
    # `face_top_l` (at x=1..5) AND `diag_sw_top` (chamfered 3/4 SW corner)!
    sw_corner_x = {42: 1, 43: 1, 44: 1, 45: 2, 46: 2, 47: 2}
    for y in range(42, 48):
        cx = sw_corner_x[y]
        for gx in range(cx):
            # Keep calm periodic background turf outside corner
            pass
        g.set(cx, y, outer_ao if y < 45 else turf_shadow)
        g.set(cx + 1, y, rim_shadow if y in (44, 47) else turf_shadow)
        g.set(cx + 2, y, cap_pale if y in (45, 47) else tuft_hi)
        if cx + 3 <= 5:
            g.set(cx + 3, y, tuft_lit if y >= 45 else tuft_base)

    # Chamfered / Rounded SE corner turn (`x = 42..47, y = 41..47`) -> seamlessly feeds BOTH
    # `face_top_r` AND `diag_se_top`!
    se_corner_x = {42: 46, 43: 46, 44: 46, 45: 45, 46: 45, 47: 45}
    for y in range(42, 48):
        cx = se_corner_x[y]
        g.set(cx, y, outer_ao if y < 45 else turf_shadow)
        g.set(cx - 1, y, rim_shadow)
        g.set(cx - 2, y, cap_earth if y in (45, 47) else tuft_moss)
        if cx - 3 >= 42:
            g.set(cx - 3, y, cap_kin if y == 47 else tuft_lit)

    return {
        "rim_nw": g.crop16(0, 0),
        "rim_n": g.crop16(1, 0),
        "rim_ne": g.crop16(2, 0),
        "rim_w": g.crop16(0, 1),
        "rim_e": g.crop16(2, 1),
        "rim_sw": g.crop16(0, 2),
        "rim_s": g.crop16(1, 2),
        "rim_se": g.crop16(2, 2),
    }


# ============================================================================
# 2. 2-Tile Tall Sculpted Stratified Great Plateau Limestone Cliff Wall (48x32)
# ============================================================================

def build_limestone_wall() -> tuple[Grid, dict[str, Grid]]:
    """Build 48x32 Great Plateau pale-buff weathered limestone wall with authentic
    horizontal-stepped sedimentary limestone strata blocks, offset vertical weathering
    fissures, overhanging highland grass tufts, and crevice moss cushions (ZERO X-crosshatch!).
    """
    wall = Grid(48, 32, rc("stone", 5))
    paint_hyrule_turf(wall)

    # Great Plateau Pale-Buff Weathered Limestone Ramps (`kinari`, `straw`, `cream`, `earth`, `stone`, `concrete`)
    l_abyss = rc("stone", 0)      # #2b203f deepest under-overhang & grounded foot shadow
    l_deep = rc("stone", 1)       # #4a3a52 deep vertical crack & bedding undercut
    l_crack = rc("concrete", 1)   # #544c68 cool weathered limestone joint
    l_shd_d = rc("stone", 2)      # #6d6363 dark weathered rock shadow
    l_shd_w = rc("cream", 1)      # #857466 warm olive-buff shaded rock
    l_shd = rc("stone", 3)        # #928484 cool-buff right block facet
    l_earth = rc("earth", 3)      # #9c7a5a warm ochre-buff lower bed
    l_earth_l = rc("earth", 4)    # #a98866 sunlit warm tan limestone
    l_mid_g = rc("stone", 4)      # #aa9a94 weathered grey-buff midtone
    l_mid_c = rc("concrete", 4)   # #b0aaa6 cool pale weathered limestone
    l_mid_w = rc("cream", 2)      # #ab9a78 golden-buff limestone midtone
    l_kin_m = rc("kinari", 2)     # #b8a49e warm pale rose-buff limestone
    l_mid_l = rc("stone", 5)      # #c4b8ac core sunlit pale limestone slab
    l_con_l = rc("concrete", 5)   # #cdc8ba crisp weathered limestone face
    l_straw = rc("straw", 4)      # #cabe7c sun-warmed straw-buff caprock
    l_crm_l = rc("cream", 3)      # #cdbd92 sunlit cream-buff block face
    l_kin_l = rc("kinari", 3)     # #d6c4b4 bright pale-buff limestone plane
    l_stn_hi = rc("stone", 6)     # #dcd4c4 bright pale cream-stone facet
    l_crm_hi = rc("cream", 4)     # #e4d6a8 sunlit limestone shelf highlight
    l_straw_hi = rc("straw", 5)   # #e4dca4 sun-bleached straw cap highlight
    l_apex = rc("cream", 5)       # #f2e8c4 brightest sun-bleached caprock apex

    m_dark = rc("moss", 1)        # #3a4526 damp crevice moss shadow
    m_mid = rc("moss", 2)         # #566432 crevice moss cushion
    m_lit = rc("moss", 3)         # #768644 sunlit moss tuft

    # Authentic Great Plateau stepped horizontal limestone strata courses (periodic mod 16):
    # Course 0 (y = 3..10):  Upper sun-bleached caprock slabs (vertical joints at xm = 6, 13)
    # Course 1 (y = 11..18): Massive middle pale-buff limestone blocks (vertical joints at xm = 2, 10)
    # Course 2 (y = 19..25): Weathered lower-mid warm buff/ochre slabs (vertical joints at xm = 5, 14)
    # Course 3 (y = 26..29): Grounded base limestone plinth blocks (vertical joints at xm = 1, 9)
    bed_y1: tuple[int, ...] = (10, 10, 10, 11, 11, 11, 10, 9, 9, 9, 10, 10, 10, 11, 11, 10)
    bed_y2: tuple[int, ...] = (19, 19, 18, 18, 18, 19, 20, 20, 20, 19, 18, 18, 19, 19, 20, 19)
    bed_y3: tuple[int, ...] = (25, 26, 26, 26, 25, 25, 25, 26, 26, 25, 25, 25, 26, 26, 25, 25)

    for y in range(32):
        for x in range(48):
            xm = x % 16
            b1 = bed_y1[xm]
            b2 = bed_y2[xm]
            b3 = bed_y3[xm]

            # Determine active sedimentary stratum course & block local coordinates `(bx, bw)`
            if y <= b1:
                course = 0
                # Blocks: [14..5] (w=8, seam at 6), [7..12] (w=6, seam at 13)
                if xm == 6 or xm == 13:
                    is_vjoint = True
                    bx, bw = 0, 1
                elif 7 <= xm <= 12:
                    is_vjoint = False
                    bx, bw = xm - 7, 6
                else:
                    is_vjoint = False
                    bx, bw = (xm - 14) % 16, 8
                by_top, by_bot = 3, b1
            elif y <= b2:
                course = 1
                # Blocks: [3..9] (w=7, seam at 10), [11..1] (w=7, seam at 2)
                if xm == 2 or xm == 10:
                    is_vjoint = True
                    bx, bw = 0, 1
                elif 3 <= xm <= 9:
                    is_vjoint = False
                    bx, bw = xm - 3, 7
                else:
                    is_vjoint = False
                    bx, bw = (xm - 11) % 16, 7
                by_top, by_bot = b1 + 1, b2
            elif y <= b3:
                course = 2
                # Blocks: [6..13] (w=8, seam at 14), [15..4] (w=6, seam at 5)
                if xm == 5 or xm == 14:
                    is_vjoint = True
                    bx, bw = 0, 1
                elif 6 <= xm <= 13:
                    is_vjoint = False
                    bx, bw = xm - 6, 8
                else:
                    is_vjoint = False
                    bx, bw = (xm - 15) % 16, 6
                by_top, by_bot = b2 + 1, b3
            else:
                course = 3
                # Base plinth blocks: [2..8] (w=7, seam at 9), [10..0] (w=7, seam at 1)
                if xm == 1 or xm == 9:
                    is_vjoint = True
                    bx, bw = 0, 1
                elif 2 <= xm <= 8:
                    is_vjoint = False
                    bx, bw = xm - 2, 7
                else:
                    is_vjoint = False
                    bx, bw = (xm - 10) % 16, 7
                by_top, by_bot = b3 + 1, 29

            if is_vjoint:
                # Weathered vertical rock fissure between limestone blocks
                col = l_abyss if y in (b1, b2, b3, 29) else (l_deep if y > 7 else l_shd_d)
            elif y == by_bot:
                # Crisp dark horizontal bedding seam / undercut below each limestone course
                col = l_deep if bx >= bw - 2 else (l_crack if course == 1 else l_shd_d)
            elif y == by_top and course > 0:
                # Sunlit protruding 3/4 top ledge of lower limestone block!
                if course == 1:
                    col = l_apex if bx <= 2 else (l_crm_hi if bx <= bw - 2 else l_kin_l)
                elif course == 2:
                    col = l_crm_hi if bx <= 2 else (l_kin_l if bx <= bw - 2 else l_mid_l)
                else:
                    col = l_kin_l if bx <= 2 else l_mid_l
            else:
                # Planar 3D block shading (left bevel sunlit -> broad calm face -> right edge shaded)
                if course == 0:
                    if bx == 0:
                        col = l_straw_hi if y <= 6 else l_crm_hi
                    elif bx <= 2:
                        col = l_crm_hi if y <= 6 else l_crm_l
                    elif bx == bw - 1:
                        col = l_shd_w
                    else:
                        col = l_straw if (xm in (0, 1, 8, 9)) else l_kin_l
                elif course == 1:
                    if bx == 0:
                        col = l_stn_hi if y <= by_top + 3 else l_kin_l
                    elif bx <= 2:
                        col = l_kin_l if y <= by_top + 2 else l_con_l
                    elif bx == bw - 1:
                        col = l_shd
                    elif bx == bw - 2 and y >= by_bot - 2:
                        col = l_mid_g
                    else:
                        col = l_mid_l if (xm < 10) else l_kin_m
                elif course == 2:
                    if bx == 0:
                        col = l_crm_l
                    elif bx <= 2:
                        col = l_mid_w if y > by_top + 2 else l_kin_m
                    elif bx == bw - 1:
                        col = l_shd_w
                    else:
                        col = l_mid_c if (xm in (7, 8, 9)) else (l_earth_l if xm in (0, 1) else l_mid_w)
                else:
                    if bx == 0:
                        col = l_mid_w
                    elif bx == bw - 1:
                        col = l_shd_d
                    else:
                        col = l_earth if (xm in (3, 4, 12, 13)) else l_shd

            # Fine weathered micro-fissure notch inside one wide block per module (subtle, non-diagonal!)
            if course == 1 and xm == 6 and by_top + 2 <= y <= by_bot - 1:
                col = l_shd if y < by_bot - 1 else l_shd_d
            elif course == 2 and xm == 10 and by_top + 2 <= y <= by_bot - 1:
                col = l_shd_w

            # Soft moss cushions tucked onto horizontal bedding ledges!
            if y == b1 and xm in (7, 8):
                col = m_dark
            elif y == b1 + 1 and xm in (7, 8, 9):
                col = m_lit if xm == 7 else (m_mid if xm == 8 else m_dark)
            elif y == b2 + 1 and xm in (15, 0):
                col = m_lit if xm == 15 else m_mid

            if y == 29:
                col = l_deep if xm % 5 != 3 else l_shd_d

            wall.set(x, y, col)

    # Overhanging highland grass tuft scallops + sun-bleached caprock brow at y=0..4 (`face_top_*`)
    # Continuous green overhanging turf scallops (`th = 1..4`) with pale sun-bleached limestone
    # caprock gleaming right underneath the overhang (ZERO vertical cream teeth poking up into rim_s!)
    tuft_h: tuple[int, ...] = (2, 2, 1, 2, 3, 4, 3, 2, 1, 2, 3, 4, 2, 1, 2, 2)
    for x in range(2, 46):
        xm = x % 16
        th = 2 if x in (2, 3, 44, 45) else tuft_h[xm]
        for y in range(th):
            if y == 0:
                c = m_mid if xm in (2, 8, 13) else (rc("lawn", 4) if xm in (1, 4, 6, 10, 15) else rc("lawn", 3))
            elif y == th - 1:
                c = m_mid if (xm % 3 == 0) else rc("lawn", 1)
            else:
                c = rc("lawn", 2) if y >= 2 else rc("lawn", 4)
            wall.set(x, y, c)

        # Crisp undercut shadow directly under grass blades + gleaming pale limestone caprock ledge below!
        wall.set(x, th, l_abyss if xm % 4 != 2 else l_deep)
        if th <= 2:
            wall.set(x, th + 1, l_apex if xm in (2, 3, 8, 13) else l_crm_hi)
            if th == 1:
                wall.set(x, th + 2, l_straw if xm % 2 == 0 else l_crm_l)
        elif th == 3:
            wall.set(x, 4, l_straw_hi if xm % 2 == 0 else l_straw)

    # Grounded cliff foot shadow, tiny pale limestone scree cobbles & meadow grass blades (y=30..31)
    foot_pat = (0, 1, 2, 1, 0, 1, 0, 1, 2, 1, 0, 1, 1, 0, 2, 1)
    for x in range(2, 45):
        fp = foot_pat[x % 16]
        if fp == 2:
            wall.set(x, 29, l_deep)
            wall.set(x, 30, l_kin_l if x % 2 == 0 else l_mid_l)
            wall.set(x, 31, l_abyss)
        elif fp == 1:
            wall.set(x, 30, l_abyss)
            wall.set(x, 31, rc("lawn", 2))
        else:
            wall.set(x, 30, l_abyss)
            wall.set(x, 31, rc("lawn", 1))

    # Sculpted 3D Left Limestone Buttress (`face_top_l` / `face_bot_l`, x=0..5)
    left_edge = (
        2, 2, 2, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1,
        1, 0, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 2, 2, 2,
    )
    left_bw = (
        2, 2, 3, 3, 4, 4, 5, 4, 3, 4, 4, 5, 5, 4, 3, 4,
        4, 5, 5, 4, 4, 3, 4, 5, 4, 4, 3, 3, 3, 2, 2, 2,
    )
    bg_l = Grid(16, 32, rc("lawn", 3))
    paint_hyrule_turf(bg_l)
    for y in range(32):
        le = left_edge[y]
        bw = left_bw[y]
        for gx in range(le):
            wall.set(gx, y, bg_l.get(gx, y))
        if y < 3:
            wall.set(le, y, rc("lawn", 0))
            wall.set(le + 1, y, rc("lawn", 4))
        else:
            wall.set(le, y, l_deep if y < 24 else l_abyss)
            is_shelf = y in (3, 11, 19, 26)
            is_crev = y in (10, 18, 25)
            for dx in range(1, bw):
                if is_crev:
                    c = l_deep if dx > 1 else l_abyss
                elif is_shelf:
                    c = l_apex if dx <= 2 else l_crm_hi
                elif dx == 1:
                    c = l_crm_hi if y < 18 else l_kin_l
                elif dx == 2:
                    c = l_kin_l if y < 22 else l_crm_l
                elif dx == bw - 1:
                    c = l_shd
                else:
                    c = l_mid_l if y < 22 else l_mid_w
                wall.set(le + dx, y, c)
        if y == 31:
            wall.set(le, 31, rc("lawn", 1))

    # Sculpted 3D Right Limestone Buttress + Grounded Cast Shadow (`face_top_r` / `face_bot_r`, x=42..47)
    right_edge = (
        45, 45, 45, 46, 46, 46, 47, 46, 45, 45, 46, 47, 47, 46, 45, 45,
        46, 47, 47, 46, 45, 45, 46, 47, 46, 45, 45, 45, 45, 45, 45, 45,
    )
    right_bw = (
        2, 2, 3, 3, 4, 4, 5, 4, 3, 4, 5, 5, 4, 4, 3, 4,
        5, 5, 4, 4, 3, 4, 5, 4, 4, 3, 3, 3, 3, 2, 2, 2,
    )
    bg_r = Grid(16, 32, rc("lawn", 3))
    paint_hyrule_turf(bg_r)
    for y in range(32):
        re = right_edge[y]
        bw = right_bw[y]
        for gx in range(re + 1, 48):
            wall.set(gx, y, rc("lawn", 1) if y >= 7 else bg_r.get(gx - 32, y))
        if y < 3:
            wall.set(re, y, rc("lawn", 0))
            wall.set(re - 1, y, m_mid)
        else:
            wall.set(re, y, l_abyss)
            is_crev = y in (10, 18, 25)
            is_shelf = y in (11, 19, 26)
            for dx in range(1, bw):
                if is_crev:
                    c = l_abyss if dx == 1 else l_deep
                elif is_shelf and dx >= 2:
                    c = l_mid_l
                elif dx == 1:
                    c = l_deep
                elif dx == 2:
                    c = l_shd_d
                else:
                    c = l_shd if y < 19 else l_shd_w
                wall.set(re - dx, y, c)

    faces = {
        "face_top_l": wall.crop16(0, 0),
        "face_top_m": wall.crop16(1, 0),
        "face_top_r": wall.crop16(2, 0),
        "face_bot_l": wall.crop16(0, 1),
        "face_bot_m": wall.crop16(1, 1),
        "face_bot_r": wall.crop16(2, 1),
    }
    return wall, faces


# ============================================================================
# 3. 45° Organic Diagonal Cliff Corners (4 x 16x16 RGBA, ZERO flower-pot lean!)
# ============================================================================

def build_diagonal_corners(wall: Grid) -> dict[str, Grid]:
    """True 3/4 45° octagonal-mesa limestone corners (`diag_sw_top/bot`, `diag_se_top/bot`).

    3D Geometry Fix (eliminating v1's upside-down trapezoid/flower-pot lean):
    - In 3/4 view of a 45°-chamfered vertical cliff wall:
      1) The outer vertical rock tangent (`x = 1..2` on SW, `x = 13..14` on SE) drops **vertically**
         down through `diag_*_top` (`y = 0..13`, matching the cliff's vertical wall height at the
         western/eastern tangent, with organic craggy outer rock cutouts so `x=0..2` is transparent RGBA!),
         while the **overhanging grass brink** on `diag_*_top` (`y = 0..6`) ALSO angles down at 45°
         from `(x=2, y=0)` -> `(x=8, y=4)` before joining `face_top_m`!
      2) Then from `(x = 2, y = 14)` (`diag_*_top` bottom) through `(x = 3..15, y = 16..30)` (`diag_*_bot`),
         the **cliff base** sweeps along a **TRUE 45° (`1:1` pixel slope!)** stepped limestone crag foot
         into `face_bot_m`'s base at `(x = 15, y = 30..31)`, with 100% binary transparent (`alpha = 0`)
         pixels outside the 45° rock foot!
    """
    l_abyss = rc("stone", 0)
    l_deep = rc("stone", 1)
    l_shd_d = rc("stone", 2)
    l_shd_w = rc("cream", 1)
    l_shd = rc("stone", 3)
    l_mid_w = rc("cream", 2)
    l_kin_m = rc("kinari", 2)
    l_mid_l = rc("stone", 5)
    l_straw = rc("straw", 4)
    l_crm_l = rc("cream", 3)
    l_kin_l = rc("kinari", 3)
    l_crm_hi = rc("cream", 4)
    l_apex = rc("cream", 5)
    m_mid = rc("moss", 2)
    m_lit = rc("moss", 3)

    # --- SW 45° Diagonal Cliff Corner (`diag_sw_top` + `diag_sw_bot`, 16x32) ---
    sw = Grid(16, 32, CLEAR)
    # Notice: vertical craggy buttress tangent (x_left = 1..2) across y=0..13, then TRUE 45° (1:1 slope!)
    # base sweep `2 -> 3 -> 4 -> 5 -> 6 -> 7 -> 8 -> 9 -> 10 -> 11 -> 12 -> 13 -> 14 -> 15` across y=14..31!
    sw_x_left: tuple[int, ...] = (
        # diag_sw_top (y = 0..15): vertical craggy western rock tangent + start of 45° base turn at y=13..15
        2, 2, 1, 1, 1, 2, 2, 1, 1, 1, 2, 2, 2, 3, 3, 4,
        # diag_sw_bot (y = 16..31): TRUE 45° (1:1 slope!) craggy limestone foot into (x=15, y=30..31)!
        4, 5, 6, 7, 8, 8, 9, 10, 11, 12, 12, 13, 14, 14, 15, 15,
    )
    # 45° beveled top grass brink across `diag_sw_top` (`x = 2..15`): drops from y=1 at x=2 down to y=5 at x=8..10
    # and blends back to `face_top_m`'s tuft height at x=14..15 so the TOP brink also reads 45°-chamfered!
    sw_turf_drop: tuple[int, ...] = (
        0, 0, 2, 3, 4, 4, 5, 5, 5, 4, 4, 3, 3, 2, 2, 2,
    )

    for y in range(32):
        xl = sw_x_left[y]
        for x in range(xl, 16):
            base_c = wall.get(16 + x, y)
            dx = x - xl
            td = sw_turf_drop[x]

            if y < td:
                # 45°-angled overhanging plateau grass shoulder on top of `diag_sw_top`!
                if dx == 0:
                    c = rc("lawn", 0)
                elif y == 0 and x <= 8:
                    c = rc("lawn", 3) if x >= 4 else rc("lawn", 5)
                elif y == td - 1:
                    c = m_mid if x % 3 == 0 else rc("lawn", 1)
                elif y == td - 2:
                    c = rc("lawn", 4) if (x % 2 == 0) else rc("lawn", 5)
                else:
                    c = rc("lawn", 3) if (x + y) % 3 != 0 else rc("lawn", 4)
            elif y == td and x <= 13:
                # Crisp dark undercut shadow + sun-bleached caprock gleam along the 45° grass brink!
                c = l_deep if dx == 0 else (l_apex if (x in (3, 4, 7)) else l_abyss)
            elif y == td + 1 and x <= 12 and dx >= 1:
                c = l_apex if dx <= 2 else l_straw
            elif dx == 0:
                # Outer crag silhouette & grounded 45° diagonal cliff-foot AO shadow!
                if y >= 14:
                    c = l_abyss
                else:
                    c = l_deep if y % 5 != 0 else l_abyss
            elif dx == 1 and y >= 15:
                # Grounded 45° diagonal base contact & sunlit rock toe!
                if y >= 29:
                    c = l_abyss
                elif y % 4 == 1:
                    c = m_mid  # tiny moss tuft at diagonal cliff foot!
                else:
                    c = l_deep if y >= 24 else l_kin_l
            elif x <= 9 and y < 22:
                # Sculpted SW-facing 45°-angled limestone bevel facet (sunlit warm buff-cream planes,
                # stepped down-right `+1px` per `2px` so horizontal strata visibly bend around the 45° corner!)
                bent_y = y - ((10 - x) // 2)
                if bent_y in (9, 17):
                    c = l_deep
                elif bent_y in (10, 18):
                    c = l_apex if dx <= 2 else l_crm_hi
                elif dx == 1:
                    c = l_apex if y < 12 else l_crm_hi
                elif dx == 2:
                    c = l_kin_l if y < 16 else l_crm_l
                elif x == 9:
                    # Crisp vertical corner ridge separating 45° SW facet from South cliff face!
                    c = l_crm_hi if bent_y < 15 else l_kin_l
                else:
                    c = l_crm_l if bent_y < 14 else l_kin_m
            else:
                if y == 31 and x == 15:
                    c = rc("lawn", 1)
                else:
                    c = base_c

            sw.set(x, y, c)

    # --- SE 45° Diagonal Cliff Corner (`diag_se_top` + `diag_se_bot`, 16x32) ---
    se = Grid(16, 32, CLEAR)
    se_x_right: tuple[int, ...] = (
        # diag_se_top (y = 0..15): vertical craggy eastern rock tangent + start of 45° base turn at y=13..15
        13, 13, 14, 14, 14, 13, 13, 14, 14, 14, 13, 13, 13, 12, 12, 11,
        # diag_se_bot (y = 16..31): TRUE 45° (1:1 slope!) craggy limestone foot into (x=0, y=30..31)!
        11, 10, 9, 8, 7, 7, 6, 5, 4, 3, 3, 2, 1, 1, 0, 0,
    )
    se_turf_drop: tuple[int, ...] = (
        2, 2, 2, 3, 3, 4, 4, 5, 5, 5, 4, 4, 3, 2, 0, 0,
    )

    for y in range(32):
        xr = se_x_right[y]
        for x in range(0, xr + 1):
            base_c = wall.get(16 + x, y)
            dx = xr - x
            td = se_turf_drop[x]

            if y < td:
                if dx == 0:
                    c = rc("lawn", 0)
                elif y == 0 and x >= 7:
                    c = rc("lawn", 3) if x <= 11 else m_mid
                elif y == td - 1:
                    c = rc("lawn", 1)
                elif y == td - 2:
                    c = m_lit if x % 2 == 0 else rc("lawn", 4)
                else:
                    c = rc("lawn", 3) if (x + y) % 3 != 0 else rc("lawn", 2)
            elif y == td and x >= 2:
                c = l_abyss
            elif y == td + 1 and x >= 3 and dx >= 1:
                c = l_mid_w if dx <= 2 else l_straw
            elif dx == 0:
                c = l_abyss
            elif dx == 1 and y >= 15:
                c = l_abyss if y >= 27 else l_deep
            elif x >= 6 and y < 22:
                # Shaded SE-facing 45°-angled limestone bevel facet (away from top-left sun!)
                bent_y = y - ((x - 5) // 2)
                if bent_y in (9, 17):
                    c = l_abyss
                elif bent_y in (10, 18):
                    c = l_mid_l if dx >= 2 else l_shd
                elif x == 6:
                    # Corner ridge catching soft edge light before turning into SE shade!
                    c = l_mid_l if bent_y < 14 else l_mid_w
                elif dx == 1:
                    c = l_deep if y > 12 else l_shd_d
                else:
                    c = l_shd if bent_y < 15 else l_shd_w
            else:
                if y == 31 and x == 0:
                    c = rc("lawn", 1)
                else:
                    c = base_c

            se.set(x, y, c)

    return {
        "diag_sw_top": sw.crop16(0, 0),
        "diag_sw_bot": sw.crop16(0, 1),
        "diag_se_top": se.crop16(0, 0),
        "diag_se_bot": se.crop16(0, 1),
    }


# ============================================================================
# 4. Cliff-Punched Cave Entrance Arch (`cave_arch.png`, 32x32 opaque)
# ============================================================================

def build_cave_arch(wall: Grid) -> Grid:
    """32x32 (2x2 tiles) carved limestone cave arch replacing 2x2 of `face_top_m + face_bot_m`."""
    cave = Grid(32, 32, rc("stone", 4))
    for y in range(32):
        for x in range(32):
            cave.set(x, y, wall.get(16 + (x % 16), y))

    void_core = rc("kuro", 0)     # #14121f deepest vaulted cave void (ZERO #000000!)
    void_mid = rc("ink", 0)       # #1a1226 deep plum-indigo cave interior
    void_rim = rc("stone", 0)     # #2b203f cave soffit & mouth shadow
    arch_dark = rc("stone", 1)    # #4a3a52 mortar & recessed rock brow
    arch_shd = rc("stone", 2)     # #6d6363 shaded arch block
    arch_cool = rc("concrete", 2) # #706a80 3/4 inner right limestone jamb bounce light
    arch_cool_l = rc("concrete", 3)  # #908a94 upper inner jamb bounce rim
    arch_mid = rc("stone", 4)     # #aa9a94 weathered grey-buff arch block
    arch_warm = rc("cream", 2)    # #ab9a78 warm golden-buff voussoir
    arch_lit = rc("kinari", 3)    # #d6c4b4 sunlit limestone voussoir
    arch_hi = rc("cream", 4)      # #e4d6a8 sunlit keystone & left jamb bevel
    arch_apex = rc("cream", 5)    # #f2e8c4 brightest top-left arch keystone highlight

    flr_hi = rc("straw", 4)       # #cabe7c sunlit threshold stepping stone
    flr_lit = rc("earth", 3)      # #9c7a5a rocky cave threshold earth
    flr_mid = rc("earth", 1)      # #7e5c44 mid threshold dirt-stone
    flr_shd = rc("soil", 1)       # #44282a receding cave floor shadow
    flr_deep = rc("soil", 0)      # #2a1a24 inner threshold shadow

    ivy_dark = rc("foliage", 1)   # #163428 deep vine shadow
    ivy_mid = rc("foliage", 3)    # #2f6a36 emerald cave ivy leaf
    ivy_lit = rc("foliage", 4)    # #4b8c3c sunlit ivy tendril
    ivy_tip = rc("foliage", 5)    # #73b83e bright ivy tip

    for y in range(4, 32):
        for x in range(3, 29):
            dx = x - 15.5
            if y < 18:
                dy = (18 - y) * 1.05
                r_sq = dx * dx + dy * dy
            else:
                flare = (y - 18) * 0.09
                eff_dx = max(0.0, abs(dx) - flare)
                r_sq = eff_dx * eff_dx

            # 1) Deep Vaulted Cave Opening (`r_sq < 49`, roughly x=9..22, y=10..31)
            if r_sq < 49.0 and y >= 10:
                if y >= 26:
                    # Deep receding rocky cave threshold floor (`y = 26..31`)!
                    depth = 31 - y  # 5 (inner) .. 0 (front threshold)
                    if depth >= 5:
                        c = void_mid if abs(dx) < 4.5 else void_rim
                    elif depth == 4:
                        c = flr_deep if (x % 3 != 0) else void_rim
                    elif depth == 3:
                        c = flr_shd if (x not in (14, 17)) else arch_shd
                    elif depth == 2:
                        c = flr_mid if (x % 4 != 1) else arch_mid
                    elif depth == 1:
                        c = flr_lit if (x in (11, 12, 15, 16, 19, 20)) else flr_mid
                    else:
                        c = flr_hi if (x in (12, 16)) else (flr_lit if x % 2 == 0 else flr_mid)
                    # Top-left sunlight casts left jamb shadow diagonally across threshold floor!
                    if dx < -2.5 + (30 - y) * 0.7 and y <= 30:
                        c = void_rim if y <= 28 else flr_shd
                    cave.set(x, y, c)
                else:
                    # 3/4 inner right arch wall thickness (`dx > 4.2`) vs deep cave vault void
                    if dx > 4.3 and y >= 13:
                        if y in (17, 22):
                            c = arch_dark
                        elif dx > 5.4:
                            c = arch_cool_l if y < 20 else arch_cool
                        else:
                            c = arch_dark if y < 16 else arch_shd
                    elif r_sq > 37.0 and y < 15:
                        c = void_rim
                    else:
                        c = void_mid if (y >= 23 and dx > 1.0) else void_core
                    cave.set(x, y, c)

            # 2) Chunky Carved Weathered Limestone Voussoir Arch Blocks (`49 <= r_sq <= 132`)
            elif 49.0 <= r_sq <= 132.0 and y <= 31:
                is_inner_bevel = r_sq < 62.0
                is_outer_brow = r_sq > 110.0

                is_joint = False
                if y < 17:
                    if int(round(abs(dx) + (17 - y) * 0.28)) in (3, 7, 11):
                        is_joint = True
                else:
                    if y in (18, 23, 28):
                        is_joint = True

                if is_outer_brow:
                    # Deep carved rock brow & outer masonry seam so the arch ring sits recessed into the cliff!
                    if y < 12:
                        c = void_rim if y <= 8 else arch_dark
                    elif dx < -6:
                        c = arch_dark if y % 4 == 0 else arch_shd
                    else:
                        c = void_rim if dx > 6 else arch_dark
                elif is_inner_bevel:
                    if y < 14 or dx > 0:
                        c = void_rim if y < 13 else arch_dark
                    else:
                        c = arch_apex if y < 19 else arch_hi
                elif is_joint:
                    c = arch_dark if (dx > 0 or y > 23) else arch_shd
                else:
                    if y < 12 and -2.6 <= dx <= 2.6:
                        # Prominent carved central keystone!
                        c = arch_apex if (y <= 8 or dx < 0) else arch_hi
                    elif dx < -2:
                        c = arch_hi if y < 17 else (arch_lit if y < 25 else arch_warm)
                    elif dx < 3:
                        c = arch_lit if y < 14 else arch_mid
                    else:
                        c = arch_warm if y < 16 else (arch_mid if y < 22 else arch_shd)

                # Grounded jamb base boulders at y=30..31 (`x = 5..9` and `x = 22..26`)
                if y == 30 and abs(dx) >= 6.8:
                    c = arch_lit if dx < 0 else arch_dark
                elif y == 31 and abs(dx) >= 6.8:
                    c = void_rim
                cave.set(x, y, c)

    # 3) Lush Dangling Emerald Ivy & Moss Tendrils draping over the carved arch brow!
    tendrils: tuple[tuple[int, int, int], ...] = (
        (7, 3, 9),
        (8, 2, 13),
        (9, 3, 11),
        (13, 3, 9),
        (14, 3, 7),
        (21, 3, 11),
        (22, 2, 15),
        (23, 3, 12),
    )
    for tx, y0, y1 in tendrils:
        for ty in range(y0, y1 + 1):
            if ty == y1:
                c = ivy_tip
            elif ty >= y1 - 2:
                c = ivy_lit
            elif (ty + tx) % 2 == 0:
                c = ivy_mid
            else:
                c = ivy_dark
            cave.set(tx, ty, c)
        if cave.get(tx, y1 + 1) not in (void_core, void_mid):
            cave.set(tx, y1 + 1, arch_dark)

    return cave


# ============================================================================
# 5. 3/4 Waterfall Cascade (`waterfall_top`, `waterfall_mid`, `waterfall_splash`)
# ============================================================================

def build_waterfall(wall: Grid) -> dict[str, Grid]:
    """Build 3/4 waterfall column (`waterfall_top` 16x16, `waterfall_mid` 16x16,
    `waterfall_splash` 16x16 RGBA with transparent bottom/outer edges).
    """
    wf = Grid(16, 32, rc("glass", 4))
    for y in range(32):
        for x in range(16):
            wf.set(x, y, wall.get(16 + x, y))

    wet_abyss = rc("stone", 0)    # #2b203f deepest wet rock crevice
    wet_dark = rc("concrete", 0)  # #3a3452 wet dark limestone cheek
    wet_mid = rc("concrete", 1)   # #544c68 damp slate-limestone
    wet_lit = rc("concrete", 2)   # #706a80 glistening wet rock boulder highlight
    moss_d = rc("foliage", 1)     # #163428 deep wet moss
    moss_m = rc("foliage", 2)     # #204c2c lush wet emerald moss
    moss_l = rc("moss", 2)        # #566432 sunlit moss cushion

    w_deep = rc("glass", 2)       # #224868 deep shadowed water under-curtain
    w_teal_d = rc("teal", 2)      # #20706c rich highland spring teal
    w_cyan_d = rc("glass", 3)     # #346a86 mid-deep rushing cyan
    w_teal = rc("teal", 3)        # #3c9888 vibrant turquoise stream ribbon
    w_teal_l = rc("teal", 4)      # #6cbca0 bright emerald-turquoise crest glint
    w_cyan = rc("glass", 4)       # #5490a8 core sky-cyan water ribbon
    w_lite = rc("glass", 5)       # #86b8c8 aerated light cyan water
    w_foam_c = rc("glass", 6)     # #c4e0e4 cyan-white spray
    w_foam = rc("coolwhite", 5)   # #eef2f2 bright aerated foam
    w_spark = rc("white", 6)      # #fcfaf4 sparkling crest & splash white

    left_cheek = (
        3, 3, 3, 2, 2, 3, 3, 2, 2, 3, 3, 2, 2, 2, 3, 3,
        3, 2, 2, 2, 3, 3, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2,
    )
    right_cheek = (
        12, 12, 12, 13, 13, 12, 12, 13, 13, 12, 12, 13, 13, 13, 12, 12,
        12, 13, 13, 13, 12, 12, 13, 13, 12, 13, 13, 13, 13, 13, 13, 13,
    )

    for y in range(32):
        lc = left_cheek[y]
        rc_x = right_cheek[y]

        # Wet notched limestone boulders & mossy grass tufts framing the top spill chute (`y = 0..3`)
        if y <= 3:
            wf.set(2, y, moss_l if y <= 1 else wet_mid)
            wf.set(3, y, wet_lit if y == 1 else wet_dark)
            wf.set(12, y, wet_dark if y <= 2 else wet_abyss)
            wf.set(13, y, moss_m if y <= 1 else wet_dark)
        else:
            wf.set(lc, y, wet_abyss if y % 5 == 2 else wet_dark)
            if lc - 1 >= 1:
                if y in (9, 10, 20, 21):
                    wf.set(lc - 1, y, moss_l if y % 2 == 1 else moss_m)
                else:
                    wf.set(lc - 1, y, wet_lit if y in (5, 11, 22) else wet_mid)

            wf.set(rc_x, y, wet_abyss)
            if rc_x + 1 <= 14:
                if y in (12, 13, 23, 24):
                    wf.set(rc_x + 1, y, moss_m if y % 2 == 0 else moss_d)
                else:
                    wf.set(rc_x + 1, y, wet_dark if y % 4 != 0 else wet_mid)

        # Rushing Water Crest & Vertical Foaming Ribbons (`x = lc+1 .. rc_x-1`)
        for x in range(lc + 1, rc_x):
            if y == 0:
                # Wet dark-limestone spill sill under translucent turquoise-cyan rushing crest!
                if x in (4, 11):
                    c = wet_dark
                elif x in (5, 9):
                    c = w_foam_c
                elif x in (6, 8):
                    c = w_teal_l
                else:
                    c = w_teal
            elif y in (1, 2):
                # Sparkling white-cyan tumbling crest rolling over the limestone lip!
                if y == 1:
                    c = w_spark if x in (5, 6, 8, 9) else (w_foam if x in (7, 10) else w_lite)
                else:
                    c = w_spark if x in (5, 9, 10) else (w_foam_c if x in (6, 7, 8) else w_cyan)
            elif y == 3:
                c = w_foam if x in (5, 6, 9) else (w_lite if x in (7, 8, 10) else w_cyan_d)
            else:
                if x == lc + 1:
                    c = w_lite if (y % 7 in (1, 2)) else (w_cyan_d if y % 3 != 0 else w_deep)
                elif x == rc_x - 1:
                    c = w_foam_c if (y % 8 in (3, 4)) else (w_deep if y % 3 != 1 else w_cyan_d)
                elif x in (5, 6):
                    phase = (y + (0 if x == 5 else 3)) % 9
                    if phase in (0, 1):
                        c = w_spark if (phase == 0 and x == 5) else w_foam
                    elif phase in (2, 3):
                        c = w_foam_c
                    elif phase in (4, 5, 6):
                        c = w_lite
                    else:
                        c = w_cyan
                elif x in (7, 8):
                    phase = (y + x * 2) % 8
                    if phase == 0:
                        c = w_foam_c
                    elif phase in (1, 2, 3):
                        c = w_teal if x == 8 else w_cyan
                    elif phase in (4, 5):
                        c = w_teal_l if (phase == 4 and x == 7) else w_lite
                    else:
                        c = w_cyan_d
                elif x in (9, 10):
                    phase = (y + (2 if x == 9 else 5)) % 8
                    if phase in (0, 1):
                        c = w_spark if (x == 9 and phase == 0) else w_foam
                    elif phase in (2, 3):
                        c = w_foam_c
                    elif phase in (4, 5):
                        c = w_lite
                    else:
                        c = w_cyan
                else:
                    c = w_cyan if (y + x) % 3 != 0 else w_lite

                # Turbulent foaming plunge transition at bottom of `waterfall_mid` (`y = 28..31`)
                if y == 28 and x in (5, 6, 9, 10):
                    c = w_foam
                elif y == 29:
                    c = w_spark if x in (5, 9) else (w_foam if x in (6, 8, 10) else w_foam_c)
                elif y == 30:
                    c = w_spark if x in (5, 6, 9, 10) else (w_foam if 4 <= x <= 11 else w_lite)
                elif y == 31:
                    c = w_spark if x in (4, 6, 7, 9, 11) else w_foam

            wf.set(x, y, c)

    # `waterfall_splash.png` (16x16 RGBA — compact 3/4 bubbling white-cyan plunge boil + wide elliptical
    # turquoise ripples, strictly transparent on bottom & outer corners!)
    sp = Grid(16, 16, CLEAR)
    for y in range(16):
        for x in range(16):
            # Wide 3/4 foreshortened ellipse centered near `(7.5, 5.0)` so foam doesn't look like a tall pillar!
            dx = (x - 7.5) / 7.6
            dy = (y - 4.8) / 6.2
            r2 = dx * dx + dy * dy

            if y == 0:
                if x in (2, 13):
                    sp.set(x, y, wet_abyss)
                elif 3 <= x <= 12:
                    sp.set(x, y, w_spark if x in (4, 5, 8, 10, 11) else w_foam)
            elif y <= 3 and abs(x - 7.5) <= 5.5:
                # Compact churning 3/4 foam boil right at cliff foot (`y = 1..3`)!
                bd = abs(x - 7.5) + (y - 1.5) * 0.8
                if bd < 3.4:
                    c = w_spark if ((x + y) % 3 != 0) else w_foam
                elif bd < 4.8:
                    c = w_foam if (y == 1 or x % 2 == 0) else w_foam_c
                else:
                    c = w_foam_c if y == 1 else w_lite
                sp.set(x, y, c)
            elif r2 <= 1.02 and y <= 11:
                # Wide 3/4 concentric cyan-turquoise & white ripple rings (`y = 4..11`, transparent `y = 12..15`!)
                if r2 < 0.24:
                    c = w_foam if (x + y) % 2 == 0 else w_foam_c
                elif r2 < 0.42:
                    c = w_teal_l if (x % 2 == 0) else w_lite
                elif r2 <= 0.58:
                    # Inner foaming ripple crest
                    c = w_foam if (y <= 6 and x % 2 == 1) else w_foam_c
                elif r2 <= 0.78:
                    # Translucent turquoise water trough
                    c = w_teal if (x + y) % 2 == 0 else w_cyan
                elif r2 <= 0.92:
                    # Outer broken cyan-white ripple ring!
                    c = w_foam_c if (x % 3 != 1) else w_lite
                else:
                    c = w_cyan_d
                sp.set(x, y, c)

    # Tiny airborne mist sparkles & outer ripple glints (leaving y=13..15 & corners transparent!)
    for mx, my, mc in (
        (1, 2, w_foam_c), (0, 4, w_lite), (14, 2, w_spark), (15, 4, w_lite),
        (2, 8, w_foam_c), (13, 8, w_foam_c), (6, 12, w_foam_c), (9, 12, w_foam_c),
    ):
        sp.set(mx, my, mc)

    return {
        "waterfall_top": wf.crop16(0, 0),
        "waterfall_mid": wf.crop16(0, 1),
        "waterfall_splash": sp,
    }


# ============================================================================
# 6. Weathered Plateau Stone Stairs (`stair_top.png`, `stair_bot.png`)
# ============================================================================

def build_limestone_stairs(wall: Grid) -> dict[str, Grid]:
    """16x32 ancient carved Great Plateau pale-buff limestone steps + sculpted curb blocks & moss."""
    st = Grid(16, 32, rc("stone", 4))
    for y in range(32):
        for x in (0, 1, 2, 13, 14, 15):
            st.set(x, y, wall.get(16 + x, y))

    s_nose_hi = rc("cream", 5)    # #f2e8c4 sun-bleached chiseled limestone nose
    s_nose_m = rc("cream", 4)     # #e4d6a8 warm sunlit step nose
    s_tread_hi = rc("stone", 6)   # #dcd4c4 lit pale limestone tread
    s_tread_w = rc("kinari", 3)   # #d6c4b4 warm buff limestone tread
    s_tread_m = rc("stone", 5)    # #c4b8ac core worn limestone slab
    s_tread_s = rc("stone", 4)    # #aa9a94 cheek-shaded left tread
    s_riser_m = rc("stone", 2)    # #6d6363 carved vertical limestone riser
    s_riser_d = rc("stone", 1)    # #4a3a52 deep under-nose riser shadow
    s_abyss = rc("stone", 0)      # #2b203f deepest base/corner crevice
    s_joint = rc("stone", 3)      # #928484 masonry slab joint
    m_dark = rc("moss", 1)
    m_mid = rc("moss", 2)
    m_lit = rc("moss", 3)

    step_spans = ((0, 4), (5, 9), (10, 14), (15, 19), (20, 25), (26, 30))
    joint_xs = (8, 6, 10, 7, 9, 6)

    for idx, (y0, y1) in enumerate(step_spans):
        jx = joint_xs[idx]
        tread_max_dy = 3 if (y1 - y0 == 5) else 2
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(3, 13):
                is_moss = (
                    (idx == 1 and x in (3, 4) and dy == tread_max_dy)
                    or (idx == 3 and x in (11, 12) and dy in (1, 2))
                    or (idx == 4 and x in (3, 4) and dy == 2)
                )

                if idx == 0 and dy == 0:
                    # Grass-fringed top limestone threshold sill blending into rim_s!
                    col = m_mid if x in (3, 12) else (rc("straw", 4) if x % 2 == 0 else s_nose_m)
                elif is_moss:
                    col = m_lit if (x in (4, 11) and dy == 1) else (m_mid if x in (4, 11) else m_dark)
                elif dy == 0:
                    col = s_tread_s if x == 3 else (s_nose_m if x in (4, 12) else s_nose_hi)
                elif 1 <= dy <= tread_max_dy:
                    if x == 3:
                        # Cast shadow from left carved curb stone onto step tread!
                        col = s_riser_m if dy == 1 else s_tread_s
                    elif x == 4:
                        col = s_tread_s if dy > 1 else s_tread_m
                    elif x == jx:
                        col = s_joint
                    elif x in (5, 6, 7) and dy == 1:
                        col = s_tread_hi
                    else:
                        col = s_tread_w if (x + idx) % 3 == 0 else s_tread_m
                elif y == y1:
                    col = s_riser_d if x > 3 else s_abyss
                else:
                    col = s_riser_d if (x <= 4 or x == jx) else s_riser_m
                st.set(x, y, col)

        # Chunky 2px-wide sculpted 3/4 limestone side-curb blocks (`x = 1..2` and `x = 13..14`)
        for y in range(y0, y1 + 1):
            dy = y - y0
            if y >= 2:
                if dy == 0:
                    st.set(2, y, s_nose_hi)
                    st.set(13, y, s_nose_m)
                elif dy <= 2:
                    st.set(2, y, s_tread_w)
                    st.set(13, y, s_tread_m if dy == 1 else s_tread_s)
                else:
                    st.set(2, y, s_riser_m)
                    st.set(13, y, s_riser_d)

    for x in range(3, 13):
        st.set(x, 31, s_abyss if x in (3, 12) else s_riser_d)

    return {
        "stair_top": st.crop16(0, 0),
        "stair_bot": st.crop16(0, 1),
    }


# ============================================================================
# 3x Assembled Live 12x8 2-Tier Great Plateau Cliff Diorama (`_qa_b2_assembled_3x.png`)
# ============================================================================

def _paint_valley_plunge_pool(bg: Grid) -> None:
    """Paint a natural shimmering Great Plateau turquoise plunge pool in the lower valley
    (`cols 6..10, row 7`) with mossy limestone shoreline boulders.
    """
    w_bank_d = rc("stone", 1)
    w_bank_m = rc("stone", 3)
    w_bank_l = rc("kinari", 3)
    w_deep = rc("glass", 2)
    w_mid = rc("glass", 3)
    w_teal = rc("teal", 3)
    w_cyan = rc("glass", 4)
    w_lite = rc("glass", 5)

    for y in range(111, 128):
        for x in range(100, 174):
            wobble = 0.06 if ((x // 5 + y // 3) % 2 == 0) else -0.04
            dx = (x - 136.0) / 33.0
            dy = (y - 120.5) / 8.8
            r2 = dx * dx + dy * dy + wobble
            if r2 <= 0.80:
                if r2 < 0.34:
                    c = w_teal if (x + y) % 4 != 0 else w_cyan
                elif r2 < 0.62:
                    c = w_cyan if (y % 3 != 0) else w_mid
                else:
                    c = w_mid if y > 117 else w_deep
                if y in (117, 123) and (x % 8 in (1, 2, 3)) and r2 < 0.65:
                    c = w_lite
                bg.set(x, y, c)
            elif r2 <= 0.98 and y >= 112:
                # Natural wet limestone & moss pebble shoreline
                if y < 116:
                    c = w_bank_d
                elif (x + y) % 3 == 0:
                    c = rc("moss", 2)
                else:
                    c = w_bank_l if x % 2 == 0 else w_bank_m
                bg.set(x, y, c)


def _paint_natural_spring_brook(canvas: Image.Image) -> None:
    """Paint an organic meandering highland spring emerging from mossy limestone boulders
    on Tier 1 (`cols 7..8, rows 2..4`) and feeding naturally into `waterfall_top` (`col 8, row 5`)!
    """
    g = Grid(32, 46, CLEAR)  # placed at (x = 7*16 = 112, y = 34) -> spans x=112..143, y=34..79
    rock_d = rc("stone", 1)
    rock_m = rc("stone", 4)
    rock_l = rc("cream", 3)
    rock_hi = rc("cream", 5)
    moss_d = rc("moss", 1)
    moss_l = rc("moss", 2)
    turf_ao = rc("lawn", 1)
    w_deep = rc("teal", 2)
    w_teal = rc("teal", 3)
    w_teal_l = rc("teal", 4)
    w_cyan = rc("glass", 4)
    w_lite = rc("glass", 5)
    w_foam = rc("glass", 6)

    # Organic meandering stream centerline `cx(y)` across y=6..45 (`g` local x=0..31; col 8 is x=16..31,
    # so `waterfall_top` chute center `col 8, x=7.5` corresponds to `g` local `x = 23.5`!)
    center_x = (
        14, 14, 14, 15, 15, 15, 16, 16, 17, 17,
        18, 18, 19, 19, 20, 20, 20, 21, 21, 21,
        21, 22, 22, 22, 22, 23, 23, 23, 23, 23,
        23, 23, 23, 23, 24, 24, 24, 24, 24, 24,
        24, 24, 24, 24, 24, 24,
    )
    half_w = (
        0, 0, 0, 2, 3, 4, 5, 5, 5, 5,
        4, 4, 3, 3, 3, 3, 3, 3, 3, 3,
        3, 3, 4, 4, 4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4, 4, 4, 4, 4,
        4, 4, 4, 4, 4, 4,
    )

    for y in range(3, 46):
        cx = center_x[y]
        hw = half_w[y]
        if hw == 0:
            continue
        xl = cx - hw
        xr = cx + hw
        # Natural mossy bank & overhanging grass AO along meandering brook
        g.set(xl - 1, y, moss_l if y % 3 == 0 else turf_ao)
        g.set(xr + 1, y, rock_m if y < 14 else (moss_d if y % 4 == 0 else turf_ao))
        for x in range(xl, xr + 1):
            if x == xl:
                c = rock_d if y < 12 else w_deep
            elif x == xr:
                c = w_deep
            elif y >= 42:
                # Accelerating frothy stream notch cutting through `rim_s` brink into `waterfall_top`!
                c = w_foam if x in (21, 22, 25) else (w_teal_l if x in (23, 24) else w_lite)
            elif 6 <= y <= 10 and abs(x - cx) <= 2:
                # Bubbling spring source upwelling!
                c = w_foam if (x + y) % 2 == 0 else w_lite
            elif (y + x * 2) % 7 in (0, 1) and abs(x - cx) <= 2:
                c = w_lite
            else:
                c = w_cyan if abs(x - cx) <= 1 else w_teal
            g.set(x, y, c)

    # Sculpted mossy limestone springhead boulders framing the source (`x = 9..20, y = 1..8`)!
    boulders = (
        # Left large spring boulder (x=9..14, y=2..7)
        (10, 2, rock_hi), (11, 2, rock_hi), (12, 2, rock_l),
        (9, 3, rock_hi), (10, 3, rock_l), (11, 3, rock_l), (12, 3, rock_m), (13, 3, rock_d),
        (9, 4, rock_l), (10, 4, rock_m), (11, 4, moss_l), (12, 4, rock_d),
        (9, 5, rock_m), (10, 5, rock_d), (11, 5, moss_d),
        # Top-right spring cap boulder (x=14..19, y=1..5)
        (15, 1, rock_hi), (16, 1, rock_l), (17, 1, moss_l),
        (14, 2, rock_hi), (15, 2, rock_l), (16, 2, rock_m), (17, 2, moss_l), (18, 2, rock_d),
        (14, 3, rock_m), (15, 3, rock_d), (16, 3, rock_d), (18, 3, rock_m), (19, 3, rock_d),
        (18, 4, moss_l), (19, 4, moss_d),
    )
    for bx, by, bc in boulders:
        g.set(bx, by, bc)

    canvas.alpha_composite(g.to_image(), (7 * 16, 34))


def render_diorama_3x(tiles: dict[str, Grid], out_path: Path) -> None:
    """Render a 3x live 12x8 Great Plateau 2-tier terraced cliff diorama (`576x384` px)."""
    cols, rows = 12, 8
    bg = Grid(cols * 16, rows * 16, rc("lawn", 3))
    paint_hyrule_turf(bg)
    _paint_valley_plunge_pool(bg)
    canvas = bg.to_image()

    turf_grid = Grid(16, 16, rc("lawn", 3))
    paint_hyrule_turf(turf_grid)
    turf_im = turf_grid.to_image()

    im = {k: v.to_image() for k, v in tiles.items()}

    def put_opaque(tile_name: str, cx: int, cy: int) -> None:
        canvas.paste(im[tile_name], (cx * 16, cy * 16))

    def stamp_rgba(tile_name: str, cx: int, cy: int) -> None:
        canvas.alpha_composite(im[tile_name], (cx * 16, cy * 16))

    # --- TIER 1: Broad Main Great Plateau Terrace (`cols 1..10, rows 1..6`) ---
    put_opaque("rim_nw", 1, 1)
    for cx in range(2, 10):
        put_opaque("rim_n", cx, 1)
    put_opaque("rim_ne", 10, 1)

    for cy in (2, 3):
        put_opaque("rim_w", 1, cy)
        for cx in range(2, 10):
            canvas.paste(turf_im, (cx * 16, cy * 16))
        put_opaque("rim_e", 10, cy)

    put_opaque("rim_sw", 1, 4)
    for cx in range(2, 10):
        put_opaque("rim_s", cx, 4)
    put_opaque("rim_se", 10, 4)

    # Organic boulder-framed highland spring & meandering brook feeding waterfall at `(col 8, row 5)`!
    _paint_natural_spring_brook(canvas)

    # Tier 1 South Cliff Face (`rows 5..6`, `cols 1..10`):
    stamp_rgba("diag_sw_top", 1, 5)
    stamp_rgba("diag_sw_bot", 1, 6)

    put_opaque("stair_top", 2, 5)
    put_opaque("stair_bot", 2, 6)

    put_opaque("face_top_m", 3, 5)
    put_opaque("face_bot_m", 3, 6)

    # 32x32 Cave Entrance Arch (`cols 4..5, rows 5..6`)
    canvas.paste(im["cave_arch"], (4 * 16, 5 * 16))

    for cx in (6, 7):
        put_opaque("face_top_m", cx, 5)
        put_opaque("face_bot_m", cx, 6)

    # 3/4 Waterfall Cascade (`col 8, rows 5..7`) plunging into the valley pool!
    put_opaque("waterfall_top", 8, 5)
    put_opaque("waterfall_mid", 8, 6)
    stamp_rgba("waterfall_splash", 8, 7)

    put_opaque("face_top_m", 9, 5)
    put_opaque("face_bot_m", 9, 6)

    stamp_rgba("diag_se_top", 10, 5)
    stamp_rgba("diag_se_bot", 10, 6)

    # --- TIER 2: Upper Summit Terrace (`cols 2..6, rows 0..3`, resting atop Tier 1!) ---
    put_opaque("rim_nw", 2, 0)
    for cx in (3, 4, 5):
        put_opaque("rim_n", cx, 0)
    put_opaque("rim_ne", 6, 0)

    # Preserve Tier 1's north rim (`y = 16..20`) in the 1-2px margin outside Tier 2's W/E shoulder
    t1_n_left = canvas.crop((2 * 16, 1 * 16, 2 * 16 + 2, 1 * 16 + 5))
    t1_n_right = canvas.crop((6 * 16 + 14, 1 * 16, 6 * 16 + 16, 1 * 16 + 5))

    put_opaque("rim_sw", 2, 1)
    for cx in (3, 4, 5):
        put_opaque("rim_s", cx, 1)
    put_opaque("rim_se", 6, 1)

    canvas.paste(t1_n_left, (2 * 16, 1 * 16))
    canvas.paste(t1_n_right, (6 * 16 + 14, 1 * 16))

    stamp_rgba("diag_sw_top", 2, 2)
    stamp_rgba("diag_sw_bot", 2, 3)

    put_opaque("face_top_m", 3, 2)
    put_opaque("face_bot_m", 3, 3)

    put_opaque("stair_top", 4, 2)
    put_opaque("stair_bot", 4, 3)

    put_opaque("face_top_m", 5, 2)
    put_opaque("face_bot_m", 5, 3)

    stamp_rgba("diag_se_top", 6, 2)
    stamp_rgba("diag_se_bot", 6, 3)

    # --- Place 24x32 RPG Hero Sprite from `FantasyPeople1.png` for live scale check ---
    if CHARSET_PATH.exists():
        sheet = Image.open(CHARSET_PATH).convert("RGBA")
        hero = sheet.crop((24, 64, 48, 96))
        canvas.alpha_composite(hero, (6 * 16 + 2, 3 * 16 - 4))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed = canvas.resize((canvas.width * 3, canvas.height * 3), Image.NEAREST)
    zoomed.save(out_path)


# ============================================================================
# Main Entry & Strict `verify_sprite` Gate
# ============================================================================

OPAQUE_16_TILES: tuple[str, ...] = (
    "rim_nw", "rim_n", "rim_ne", "rim_w", "rim_e", "rim_sw", "rim_s", "rim_se",
    "face_top_l", "face_top_m", "face_top_r",
    "face_bot_l", "face_bot_m", "face_bot_r",
    "waterfall_top", "waterfall_mid",
    "stair_top", "stair_bot",
)

TRANSPARENT_16_TILES: tuple[str, ...] = (
    "diag_sw_top", "diag_sw_bot", "diag_se_top", "diag_se_bot",
    "waterfall_splash",
)

OPAQUE_32_TILES: tuple[str, ...] = (
    "cave_arch",
)


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    tiles: dict[str, Grid] = {}
    tiles.update(build_plateau_rims())
    wall, faces = build_limestone_wall()
    tiles.update(faces)
    tiles.update(build_diagonal_corners(wall))
    tiles["cave_arch"] = build_cave_arch(wall)
    tiles.update(build_waterfall(wall))
    tiles.update(build_limestone_stairs(wall))

    all_names = OPAQUE_16_TILES + TRANSPARENT_16_TILES + OPAQUE_32_TILES
    kit_colors: set[tuple[int, int, int]] = set()
    passed = 0

    for name in all_names:
        out_png = OUT_DIR / f"{name}.png"
        im = tiles[name].to_image()
        im.save(out_png)

        rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
        if not rep.ok:
            raise RuntimeError(
                f"FAIL {name}.png: pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels} errors={rep.errors}"
            )

        if name in OPAQUE_16_TILES and rep.opaque_pixels != 256:
            raise RuntimeError(f"FAIL {name}.png: expected 256 opaque px, got {rep.opaque_pixels}")
        if name in TRANSPARENT_16_TILES and not (32 <= rep.opaque_pixels < 256):
            raise RuntimeError(
                f"FAIL {name}.png: expected partial RGBA transparency (32..255 opaque), got {rep.opaque_pixels}"
            )
        if name in OPAQUE_32_TILES and rep.opaque_pixels != 1024:
            raise RuntimeError(f"FAIL {name}.png: expected 1024 opaque px, got {rep.opaque_pixels}")

        px_seq = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
        for r, g, b, a in px_seq:
            if a == 255:
                kit_colors.add((r, g, b))

        passed += 1
        print(
            f"[PASS] {name:18s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d}/{rep.width * rep.height:4d} | "
            f"colors={rep.unique_colors:2d} | adj_dL={rep.adj_oklab_dl:5.2f} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
        )

    qa_path = OUT_DIR / "_qa_b2_assembled_3x.png"
    render_diorama_3x(tiles, qa_path)
    print(
        f"\nALL {passed}/{len(all_names)} PNGs PASSED "
        f"(kit_unique_colors={len(kit_colors)}, pv=0, av=0, #000000=0px).\n"
        f"3x Diorama: {qa_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
