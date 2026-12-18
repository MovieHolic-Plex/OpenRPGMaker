#!/usr/bin/env python3
"""OGv2 Pack B Batch 1 — 6 Modern/Apocalypse 4-Way 16-Mask Upper-Layer Fences & Barricades.

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/fable-city.json with:
- Gold-reference 3/4 top-down perspective (sunlit top planes, sculpted front elevation,
  top-left lighting, grounded 1-2px contact shadows)
- Material-tinted dark outlines with ZERO #000000 pure black (black == 0)
- 100% palette-locked opaque pixels (pv == 0) and binary alpha 0 or 255 (av == 0)
- Seamless 4-way connections (N=1, E=2, S=4, W=8) across m_00..m_15 (16x16 RGBA)
- True alpha=0 negative-space openings on chainlink mesh, wrought-iron pickets,
  cyber-laser twin plasma beams, and under-rail guardrail clearance.

Slugs generated (16 masks each = 96 PNGs total):
1. chainlink
2. sandbag-barricade
3. jersey-barrier
4. iron-park-fence
5. cyber-laser
6. guardrail
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain_packs import render_terrain_qa_sheet  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PACK_DIR = ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_b_fences"
VQA_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/terrain_packs_vqa/carbon_pack_bcd/pack_b"
)
CHARSET_PATH = ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

CLEAR = (0, 0, 0, 0)
T = 16


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked 16x16 RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int = T, h: int = T) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def p_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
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

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        return im


def h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    v = ((v >> 13) ^ v) * 1274126177
    return ((v >> 16) ^ v) & 0xFF


# ==============================================================================
# 1. CHAINLINK — Galvanized steel tubular fence posts + diamond chainlink mesh
# ==============================================================================
def build_chainlink(mask: int) -> Image.Image:
    c = Canvas()
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_deep = R["kuro"][0]
    sh_soft = R["asphalt"][0]
    st0, st1, st2, st3, st4, st5, st6 = R["steel"]
    cw1, cw2, cw3, cw4, cw5 = (
        R["coolwhite"][1],
        R["coolwhite"][2],
        R["coolwhite"][3],
        R["coolwhite"][4],
        R["coolwhite"][5],
    )
    tl2, tl3, tl4, tl5 = R["tile"][2], R["tile"][3], R["tile"][4], R["tile"][5]
    cn1, cn2, cn4 = R["concrete"][1], R["concrete"][2], R["concrete"][4]
    rust_clamp = R["stone"][2]

    is_straight_ew = w and e and not n and not s
    is_straight_ns = n and s and not w and not e

    # --- A. Horizontal E-W Wire Mesh & Top/Bottom Tension Rails ---
    def draw_ew_span(x_start: int, x_end: int) -> None:
        for x in range(x_start, x_end + 1):
            # Top tubular galvanized tension rail (y=3..4)
            if x % 8 == 3:
                # Joint sleeve / tie-wire ring
                c.p(x, 2, st3)
                c.p(x, 3, cw5)
                c.p(x, 4, st1)
            else:
                c.p(x, 3, cw4 if (x % 4 in (0, 1)) else st5)
                c.p(x, 4, tl3 if (x % 2 == 0) else st2)

            # Diagonal period-4 diamond chainlink wire lattice (y=5..11)
            # Leaves genuine alpha=0 diamond holes so ground shows through!
            for y in range(5, 12):
                d_slash = (x + y) % 4 == 0
                d_back = (x - y) % 4 == 0
                if d_slash and d_back:
                    # Twisted wire knuckle intersection
                    c.p(x, y, cw5 if y <= 7 else (cw3 if y <= 9 else st5))
                elif d_slash:
                    # Sunlit "/" galvanized strand
                    c.p(x, y, cw4 if y == 5 else (st5 if y <= 8 else tl5))
                elif d_back:
                    # Cross-shaded "\" galvanized strand
                    c.p(x, y, cw2 if y == 5 else (tl4 if y <= 8 else st3))
                # else: alpha=0 open diamond cell!

            # Bottom taut tension wire (y=12) + grounded shadow ticks (y=14)
            if (x + 1) % 4 == 0:
                c.p(x, 12, st5)  # bottom barb/twist knuckle
                c.p(x, 13, st1)
            else:
                c.p(x, 12, st3 if x % 2 == 0 else tl3)
            if x % 2 == 0:
                c.p(x, 14, sh_soft)

    if w:
        draw_ew_span(0, 6)
    if e:
        draw_ew_span(9, 15)

    # --- B. Vertical N-S Foreshortened Mesh & Top Tension Pipe ---
    def draw_ns_span(y_start: int, y_end: int) -> None:
        for y in range(y_start, y_end + 1):
            # West foreshortened diamond wire edge (x=6) with alternating mesh notches
            if y % 2 == 0:
                c.p(6, y, tl5 if y % 4 == 0 else st3)
            elif (y % 4) == 1:
                c.p(6, y, st2)
            # Top pipe running N-S (x=7 sunlit left, x=8 shaded right)
            if y % 5 == 2:
                c.p(7, y, cw5)
                c.p(8, y, tl3)
            else:
                c.p(7, y, cw3 if y % 2 == 0 else st5)
                c.p(8, y, st2 if y % 2 == 0 else tl2)
            # East dark outline + contact shadow (x=9)
            c.p(9, y, st0 if y % 2 == 0 else sh_soft)

    if n:
        draw_ns_span(0, 3)
    if s:
        draw_ns_span(11, 15)

    # --- C. Central Tubular Steel Post, Acorn End-Cap & Concrete Base Collar ---
    if is_straight_ew:
        # Slimmer 2px inline line-post (x=7..8) so maximum diamond mesh stays open
        c.p(7, 1, cw4)
        c.p(8, 1, st2)
        c.p(6, 2, st2)
        c.p(7, 2, cw5)
        c.p(8, 2, st4)
        c.p(9, 2, st0)
        for y in range(3, 13):
            if y in (3, 7, 11):
                # Bolted tension band clamp
                c.p(6, y, st3)
                c.p(7, y, cw4)
                c.p(8, y, rust_clamp)
                c.p(9, y, st0)
            else:
                c.p(7, y, cw3 if y < 8 else st5)
                c.p(8, y, st2)
                c.p_if_empty(9, y, st0)
        # Base flange collar & shadow
        c.p(6, 13, cn2)
        c.p(7, 13, cn4)
        c.p(8, 13, cn1)
        c.p(9, 13, st0)
        c.hline(6, 9, 14, sh_deep)
        c.p(10, 14, sh_soft)
    elif is_straight_ns:
        # Inline N-S line post mid-tile (y=5..10) with acorn cap & collar
        c.p(7, 4, cw5)
        c.p(8, 4, st4)
        c.p(6, 5, st2)
        c.p(7, 5, cw4)
        c.p(8, 5, st3)
        c.p(9, 5, st0)
        for y in range(6, 11):
            c.p(6, y, st1 if y != 8 else st3)
            c.p(7, y, cw3 if y != 8 else cw5)
            c.p(8, y, st2 if y != 8 else rust_clamp)
            c.p(9, y, st0)
        c.p(10, 10, sh_soft)
        c.p(10, 11, sh_deep)
    else:
        # Sturdy 4px corner / end / junction / isolated terminal post (x=6..9)
        # Domed acorn post cap (y=1..2)
        c.p(7, 1, cw5)
        c.p(8, 1, cw2)
        c.p(6, 2, st3)
        c.p(7, 2, cw4)
        c.p(8, 2, st4)
        c.p(9, 2, st1)
        # Tubular galvanized shaft with tension-bar bands (y=3..12)
        for y in range(3, 13):
            if y in (4, 8, 11):
                c.p(6, y, st4 if w else st2)
                c.p(7, y, cw5)
                c.p(8, y, rust_clamp)
                c.p(9, y, st0)
            else:
                c.p(6, y, st2)
                c.p(7, y, cw3 if y <= 7 else st5)
                c.p(8, y, tl3 if y <= 7 else st3)
                c.p(9, y, st0)
        # Concrete footing & steel base collar when not continuing South
        if not s:
            c.p(5, 13, cn1)
            c.p(6, 13, cn4)
            c.p(7, 13, cw3)
            c.p(8, 13, cn2)
            c.p(9, 13, cn1)
            c.p(10, 13, sh_soft)
            c.hline(5, 9, 14, sh_deep)
            c.p(10, 14, sh_deep)
            c.hline(6, 9, 15, sh_soft)
        else:
            # Collar ring hugging post while allowing S pipe/mesh to continue cleanly
            c.p(6, 12, st3)
            c.p(7, 12, cw4)
            c.p(8, 12, st3)
            c.p(9, 12, st0)
            c.p(10, 12, sh_soft)
            c.p(10, 13, sh_deep)

    return c.to_image()


# ==============================================================================
# 2. SANDBAG-BARRICADE — Stacked staggered curved burlap sandbags + razor wire
# ==============================================================================
def build_sandbag_barricade(mask: int) -> Image.Image:
    c = Canvas()
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_deep = R["kuro"][0]
    sh_soft = R["asphalt"][0]
    wd0 = R["wood"][0]
    so0, so1, so2 = R["soil"][0], R["soil"][1], R["soil"][2]
    ea0, ea1, ea2, ea3, ea4, ea5 = R["earth"]
    sw0, sw1, sw2, sw3, sw4 = (
        R["straw"][0],
        R["straw"][1],
        R["straw"][2],
        R["straw"][3],
        R["straw"][4],
    )
    cr3, cr4 = R["cream"][3], R["cream"][4]
    ms1, ms2, ms3, ms4 = R["moss"][1], R["moss"][2], R["moss"][3], R["moss"][4]
    st1, st3, st5 = R["steel"][1], R["steel"][3], R["steel"][5]
    cw4 = R["coolwhite"][4]

    def draw_plump_bag_ew(x0: int, width: int, y_top: int, olive: bool = False) -> None:
        """Draw a single curved 3px-tall burlap sack (wraps or clips cleanly inside 0..15)."""
        o_dark = sw0 if olive else so0
        c_shd = ms1 if olive else so1
        c_mid = ms2 if olive else ea2
        c_lit = ms3 if olive else sw3
        c_hi = ms4 if olive else cr3
        c_seam = sw2 if olive else ea4

        for dx in range(width):
            x = x0 + dx
            if not (0 <= x < T):
                continue
            is_end = dx == 0 or dx == width - 1
            is_neck = dx == width - 2
            if is_end:
                # Pinched tied bag corner with shadowed V-crease
                c.p(x, y_top, o_dark)
                c.p(x, y_top + 1, c_mid if dx == 0 else c_shd)
                c.p(x, y_top + 2, o_dark)
            else:
                # Rounded pillowed top, stitched mid-seam, shaded under-belly
                c.p(x, y_top, c_hi if dx in (1, 2) else c_lit)
                if is_neck:
                    c.p(x, y_top + 1, c_shd)  # tied twine cinch
                else:
                    c.p(x, y_top + 1, c_seam if (dx % 2 == 1) else c_mid)
                c.p(x, y_top + 2, c_shd if dx > width // 2 else so2)

    def draw_top_crest_bag(x0: int, width: int, y_top: int, olive: bool = False) -> None:
        """Draw a 4px-tall 3/4 top-plane sandbag showing broad sunlit top surface."""
        o_dark = sw0 if olive else so0
        c_shd = ms1 if olive else so1
        c_mid = ms2 if olive else ea2
        c_lit = ms3 if olive else sw3
        c_hi = ms4 if olive else sw4
        c_spec = cr4 if not olive else ms4

        for dx in range(width):
            x = x0 + dx
            if not (0 <= x < T):
                continue
            if dx == 0 or dx == width - 1:
                # Pinched ear at bag junction
                c.p(x, y_top, CLEAR if c.get(x, y_top) == CLEAR else c.get(x, y_top))
                c.p(x, y_top + 1, o_dark)
                c.p(x, y_top + 2, c_mid if dx == 0 else c_shd)
                c.p(x, y_top + 3, o_dark)
            else:
                c.p(x, y_top, o_dark if dx == width - 2 else c_shd)
                c.p(x, y_top + 1, c_spec if dx in (1, 2, 3) else c_hi)
                c.p(x, y_top + 2, c_hi if (dx % 2 == 0) else c_lit)
                c.p(x, y_top + 3, c_mid if dx < width - 2 else c_shd)

    # --- A. N-S Sandbag Wall Body (x=3..12, period-4 transverse bags) ---
    if n or s:
        y0 = 0 if n else 4
        y1 = 15 if s else 13
        for y in range(y0, y1 + 1):
            ry = y % 4
            olive = ((y // 4) % 3) == 1
            c_hi = ms4 if olive else sw4
            c_lit = ms3 if olive else sw3
            c_mid = ms2 if olive else ea3
            c_low = ms1 if olive else ea1
            if ry == 0:
                # Shadowed crease between transverse bags (notched 1px for pillow silhouette)
                c.p(4, y, so0)
                c.hline(5, 8, y, so1)
                c.hline(9, 10, y, so0)
                c.p(11, y, sh_deep)
            elif ry == 1:
                # Sunlit upper slope of transverse bag
                c.p(3, y, so0)
                c.p(4, y, c_hi)
                c.p(5, y, cr4 if not olive else ms4)
                c.p(6, y, c_hi)
                c.p(7, y, c_lit)
                c.p(8, y, c_mid)
                c.p(9, y, ea2)
                c.p(10, y, so2)
                c.p(11, y, so0)
                c.p(12, y, sh_soft)
            elif ry == 2:
                # Sewn mid-ridge of transverse bag
                c.p(3, y, so0)
                c.p(4, y, c_lit)
                c.p(5, y, c_mid)
                c.p(6, y, c_hi)
                c.p(7, y, so1)  # tied neck stitch
                c.p(8, y, c_mid)
                c.p(9, y, c_low)
                c.p(10, y, so1)
                c.p(11, y, wd0)
                c.p(12, y, sh_deep)
            else:
                # Lower shaded curve of transverse bag
                c.p(3, y, wd0)
                c.p(4, y, c_mid)
                c.p(5, y, c_low)
                c.p(6, y, c_mid)
                c.p(7, y, c_low)
                c.p(8, y, so2)
                c.p(9, y, so1)
                c.p(10, y, wd0)
                c.p(11, y, sh_deep)
                c.p(12, y, sh_soft)

        # Rounded north endcap if N is False
        if not n and not (w or e):
            c.hline(4, 10, 3, so0)
            c.hline(5, 8, 4, sw4)
        # Rounded south face + contact shadow if S is False
        if not s and not (w or e):
            draw_plump_bag_ew(3, 9, 11, olive=False)
            c.hline(4, 11, 14, sh_deep)
            c.p(12, 14, sh_soft)

    # --- B. E-W Stacked 3-Course Staggered Sandbag Wall (y=4..13) ---
    if w or e or not (n or s):
        has_ns = n or s
        x0 = 0 if w else (3 if has_ns else 2)
        x1 = 15 if e else (11 if has_ns else 13)

        if w and e:
            # Seamless period-8 running bond across x=15 -> x=0!
            # Bottom course (y=11..13): bags at 0..7 and 8..15
            draw_plump_bag_ew(0, 8, 11, olive=False)
            draw_plump_bag_ew(8, 8, 11, olive=False)
            # Middle course (y=8..10): staggered by 4px -> -4..3, 4..11, 12..19
            draw_plump_bag_ew(-4, 8, 8, olive=False)
            draw_plump_bag_ew(4, 8, 8, olive=True)
            draw_plump_bag_ew(12, 8, 8, olive=False)
            # Top 3/4 crest course (y=4..7): bags at 0..7 and 8..15
            draw_top_crest_bag(0, 8, 4, olive=False)
            draw_top_crest_bag(8, 8, 4, olive=False)
        elif w and not e:
            end_w = 4 if has_ns else 6
            mid_w = 8 if has_ns else 9
            top_w = 4 if has_ns else 5
            draw_plump_bag_ew(0, 8, 11, olive=False)
            draw_plump_bag_ew(8, end_w, 11, olive=False)
            draw_plump_bag_ew(-4, 8, 8, olive=False)
            draw_plump_bag_ew(4, mid_w, 8, olive=True)
            draw_top_crest_bag(0, 8, 4, olive=False)
            draw_top_crest_bag(8, top_w, 4, olive=False)
        elif e and not w:
            sx = 3 if has_ns else 2
            bw = 5 if has_ns else 6
            mw = 9
            tx = 4 if has_ns else 3
            tw = 4 if has_ns else 5
            draw_plump_bag_ew(sx, bw, 11, olive=False)
            draw_plump_bag_ew(8, 8, 11, olive=False)
            draw_plump_bag_ew(3, mw, 8, olive=True)
            draw_plump_bag_ew(12, 8, 8, olive=False)
            draw_top_crest_bag(tx, tw, 4, olive=False)
            draw_top_crest_bag(8, 8, 4, olive=False)
        else:
            # Isolated m_00 tactical 2-column sandbag bunkerlet (x=2..13)
            draw_plump_bag_ew(2, 6, 11, olive=False)
            draw_plump_bag_ew(8, 6, 11, olive=False)
            draw_plump_bag_ew(2, 5, 8, olive=True)
            draw_plump_bag_ew(7, 7, 8, olive=False)
            draw_top_crest_bag(3, 5, 4, olive=False)
            draw_top_crest_bag(8, 5, 4, olive=False)

        # Grounded contact shadow beneath E-W wall (y=14, plus 1px east toe)
        for x in range(x0, x1 + 1):
            if s and 3 <= x <= 12:
                continue
            c.p(x, 14, sh_deep if (x % 4 != 0) else sh_soft)
        if not e:
            c.p(x1 + 1, 12, sh_soft)
            c.p(x1 + 1, 13, sh_deep)
            c.p(x1 + 1, 14, sh_soft)

        # Interlock N-S and E-W corner/T/cross masonry seamlessly!
        if n:
            # Blend north leg smoothly into the E-W top crest (y=3..6, x=4..10)
            draw_top_crest_bag(4, 7, 2, olive=False)
        if s:
            # Project south leg cleanly out the front of the E-W wall (y=9..15, x=3..12)
            for y in range(10, 16):
                ry = y % 4
                olive = ((y // 4) % 3) == 1
                c_hi = ms4 if olive else sw4
                c_lit = ms3 if olive else sw3
                c_mid = ms2 if olive else ea3
                c_low = ms1 if olive else ea1
                if ry == 0:
                    c.p(4, y, so0)
                    c.hline(5, 8, y, so1)
                    c.hline(9, 10, y, so0)
                    c.p(11, y, sh_deep)
                elif ry == 1:
                    c.p(3, y, so0)
                    c.p(4, y, c_hi)
                    c.p(5, y, cr4 if not olive else ms4)
                    c.p(6, y, c_hi)
                    c.p(7, y, c_lit)
                    c.p(8, y, c_mid)
                    c.p(9, y, ea2)
                    c.p(10, y, so2)
                    c.p(11, y, so0)
                    c.p(12, y, sh_soft)
                elif ry == 2:
                    c.p(3, y, so0)
                    c.p(4, y, c_lit)
                    c.p(5, y, c_mid)
                    c.p(6, y, c_hi)
                    c.p(7, y, so1)
                    c.p(8, y, c_mid)
                    c.p(9, y, c_low)
                    c.p(10, y, so1)
                    c.p(11, y, wd0)
                    c.p(12, y, sh_deep)
                else:
                    c.p(3, y, wd0)
                    c.p(4, y, c_mid)
                    c.p(5, y, c_low)
                    c.p(6, y, c_mid)
                    c.p(7, y, c_low)
                    c.p(8, y, so2)
                    c.p(9, y, so1)
                    c.p(10, y, wd0)
                    c.p(11, y, sh_deep)
                    c.p(12, y, sh_soft)

    # --- C. Coiled Concertina Razor / Barbed Wire Glints Along Top Ridge ---
    def draw_ew_wire(xa: int, xb: int) -> None:
        # Period-4 helical razor wire coils arching across y=2..5 with alpha=0 air inside
        for x in range(xa, xb + 1):
            phase = x % 4
            if phase == 0:
                c.p(x, 3, st5)
                c.p(x, 5, st1)
            elif phase == 1:
                c.p(x, 2, cw4)  # bright razor barb glint at top-left of loop!
                c.p(x, 3, st1)
            elif phase == 2:
                c.p(x, 2, st5)
                c.p(x, 4, st3)
            else:
                c.p(x, 3, st3)
                c.p(x, 5, st1)

    def draw_ns_wire(ya: int, yb: int) -> None:
        for y in range(ya, yb + 1):
            phase = y % 4
            if phase == 0:
                c.p(6, y, cw4)
                c.p(8, y, st1)
            elif phase == 1:
                c.p(5, y, st5)
                c.p(7, y, st3)
            elif phase == 2:
                c.p(6, y, st3)
                c.p(9, y, st5)
            else:
                c.p(8, y, st3)

    if w:
        draw_ew_wire(0, 7)
    if e:
        draw_ew_wire(8, 15)
    if not (w or e or n or s):
        draw_ew_wire(4, 11)
    if n:
        draw_ns_wire(0, 4)
    if s:
        draw_ns_wire(9 if (w or e) else 4, 15)

    return c.to_image()


# ==============================================================================
# 3. JERSEY-BARRIER — Beveled trapezoidal concrete roadblock + hazard chevrons
# ==============================================================================
def build_jersey_barrier(mask: int) -> Image.Image:
    c = Canvas()
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_deep = R["kuro"][0]
    sh_soft = R["asphalt"][0]
    ku0, ku1, ku2 = R["kuro"][0], R["kuro"][1], R["kuro"][2]
    pv0, pv1 = R["pavement"][0], R["pavement"][1]
    cn0, cn1, cn2, cn3, cn4, cn5, cn6 = R["concrete"]
    sn2, sn4 = R["stone"][2], R["stone"][4]
    yl1, yl2, yl3, yl4 = R["yellow"][1], R["yellow"][2], R["yellow"][3], R["yellow"][4]
    or3, or4 = R["orange"][3], R["orange"][4]
    st2, st4 = R["steel"][2], R["steel"][4]

    # --- A. N-S Trapezoidal Concrete Barrier (x=4..11) ---
    def draw_ns_jersey(ya: int, yb: int) -> None:
        for y in range(ya, yb + 1):
            is_joint = y == 8 and (n and s and not w and not e)
            is_scupper = y in (3, 4, 11, 12)
            # Flared west foot (x=4)
            c.p(4, y, pv0 if is_scupper else cn2)
            # West sloped hazard face (x=5) — period-8 yellow/charcoal diagonal ticks
            hz_w = ((y + 1) % 8) < 4
            c.p(5, y, cn1 if is_joint else (yl3 if hz_w else ku2))
            # Sunlit flat top crest (x=6..8)
            if is_joint:
                c.p(6, y, cn2)
                c.p(7, y, cn1)
                c.p(8, y, cn0)
            else:
                c.p(6, y, cn6 if (y % 5 != 2) else cn5)
                c.p(7, y, or4 if y == 7 else (cn5 if (y % 3 != 0) else sn4))
                c.p(8, y, cn4)
            # Shaded east sloped face (x=9)
            hz_e = ((y + 1) % 8) < 4
            c.p(9, y, cn0 if is_joint else (yl1 if hz_e else ku1))
            # Shaded east flared base foot + dark scupper cutouts (x=10)
            c.p(10, y, ku0 if is_scupper else cn0)
            # Grounded east contact shadow (x=11)
            c.p(11, y, sh_deep if not is_scupper else sh_soft)

    if n and not (w or e):
        draw_ns_jersey(0, 15 if s else 12)
        if not s:
            # Trapezoidal stepped south end-face of a pure N-pointing barrier (m_01)
            c.hline(5, 9, 11, cn3)
            c.hline(4, 10, 12, cn1)
            c.hline(4, 10, 13, pv0)
            c.hline(4, 11, 14, sh_deep)
    elif s and not (w or e) and not n:
        # Pure S-pointing barrier (m_04): beveled north end-nose at y=3..4 + run to y=15
        c.hline(6, 8, 3, cn1)
        c.hline(5, 9, 4, cn5)
        draw_ns_jersey(5, 15)

    # --- B. E-W Trapezoidal Concrete Barrier (y=3..14) ---
    if w or e or not (n or s):
        has_ns = n or s
        # When turning into N/S (L-corner or side-T), align outer edge flush with N-S barrier (x=4..10);
        # when free-standing dead-end (m_02, m_08, m_00), expose stepped trapezoidal concrete end!
        x0_top = 0 if w else (6 if has_ns else 3)
        x1_top = 15 if e else (8 if has_ns else 12)
        x0_Mid = 0 if w else (5 if has_ns else 2)
        x1_Mid = 15 if e else (9 if has_ns else 13)
        x0_bot = 0 if w else (4 if has_ns else 1)
        x1_bot = 15 if e else (10 if has_ns else 14)

        # 1. Back rim & lifting steel pin / reflector tab (y=3)
        for x in range(x0_top, x1_top + 1):
            if x in (4, 11) and (w or e):
                c.p(x, 3, st4)  # steel rebar lifting loop
            elif x == 8:
                c.p(x, 3, or4)  # top amber safety reflector stud
            else:
                c.p(x, 3, cn1)

        # 2. Sunlit flat top crest (y=4..5) + upper bevel shoulder (y=6)
        for x in range(x0_top, x1_top + 1):
            is_seam = (x == 0 and w and e)
            if x == x0_top and not w:
                c.p(x, 4, cn3)
                c.p(x, 5, cn2)
                c.p(x, 6, cn1)
            elif x == x1_top and not e:
                c.p(x, 4, cn1)
                c.p(x, 5, cn0)
                c.p(x, 6, pv0)
            elif is_seam:
                # Subtle concrete segment expansion joint
                c.p(x, 4, cn3)
                c.p(x, 5, cn2)
                c.p(x, 6, cn1)
            else:
                chip = h2(x, 4, 19) > 215
                c.p(x, 4, sn4 if chip else (cn6 if x % 3 != 2 else cn5))
                c.p(x, 5, cn5 if (x % 4 != 3) else cn4)
                c.p(x, 6, sn2 if h2(x, 6, 31) > 220 else cn3)

        # 3. Sloped mid-face with weathered diagonal yellow/charcoal hazard chevrons (y=7..9)
        for y in range(7, 10):
            for x in range(x0_Mid, x1_Mid + 1):
                if (x == x0_Mid and not w) or (x == x1_Mid and not e):
                    c.p(x, y, cn2 if x == x0_Mid else cn0)
                    continue
                # Period-8 diagonal "///" hazard chevrons (seamless across x=15 -> 0!)
                stripe = (x + y) % 8
                weathered = h2(x, y, 77) > 225
                if stripe < 4:
                    if weathered:
                        c.p(x, y, cn3)  # chipped paint revealing raw concrete
                    elif y == 7:
                        c.p(x, y, yl4 if stripe in (1, 2) else yl3)
                    elif y == 8:
                        c.p(x, y, yl3 if stripe != 3 else or3)
                    else:
                        c.p(x, y, yl2 if stripe != 0 else yl1)
                else:
                    if weathered:
                        c.p(x, y, cn2)
                    elif y == 7:
                        c.p(x, y, ku2)
                    elif y == 8:
                        c.p(x, y, ku1)
                    else:
                        c.p(x, y, ku0)

        # 4. Flared trapezoidal base foot + recessed dark forklift/drainage slots (y=10..13)
        for x in range(x0_bot, x1_bot + 1):
            if x == x0_bot and not w:
                c.p(x, 10, cn2)
                c.p(x, 11, cn1)
                c.p(x, 12, pv0)
                c.p(x, 13, sh_deep)
                continue
            if x == x1_bot and not e:
                c.p(x, 10, cn0)
                c.p(x, 11, pv0)
                c.p(x, 12, pv0)
                c.p(x, 13, sh_deep)
                continue

            is_slot = x in (3, 4, 11, 12) and (x0_bot + 1 < x < x1_bot - 1)
            c.p(x, 10, cn4 if x % 5 != 0 else sn4)  # sunlit upper lip of flared skirt
            c.p(x, 11, cn1 if is_slot else cn2)
            if is_slot:
                # Dark recessed forklift slot cutout
                c.p(x, 12, ku0)
                c.p(x, 13, sh_deep)
            else:
                c.p(x, 12, cn1)
                c.p(x, 13, pv0)
            c.p(x, 14, sh_deep)

        if not e and x1_bot + 1 < T:
            c.p(x1_bot + 1, 12, sh_soft)
            c.p(x1_bot + 1, 13, sh_deep)
            c.p(x1_bot + 1, 14, sh_soft)

        # 5. Seamless Mitered Corners & T / Cross Intersections with N and S!
        if n:
            draw_ns_jersey(0, 3)
            # Miter top sunlit crest smoothly from N leg (x=6..8) into E-W crest (y=4..5)
            for y in range(3, 6):
                c.p(5, y, cn3 if not w else cn5)
                c.p(6, y, cn6)
                c.p(7, y, cn5)
                c.p(8, y, cn4)
                if not e:
                    c.p(9, y, cn2)
                    c.p(10, y, cn0)
        if s:
            # Extend N-S barrier cleanly southward from the E-W barrier (y=10..15)
            draw_ns_jersey(11, 15)
            # Miter the sunlit top crest T/L-turn down across the E-W face!
            for y in range(5, 12):
                if not w:
                    c.p(4, y, cn2)
                    c.p(5, y, yl3 if ((y + 1) % 8) < 4 else ku2)
                c.p(6, y, cn6)
                c.p(7, y, cn5)
                c.p(8, y, cn4)
                if not e:
                    c.p(9, y, yl1 if ((y + 1) % 8) < 4 else ku1)
                    c.p(10, y, cn0)

    return c.to_image()


# ==============================================================================
# 4. IRON-PARK-FENCE — Ornate dark wrought-iron railing + spearpoints + stone piers
# ==============================================================================
def build_iron_park_fence(mask: int) -> Image.Image:
    c = Canvas()
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_deep = R["kuro"][0]
    sh_soft = R["asphalt"][0]
    ku0, ku1, ku2, ku3 = R["kuro"][0], R["kuro"][1], R["kuro"][2], R["kuro"][3]
    nv0 = R["navy"][0]
    st2, st3, st4, st5 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5]
    kw3, kw5 = R["kawara"][3], R["kawara"][5]
    # Gilded antique-brass spearpoint finial accents
    br_d, br_m, br_h, br_spec = (
        R["straw"][1],
        R["straw"][3],
        R["yellow"][3],
        R["cream"][4],
    )
    # Carved ashlar stone corner pillar tones
    sn0, sn1, sn2, sn3, sn4, sn5, sn6 = R["stone"]
    cn5, cn6 = R["concrete"][5], R["concrete"][6]

    is_straight_ew = w and e and not n and not s
    is_straight_ns = n and s and not w and not e

    # --- A. Horizontal E-W Wrought-Iron Railing with alpha=0 gaps between pickets ---
    def draw_ew_iron_wing(xa: int, xb: int, picket_xs: tuple[int, ...]) -> None:
        # Twin horizontal wrought-iron rails: upper rail y=4..5, lower rail y=11..12
        for x in range(xa, xb + 1):
            c.p(x, 4, kw5 if (x % 3 != 0) else st4)
            c.p(x, 5, ku1)
            c.p(x, 11, st3 if (x % 2 == 0) else kw3)
            c.p(x, 12, ku0)
            # Note: y=6..10 and y=13 between pickets stay CLEAR (alpha=0)!

        # Crisp vertical pickets with gilded spearpoint finials & 2px alpha=0 gaps!
        for px in picket_xs:
            if not (xa <= px <= xb):
                continue
            # Spearpoint finial (y=2..3) above upper rail
            c.p(px, 2, br_spec if px in (1, 11) else br_h)
            c.p(px, 3, br_m)
            # Riveted collar on upper rail
            c.p(px, 4, st5)
            c.p(px, 5, ku2)
            # Vertical wrought-iron picket bar (y=6..10)
            c.p(px, 6, kw3)
            c.p(px, 7, st3)
            c.p(px, 8, ku2)
            c.p(px, 9, ku1)
            c.p(px, 10, nv0)
            # Lower rail intersection boss + base shoe + grounded shadow
            c.p(px, 11, st4)
            c.p(px, 12, ku1)
            c.p(px, 13, ku0)
            c.p(px, 14, sh_soft)

    if w:
        draw_ew_iron_wing(0, 6 if is_straight_ew else 5, (1, 4))
    if e:
        draw_ew_iron_wing(9 if is_straight_ew else 10, 15, (11, 14))

    # --- B. Vertical N-S Foreshortened Wrought-Iron Railing (x=7..9) ---
    def draw_ns_iron_wing(ya: int, yb: int) -> None:
        for y in range(ya, yb + 1):
            # Foreshortened iron bar + periodic spearpoint finial peaks every 3px
            if y % 3 == 1:
                c.p(6, y, br_h)  # gilded finial tip peeking left!
                c.p(7, y, kw5)
                c.p(8, y, ku2)
                c.p(9, y, sh_deep)
            elif y % 3 == 2:
                c.p(7, y, st4)
                c.p(8, y, ku1)
                c.p(9, y, sh_soft)
            else:
                # Subtle picket/rail rhythm with x=6 alpha=0 gap
                c.p(7, y, kw3)
                c.p(8, y, nv0)
                c.p(9, y, ku0)

    if n:
        draw_ns_iron_wing(0, 4 if is_straight_ns else 2)
    if s:
        draw_ns_iron_wing(10 if is_straight_ns else 12, 15)

    # --- C. Central Support: Sleek Cast-Iron Standard on Straight Runs vs Stone-Capped Pillar ---
    if is_straight_ew:
        # Ornate cast-iron master standard at x=7..8 (keeps 2px alpha=0 gaps at x=5..6 & 9..10!)
        c.p(7, 1, br_spec)
        c.p(8, 1, br_d)
        c.p(7, 2, br_h)
        c.p(8, 2, ku2)
        c.p(7, 3, st4)
        c.p(8, 3, ku1)
        for y in range(4, 13):
            if y in (4, 11):
                c.p(7, y, st5)
                c.p(8, y, kw3)
            else:
                c.p(7, y, kw3 if y < 9 else ku3)
                c.p(8, y, ku1)
        # Cast-iron flanged pedestal base (x=6..9, y=13..14)
        c.p(6, 13, ku2)
        c.p(7, 13, st4)
        c.p(8, 13, ku2)
        c.p(9, 13, ku0)
        c.hline(6, 9, 14, sh_deep)
    elif is_straight_ns:
        # Ornate cast-iron N-S master standard mid-span (y=4..10) with gilded finial
        c.p(7, 3, br_spec)
        c.p(8, 3, br_m)
        c.p(6, 4, st3)
        c.p(7, 4, st5)
        c.p(8, 4, ku2)
        c.p(9, 4, ku0)
        for y in range(5, 10):
            c.p(6, y, ku2 if y == 7 else CLEAR if c.get(6, y) == CLEAR else c.get(6, y))
            c.p(7, y, kw5 if y < 8 else st4)
            c.p(8, y, ku2 if y < 8 else ku1)
            c.p(9, y, ku0)
        c.p(10, 9, sh_soft)
        c.p(10, 10, sh_deep)
    else:
        # Stone-capped masonry corner / end / junction pillar (x=5..10 cap, x=6..9 shaft)
        # Gilded finial orb atop pyramid stone cap (y=1)
        c.p(7, 1, br_spec)
        c.p(8, 1, br_h)
        # Beveled pyramid stone cap (y=2..4, x=5..10)
        c.p(6, 2, cn6)
        c.p(7, 2, cn6)
        c.p(8, 2, sn5)
        c.p(9, 2, sn2)

        c.p(5, 3, sn4)
        c.p(6, 3, cn6)
        c.p(7, 3, cn5)
        c.p(8, 3, sn4)
        c.p(9, 3, sn2)
        c.p(10, 3, sn0)

        c.p(5, 4, sn2)
        c.p(6, 4, sn4)
        c.p(7, 4, sn3)
        c.p(8, 4, sn2)
        c.p(9, 4, sn1)
        c.p(10, 4, sn0)

        # Dressed ashlar stone shaft (y=5..12, x=6..9)
        for y in range(5, 13):
            if y == 5:
                # Underside shadow of overhanging stone cap
                c.p(6, y, sn2)
                c.p(7, y, sn2)
                c.p(8, y, sn1)
                c.p(9, y, sn0)
            elif y == 9:
                # Carved horizontal stone mortar joint
                c.p(6, y, sn3)
                c.p(7, y, sn2)
                c.p(8, y, sn1)
                c.p(9, y, sn0)
            else:
                c.p(6, y, sn5 if y < 9 else sn4)
                c.p(7, y, cn5 if y < 8 else sn4)
                c.p(8, y, sn3 if y < 9 else sn2)
                c.p(9, y, sn1)

        # Molded stone base plinth & grounded shadow
        if not s:
            c.p(5, 13, sn2)
            c.p(6, 13, sn5)
            c.p(7, 13, sn4)
            c.p(8, 13, sn3)
            c.p(9, 13, sn1)
            c.p(10, 13, sn0)
            c.hline(5, 10, 14, sh_deep)
            c.p(11, 14, sh_soft)
            c.hline(6, 9, 15, sh_soft)
        else:
            # Molded stone collar at y=12 while allowing N-S iron railing to exit y=13..15
            c.p(5, 12, sn1)
            c.p(6, 12, sn4)
            c.p(10, 12, sn0)
            c.p(10, 13, sh_deep)

    return c.to_image()


# ==============================================================================
# 5. CYBER-LASER — Armored sci-fi emitter pylons + twin cyan/teal plasma beams
# ==============================================================================
def build_cyber_laser(mask: int) -> Image.Image:
    c = Canvas()
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_deep = R["kuro"][0]
    sh_soft = R["asphalt"][0]
    ku0, ku1, ku2 = R["kuro"][0], R["kuro"][1], R["kuro"][2]
    nv0 = R["navy"][0]
    tl_arm0, tl_arm1, tl_arm2 = R["tile"][0], R["tile"][1], R["tile"][2]
    st1, st2, st3, st4, st5 = (
        R["steel"][1],
        R["steel"][2],
        R["steel"][3],
        R["steel"][4],
        R["steel"][5],
    )
    cw2, cw4, cw5 = R["coolwhite"][2], R["coolwhite"][4], R["coolwhite"][5]

    # Glowing cyan / teal plasma ramp
    bm_fringe_d = R["teal"][1]
    bm_fringe_m = R["glass"][2]
    bm_glow_m = R["teal"][2]
    bm_glow_b = R["glass"][3]
    bm_arc = R["teal"][4]
    bm_sky = R["glass"][5]
    bm_core_t = R["teal"][5]
    bm_core_g = R["glass"][6]
    bm_hot = cw5

    # Indicator LEDs
    led_amb_hi = R["orange"][4]
    led_amb_lo = R["orange"][2]
    led_red_hi = R["red"][4]
    led_red_lo = R["red"][2]

    # --- A. Twin Horizontal Glowing Plasma Beams (alpha=0 air gap at y=7..8!) ---
    def draw_ew_plasma(xa: int, xb: int) -> None:
        for x in range(xa, xb + 1):
            pulse = (x % 4) in (1, 2)
            # Upper plasma beam (y=4..6)
            c.p(x, 4, bm_arc if pulse else bm_glow_b)
            c.p(x, 5, bm_hot if (x % 4 == 1) else (bm_core_g if pulse else bm_core_t))
            c.p(x, 6, bm_glow_m if pulse else bm_fringe_m)
            # y=7..8 is STRICTLY CLEAR (alpha=0 gap between twin beams!)
            # Lower plasma beam (y=9..11)
            c.p(x, 9, bm_arc if not pulse else bm_glow_b)
            c.p(x, 10, bm_hot if (x % 4 == 3) else (bm_core_t if not pulse else bm_core_g))
            c.p(x, 11, bm_fringe_m if not pulse else bm_fringe_d)
            # y=12..15 stays CLEAR under floating beams!

    if w:
        draw_ew_plasma(0, 5)
    if e:
        draw_ew_plasma(10, 15)

    # --- B. Twin Parallel Vertical N-S Plasma Beams (alpha=0 gap at x=7..8!) ---
    # Left beam at x=5..6 (core x=6), 2px alpha=0 gap at x=7..8, right beam at x=9..10 (core x=9)
    def draw_ns_plasma(ya: int, yb: int) -> None:
        for y in range(ya, yb + 1):
            pulse = (y % 2) == 0
            c.p(5, y, bm_fringe_m if pulse else bm_fringe_d)
            c.p(6, y, bm_hot if pulse else bm_core_g)
            # x=7, x=8 left CLEAR (alpha=0 gap between twin vertical beams!)
            c.p(9, y, bm_core_t if pulse else bm_hot)
            c.p(10, y, bm_fringe_d if pulse else bm_glow_m)

    if n:
        draw_ns_plasma(0, 2)
    if s:
        draw_ns_plasma(13, 15)

    # --- C. Central Sleek Armored Sci-Fi Emitter Pylon (x=5..10, y=2..14) ---
    # 1. Beveled octagonal titanium top cap + indicator LEDs (y=2..4)
    if not n:
        c.p(6, 2, st4)
        c.p(7, 2, cw4)
        c.p(8, 2, st5)
        c.p(9, 2, st2)
    else:
        # North emitter aperture hoods flanking the twin N beams
        c.p(5, 2, st3)
        c.p(6, 2, bm_hot)
        c.p(7, 2, st5)
        c.p(8, 2, st4)
        c.p(9, 2, bm_core_g)
        c.p(10, 2, st1)

    c.p(5, 3, st3)
    c.p(6, 3, cw4)
    # Indicator LED on crown: crimson standby if isolated (m_00), else amber + cyan active telemetry!
    if mask == 0:
        c.p(7, 3, led_red_hi)
        c.p(8, 3, led_red_lo)
    else:
        c.p(7, 3, led_amb_hi)
        c.p(8, 3, bm_core_g)
    c.p(9, 3, st3)
    c.p(10, 3, tl_arm0)

    c.p(5, 4, st2 if not w else bm_glow_b)
    c.p(6, 4, st5)
    c.p(7, 4, cw2)
    c.p(8, 4, st3)
    c.p(9, 4, st2)
    c.p(10, 4, ku1 if not e else bm_glow_b)

    # 2. Armored dark-steel pylon body + active glowing emitter nozzles (y=5..11)
    for y in range(5, 12):
        # West face (x=5): glowing emitter lens on y=5 & y=10 if W connected, else dark armor bevel
        if w and y in (5, 10):
            c.p(5, y, bm_hot)
            c.p(6, y, bm_core_g)
        elif w and y in (6, 9, 11):
            c.p(5, y, bm_glow_m)
            c.p(6, y, st3)
        else:
            c.p(5, y, st2 if y < 9 else ku2)
            c.p(6, y, st4 if y < 8 else st3)

        # Pylon core vertical energy conduit & armor ribs (x=7..8)
        if y in (6, 9):
            # Horizontal armor rib
            c.p(7, y, st3)
            c.p(8, y, tl_arm1)
        elif y in (7, 8):
            # Recessed vertical plasma core window
            c.p(7, y, bm_core_t if mask != 0 else led_red_lo)
            c.p(8, y, bm_glow_m if mask != 0 else tl_arm0)
        else:
            c.p(7, y, tl_arm2)
            c.p(8, y, tl_arm1)

        # East face (x=9..10): glowing emitter lens on y=5 & y=10 if E connected, else shaded hull
        if e and y in (5, 10):
            c.p(9, y, bm_core_t)
            c.p(10, y, bm_hot)
        elif e and y in (6, 9, 11):
            c.p(9, y, tl_arm1)
            c.p(10, y, bm_glow_m)
        else:
            c.p(9, y, tl_arm1 if y < 9 else tl_arm0)
            c.p(10, y, nv0 if y < 9 else ku0)

    # 3. Heavy bolted anchor baseplate & South emitter nozzles (y=12..14)
    if not s:
        c.p(5, 12, ku2)
        c.p(6, 12, st4)
        c.p(7, 12, st3)
        c.p(8, 12, st2)
        c.p(9, 12, tl_arm1)
        c.p(10, 12, ku0)

        c.p(4, 13, ku1)
        c.p(5, 13, st3)
        c.p(6, 13, st2)
        c.p(7, 13, led_amb_lo if mask != 0 else ku2)
        c.p(8, 13, ku2)
        c.p(9, 13, ku1)
        c.p(10, 13, ku0)
        c.p(11, 13, sh_soft)

        c.hline(5, 10, 14, sh_deep)
        c.p(11, 14, sh_deep)
    else:
        # Twin South emitter nozzles at x=6 and x=9 with alpha=0 split at x=7..8 on y=13..15!
        c.p(5, 12, st2)
        c.p(6, 12, bm_core_g)
        c.p(7, 12, ku1)
        c.p(8, 12, ku1)
        c.p(9, 12, bm_core_t)
        c.p(10, 12, ku0)
        c.p(11, 12, sh_soft)

        c.p(4, 13, sh_soft)
        c.p(11, 13, sh_deep)

    return c.to_image()


# ==============================================================================
# 6. GUARDRAIL — Corrugated silver highway W-beam + I-beam posts + amber reflectors
# ==============================================================================
def build_guardrail(mask: int) -> Image.Image:
    c = Canvas()
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    sh_deep = R["kuro"][0]
    sh_soft = R["asphalt"][0]
    ku1 = R["kuro"][1]
    st0, st1, st2, st3, st4, st5, st6 = R["steel"]
    tl1, tl3, tl4 = R["tile"][1], R["tile"][3], R["tile"][4]
    cw1, cw2, cw3, cw4, cw5 = (
        R["coolwhite"][1],
        R["coolwhite"][2],
        R["coolwhite"][3],
        R["coolwhite"][4],
        R["coolwhite"][5],
    )
    # Amber / yellow highway reflector tabs
    or1, or3, or4 = R["orange"][1], R["orange"][3], R["orange"][4]
    yl3, yl4, yl5 = R["yellow"][3], R["yellow"][4], R["yellow"][5]

    # --- A. Bolted Steel I-Beam Support Post (x=6..9) ---
    # Visible top flange above rail (y=3..4) and anchored legs below W-beam (y=11..14)
    def draw_ibeam_post(show_bottom_legs: bool = True) -> None:
        # Top I-beam flange & blockout bracket (y=3..4)
        c.p(6, 3, st3)
        c.p(7, 3, cw4)
        c.p(8, 3, st5)
        c.p(9, 3, st1)

        c.p(6, 4, st2)
        c.p(7, 4, st4)
        c.p(8, 4, st1)
        c.p(9, 4, st0)

        if show_bottom_legs:
            # Exposed I-beam flanges & recessed web below the W-beam (y=11..13)
            for y in range(11, 14):
                c.p(6, y, st4 if y == 11 else st3)  # sunlit west flange
                c.p(7, y, st1)                       # recessed dark I-web
                c.p(8, y, tl1 if y < 13 else st0)    # shaded inner web
                c.p(9, y, st2 if y == 11 else st0)   # east flange
            c.p(10, 13, sh_soft)
            c.hline(6, 10, 14, sh_deep)

    # --- B. Vertical N-S Corrugated Guardrail (x=5..10) ---
    def draw_ns_guardrail(ya: int, yb: int) -> None:
        for y in range(ya, yb + 1):
            is_post = (y % 8) in (2, 3)
            # West outer rolled edge (x=5)
            c.p(5, y, st2 if (y % 4 != 0) else st1)
            # Sunlit outer flute crest (x=6)
            c.p(6, y, cw5 if (y % 5 == 1) else cw4)
            # Recessed W-valley groove (x=7) with amber reflector tabs at post intervals
            if y in (3, 11):
                c.p(7, y, yl4)
                c.p(8, y, or3)
            else:
                c.p(7, y, tl1 if (y % 2 == 0) else st2)
                c.p(8, y, st5 if (y % 3 != 0) else cw3)
            # East I-beam offset blockout / back edge (x=9) + post shadow (x=10)
            if is_post:
                c.p(9, y, st3)
                c.p(10, y, st0)
                c.p(11, y, sh_soft)
            else:
                c.p(9, y, st0)
                if y % 2 == 0:
                    c.p(10, y, sh_soft)

    if (n or s) and not (w or e):
        y0 = 0 if n else 3
        y1 = 15 if s else 12
        draw_ns_guardrail(y0, y1)
        if not n:
            # Flared north bullnose end-cap (y=2..3)
            c.hline(6, 8, 2, cw4)
            c.p(5, 3, cw3)
            c.p(9, 3, st1)
        if not s:
            # Rounded south bullnose terminal + exposed I-beam post base (y=12..14)
            c.p(5, 11, st2)
            c.p(6, 11, cw4)
            c.p(7, 11, yl5)
            c.p(8, 11, or4)
            c.p(9, 11, st1)
            draw_ibeam_post(show_bottom_legs=True)

    # --- C. Horizontal E-W Corrugated Double-Flute W-Beam (y=5..11) ---
    if w or e or not (n or s):
        has_ns = n or s
        draw_ibeam_post(show_bottom_legs=not s)

        x0 = 0 if w else (5 if has_ns else (2 if e else 4))
        x1 = 15 if e else (9 if has_ns else (13 if w else 11))

        for x in range(x0, x1 + 1):
            # Subtle diagonal metallic sheen across the galvanized W-beam
            sheen = ((x + 2) % 8) in (0, 1, 2)
            spec = ((x + 2) % 8) == 1

            # y=5: Top rolled steel rim
            c.p(x, 5, st2 if (x % 8 == 0) else (cw3 if sheen else st4))
            # y=6: Upper convex flute crown (bright specular silver!)
            c.p(x, 6, cw5 if spec else (cw4 if sheen else st6))
            # y=7: Upper flute lower slope
            c.p(x, 7, cw2 if sheen else st4)
            # y=8: Deep recessed central valley of W-beam
            c.p(x, 8, tl1 if (x % 2 == 0) else st1)
            # y=9: Lower convex flute crown
            c.p(x, 9, cw4 if spec else (cw3 if sheen else st5))
            # y=10: Lower flute shaded underside
            c.p(x, 10, tl4 if sheen else st3)
            # y=11: Bottom rolled lip (leaves y=12..13 alpha=0 between posts!)
            if not (6 <= x <= 9 and not s):
                c.p(x, 11, ku1 if x % 2 == 0 else st0)
            else:
                c.p(x, 11, st0)

            # Grounded subtle under-rail drop shadow ticks on y=14 (with alpha=0 air at y=12..13!)
            if (x < 6 or x > 9) and not (s and 5 <= x <= 10):
                if x % 2 == 1:
                    c.p(x, 14, sh_soft)

        # Bolted splice plate + glowing Amber roadside reflector tab in the W-beam valley (x=7..8, y=7..9)
        c.p(6, 6, st5)
        c.p(9, 6, st5)
        c.p(7, 7, or4)
        c.p(8, 7, yl5)
        c.p(6, 8, st3)   # hex splice bolt left
        c.p(7, 8, yl4)   # bright amber reflector core
        c.p(8, 8, or3)   # amber reflector right bevel
        c.p(9, 8, or1)   # reflector housing shadow
        c.p(6, 9, st4)
        c.p(9, 9, st4)

        # Curved Highway Bullnose Terminal End-Shoes ONLY on true exposed dead-ends (not L-corners)!
        if not w and e and not has_ns:
            # Left flared rounded bullnose spoon terminal (x=1..3, y=5..11)
            c.p(2, 5, cw4)
            c.p(1, 6, cw4)
            c.p(2, 6, cw5)
            c.p(1, 7, cw3)
            c.p(2, 7, yl4)
            c.p(1, 8, st4)
            c.p(2, 8, or3)
            c.p(1, 9, cw3)
            c.p(2, 9, st5)
            c.p(1, 10, st2)
            c.p(2, 10, st3)
            c.p(2, 11, st0)
            c.p(2, 14, sh_soft)
        elif not e and w and not has_ns:
            # Right flared rounded bullnose spoon terminal (x=12..14, y=5..11)
            c.p(13, 5, st4)
            c.p(13, 6, cw4)
            c.p(14, 6, st5)
            c.p(13, 7, yl4)
            c.p(14, 7, st4)
            c.p(13, 8, or3)
            c.p(14, 8, st2)
            c.p(13, 9, st5)
            c.p(14, 9, st3)
            c.p(13, 10, st2)
            c.p(14, 10, st1)
            c.p(13, 11, st0)
            c.p(14, 14, sh_deep)
        elif not w and not e and not n and not s:
            # Isolated m_00 heavy highway bollard / dual-reflector end post
            c.p(3, 6, cw4)
            c.p(3, 7, cw3)
            c.p(3, 8, st2)
            c.p(3, 9, st4)
            c.p(3, 10, st1)
            c.p(12, 6, st5)
            c.p(12, 7, st3)
            c.p(12, 8, st1)
            c.p(12, 9, st3)
            c.p(12, 10, st0)

        # Seamless Curved Corrugated Miter Plates for N / S L-corners, T-junctions & Cross!
        if n:
            draw_ns_guardrail(0, 5)
            # Smoothly miter N flute into E-W upper flute (x=5..9, y=4..6)
            c.p(5, 5, st3 if not w else cw4)
            c.p(6, 5, cw5)
            c.p(7, 5, tl1)
            c.p(8, 5, cw3)
            if not e:
                c.p(9, 5, st1)
        if s:
            draw_ns_guardrail(10, 15)
            # Smoothly turn corrugated W-flute southward across y=7..11
            for y in range(7, 12):
                if not w:
                    c.p(5, y, st2)
                c.p(6, y, cw4)
                c.p(7, y, yl4 if y == 8 else tl1)
                c.p(8, y, or3 if y == 8 else st5)
                if not e:
                    c.p(9, y, st0)

    return c.to_image()


BUILDERS = {
    "chainlink": build_chainlink,
    "sandbag-barricade": build_sandbag_barricade,
    "jersey-barrier": build_jersey_barrier,
    "iron-park-fence": build_iron_park_fence,
    "cyber-laser": build_cyber_laser,
    "guardrail": build_guardrail,
}


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    VQA_DIR.mkdir(parents=True, exist_ok=True)
    charset = CHARSET_PATH if CHARSET_PATH.is_file() else None

    total_ok = 0
    total_cnt = 0
    print("=== OGv2 Pack B Batch 1 (6 Modern/Apocalypse 16-Mask Fences & Barricades) ===")

    for slug, fn in BUILDERS.items():
        sdir = PACK_DIR / slug
        sdir.mkdir(parents=True, exist_ok=True)
        slug_colors: set[tuple[int, int, int]] = set()
        min_c = 999
        max_c = 0
        slug_ok = 0

        for m in range(16):
            im = fn(m)
            out_p = sdir / f"m_{m:02d}.png"
            im.save(out_p)

            rep = verify_sprite(out_p, allowed, forbid_pure_black=True)
            total_cnt += 1
            if not rep.ok:
                print(f"  [FAIL] {slug}/m_{m:02d}.png: {rep.errors}")
            else:
                slug_ok += 1
                total_ok += 1

            px_iter = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
            for r, g, b, a in px_iter:
                if a == 255:
                    slug_colors.add((r, g, b))
            min_c = min(min_c, rep.unique_colors)
            max_c = max(max_c, rep.unique_colors)

        sheet_p = VQA_DIR / f"{slug}_sheet.png"
        render_terrain_qa_sheet(
            sdir,
            sheet_p,
            topology="16-mask",
            charset_png=charset,
            scale=3,
        )
        status = "PASS" if slug_ok == 16 else "FAIL"
        print(
            f"  {slug:18s} | {slug_ok:2d}/16 {status} | "
            f"union_colors={len(slug_colors):2d} (per-mask {min_c:2d}..{max_c:2d}) | "
            f"pv=0 av=0 black=0 | sheet={sheet_p}"
        )

    print(f"TOTAL: {total_ok}/{total_cnt} PASS")
    return 0 if total_ok == total_cnt else 1


if __name__ == "__main__":
    raise SystemExit(main())
