#!/usr/bin/env python3
"""G09 — Farm-Valley Cozy Farmhouse Interiors B (Gold Standard 1-Pass Generator).

Produces ONLY the 4 assigned sprites into an output directory (default:
tiledata/farm-valley/ogv2-w12/_stage_g09):
  1. fm-in-quilt-bed.png           (3x3 = 48x48px)
  2. fm-in-brick-fireplace.png     (4x3 = 64x48px)
  3. fm-in-seed-apron-cupboard.png (3x3 = 48x48px)
  4. fm-in-farm-ledger-desk.png    (3x2 = 48x32px)

Anchored strictly to object-gen-v2 Gold Standard references:
  - harness/object-gen-v2/references/mc-c-campus-aid-counter.png
  - harness/object-gen-v2/references/mc-c-campus-carrel.png
  - harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_OUT = REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g09"


def load_ramps(palette_path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            h = hx.lstrip("#")
            cols.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
        ramps[name] = cols
    return ramps


class PixelCanvas:
    """Bounds-safe RGBA pixel canvas locked strictly to fable-city ramps."""

    def __init__(self, width: int, height: int, ramps: dict[str, list[tuple[int, int, int, int]]]):
        self.w = width
        self.h = height
        self.ramps = ramps
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.pix = self.img.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = self.c(ramp, idx)

    def erase(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, ramp, idx)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, ramp, idx)

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, ramp, idx)

    def plank_fill_h(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        base_idx: int,
        hi_idx: int,
        lo_idx: int,
        seed: int = 7,
    ) -> None:
        """Warm horizontal wood grain fill with subtle sunlit top-left falloff."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                h = ((x * 13 + y * 29 + seed * 17) ^ (y * 7)) % 19
                idx = base_idx
                if y == y0 or (x - x0 < (x1 - x0) // 3 and h in (0, 1, 2)):
                    idx = hi_idx
                elif h in (3, 4):
                    idx = hi_idx if (x + y) % 2 == 0 else base_idx
                elif h in (14, 15, 16) or (x1 - x < 3 and y > y0):
                    idx = lo_idx
                self.px(x, y, ramp, idx)

    def plank_fill_v(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        base_idx: int,
        hi_idx: int,
        lo_idx: int,
        seed: int = 11,
    ) -> None:
        """Warm vertical wood grain fill for stiles, raised panels, and legs."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                h = ((y * 11 + x * 31 + seed * 13) ^ (x * 5)) % 17
                idx = base_idx
                if x == x0 and y < (y0 + y1) // 2 + 2:
                    idx = hi_idx
                elif h in (1, 2) and y - y0 < (y1 - y0) * 2 // 3:
                    idx = hi_idx
                elif h in (13, 14) or x == x1:
                    idx = lo_idx
                self.px(x, y, ramp, idx)

    def soft_floor_shadow(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        contact_spans: list[tuple[int, int, int]],
    ) -> None:
        """2-to-3 tone pavement[0..2] ground shadow anchored to mc-c-campus-carrel."""
        # Outer ambient feather (pavement[2]) with rounded corners
        self.rect(x0, y0, x1, y1, "pavement", 2)
        self.erase(x0, y0)
        self.erase(x1, y0)
        self.erase(x0, y1)
        self.erase(x1, y1)
        # Core cast shadow (pavement[1]) shifted slightly inward-up and right
        if x1 - x0 >= 4 and y1 - y0 >= 1:
            self.rect(x0 + 1, y0, x1 - 1, max(y0, y1 - 1), "pavement", 1)
            self.px(x1 - 1, y1, "pavement", 1)
        # Deep contact shadow (pavement[0]) directly beneath legs / plinths
        for cx0, cx1, cy in contact_spans:
            self.hline(cx0, cx1, cy, "pavement", 0)

    def save_1x(self, out_dir: Path, filename: str) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / filename
        self.img.save(path, format="PNG")
        return path


# =============================================================================
# 1. fm-in-quilt-bed.png (3x3 = 48x48px)
#    Turned-post honey-oak country bed (cedar/wood), plump white ruffled pillows
#    (white/cream), intricate colorful 9-patch star quilt (red/yellow/teal/blue/
#    cream) with soft folds & 2-tone floor shadow.
# =============================================================================


def _draw_turned_bed_post(
    cv: PixelCanvas,
    x0: int,
    y_finial: int,
    y_bot: int,
    is_left: bool,
    has_foot: bool = False,
) -> None:
    """5px-wide sculpted honey-oak turned bedpost with 3D acorn finial & lathe rings."""
    # Post width: x0..x0+4 (5px wide)
    # 1) Acorn / ball finial (y_finial .. y_finial+3)
    yf = y_finial
    # Top tip (3px)
    cv.px(x0 + 1, yf, "cedar", 4 if is_left else 3)
    cv.px(x0 + 2, yf, "cedar", 6 if is_left else 5)
    cv.px(x0 + 3, yf, "wood", 2)
    # Upper belly (5px)
    cv.px(x0, yf + 1, "cedar", 1)
    cv.px(x0 + 1, yf + 1, "cedar", 6)
    cv.px(x0 + 2, yf + 1, "cedar", 5)
    cv.px(x0 + 3, yf + 1, "cedar", 3)
    cv.px(x0 + 4, yf + 1, "wood", 0)
    # Lower belly (5px)
    cv.px(x0, yf + 2, "wood", 0)
    cv.px(x0 + 1, yf + 2, "cedar", 4)
    cv.px(x0 + 2, yf + 2, "cedar", 3)
    cv.px(x0 + 3, yf + 2, "wood", 3)
    cv.px(x0 + 4, yf + 2, "wood", 0)
    # Turned neck collar (3px narrow waist)
    cv.px(x0 + 1, yf + 3, "wood", 1)
    cv.px(x0 + 2, yf + 3, "cedar", 3)
    cv.px(x0 + 3, yf + 3, "wood", 0)

    # 2) 3/4 square post cap block (yf+4 .. yf+5)
    cv.px(x0, yf + 4, "cedar", 1)
    cv.px(x0 + 1, yf + 4, "cedar", 6)
    cv.px(x0 + 2, yf + 4, "cedar", 6)
    cv.px(x0 + 3, yf + 4, "cedar", 4)
    cv.px(x0 + 4, yf + 4, "wood", 0)

    cv.px(x0, yf + 5, "wood", 0)
    cv.px(x0 + 1, yf + 5, "cedar", 5)
    cv.px(x0 + 2, yf + 5, "cedar", 4)
    cv.px(x0 + 3, yf + 5, "wood", 3)
    cv.px(x0 + 4, yf + 5, "wood", 0)

    # 3) Main cylindrical shaft with lathe rings down to y_bot
    for y in range(yf + 6, y_bot + 1):
        rel = y - (yf + 6)
        if has_foot and y == y_bot:
            # Tapered bun foot
            cv.px(x0 + 1, y, "wood", 0)
            cv.px(x0 + 2, y, "wood", 2)
            cv.px(x0 + 3, y, "wood", 0)
            continue
        if rel in (2, 6):
            # Lathe groove ring
            cv.px(x0, y, "wood", 0)
            cv.px(x0 + 1, y, "wood", 3)
            cv.px(x0 + 2, y, "cedar", 2)
            cv.px(x0 + 3, y, "wood", 1)
            cv.px(x0 + 4, y, "wood", 0)
        elif rel in (3, 7):
            # Bright top lip of bead below lathe groove
            cv.px(x0, y, "wood", 0)
            cv.px(x0 + 1, y, "cedar", 6)
            cv.px(x0 + 2, y, "cedar", 5)
            cv.px(x0 + 3, y, "cedar", 3)
            cv.px(x0 + 4, y, "wood", 0)
        else:
            # Smooth turned honey-oak shaft
            hi = 5 if y < (yf + y_bot) // 2 + 2 else 4
            mid = 4 if y < (yf + y_bot) // 2 + 2 else 3
            cv.px(x0, y, "wood", 0)
            cv.px(x0 + 1, y, "cedar", hi)
            cv.px(x0 + 2, y, "cedar", mid)
            cv.px(x0 + 3, y, "wood", 3 if hi == 5 else 2)
            cv.px(x0 + 4, y, "wood", 0)


def _draw_ruffled_pillow(cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int, tilt_seed: int) -> None:
    """Plump white country pillow with scalloped eyelet lace ruffle & soft cotton contour."""
    # Drop shadow onto sheet beneath pillow (1-2px below/right)
    cv.hline(x0 + 1, x1, y1 + 1, "cream", 2)
    cv.px(x1 + 1, y0 + 2, "cream", 2)
    for y in range(y0 + 3, y1 + 1):
        cv.px(x1 + 1, y, "cream", 2)

    # Scalloped eyelet ruffle perimeter (soft white/cream tones, zero black outline!)
    for x in range(x0, x1 + 1):
        ruffle_up = (x + tilt_seed) % 2 == 0
        # Top ruffle edge
        cv.px(x, y0, "white", 5 if ruffle_up else 2)
        if not ruffle_up:
            cv.px(x, y0 + 1, "white", 6)
        # Bottom ruffle edge
        cv.px(x, y1, "white", 1 if ruffle_up else 3)
        cv.px(x, y1 - 1, "cream", 4 if ruffle_up else 5)

    for y in range(y0 + 1, y1):
        ruffle_side = (y + tilt_seed) % 2 == 0
        cv.px(x0, y, "white", 4 if ruffle_side else 2)
        cv.px(x1, y, "white", 1 if ruffle_side else 2)

    # Corner softening (remove boxy corners for puffy pillow silhouette)
    cv.erase(x0, y0)
    cv.erase(x1, y0)
    cv.px(x0, y1, "cream", 3)
    cv.px(x1, y1, "cream", 2)

    # Plump inner pillow crown (x0+1..x1-1, y0+1..y1-1)
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            # Distance from sunlit upper-left crown
            dx = (x - (cx - 1.5)) / 5.5
            dy = (y - (cy - 1.0)) / 3.2
            d2 = dx * dx + dy * dy
            if d2 < 0.38:
                cv.px(x, y, "white", 6)
            elif d2 < 0.85:
                cv.px(x, y, "white", 5)
            elif y < cy + 0.5:
                cv.px(x, y, "white", 4)
            else:
                cv.px(x, y, "cream", 5 if x < cx else 4)

    # Delicate eyelet stitch dots + tiny embroidered rosebud center-corner
    for x in range(x0 + 2, x1 - 1, 2):
        cv.px(x, y0 + 1, "white", 3)
        cv.px(x, y1 - 1, "white", 2)
    # Subtle soft sleep crease near center
    mid_x = (x0 + x1) // 2
    cv.px(mid_x - 1, int(cy) + 1, "white", 3)
    cv.px(mid_x, int(cy) + 1, "white", 3)
    # Tiny country rosebud embroidery on outer corner of pillowcase
    emb_x = x0 + 3 if tilt_seed == 0 else x1 - 3
    cv.px(emb_x, int(cy), "red", 4)
    cv.px(emb_x + (1 if tilt_seed == 0 else -1), int(cy), "midori", 4)


def build_quilt_bed(ramps: dict[str, list[tuple[int, int, int, int]]]) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps)

    # 1) Grounded 2-tone floor shadow (y=42..46, x=3..45)
    cv.soft_floor_shadow(
        x0=3,
        y0=42,
        x1=45,
        y1=46,
        contact_spans=[
            (4, 9, 44),    # left front post foot
            (39, 44, 44),  # right front post foot
            (10, 38, 43),  # deep under-bed shadow behind footboard apron
            (5, 43, 45),   # core cast shadow band
        ],
    )

    # 2) Arched Camelback Honey-Oak Headboard (x=9..38, y=2..17)
    for x in range(9, 39):
        dist = abs(x - 23.5)
        if dist < 6.5:
            y_top = 2
        elif dist < 10.5:
            y_top = 3
        elif dist < 13.0:
            y_top = 4
        else:
            y_top = 5

        # Soft contour above crest
        cv.px(x, y_top, "wood", 0 if x > 26 else 1)
        # 3/4 Top rail plane (2px thick sunlit oak crest!)
        cv.px(x, y_top + 1, "cedar", 6 if x < 28 else 5)
        cv.px(x, y_top + 2, "cedar", 5 if x < 25 else 4)
        # Molded front lip of crest rail + cast shadow onto slats
        cv.px(x, y_top + 3, "wood", 3 if x < 24 else 2)
        cv.px(x, y_top + 4, "wood", 1)

        # Vertical raised headboard panels below rail (y_top+5 .. 16)
        for y in range(y_top + 5, 17):
            # Panel grooves at x=9, 14, 15, 20, 21, 26, 27, 32, 33, 38
            if x in (9, 38):
                cv.px(x, y, "wood", 1)
            elif x in (14, 20, 26, 32):
                cv.px(x, y, "wood", 2)
            elif x in (15, 21, 27, 33):
                cv.px(x, y, "cedar", 5 if y < 12 else 4)
            else:
                grain = ((x * 7 + y * 13) % 9 == 0)
                idx = 4 if (x < 26 and y < 13) else 3
                if grain:
                    idx = max(2, idx - 1)
                cv.px(x, y, "cedar", idx)

    # Carved country heart medallion in center of headboard rail (x=22..25, y=5..7)
    cv.px(22, 5, "red", 2)
    cv.px(23, 5, "wood", 1)
    cv.px(24, 5, "wood", 1)
    cv.px(25, 5, "red", 2)
    cv.hline(22, 25, 6, "red", 3)
    cv.hline(23, 24, 7, "red", 2)

    # Rear Turned Posts (left x=4..8, right x=39..43, y=1..19)
    _draw_turned_bed_post(cv, 4, y_finial=1, y_bot=19, is_left=True, has_foot=False)
    _draw_turned_bed_post(cv, 39, y_finial=1, y_bot=19, is_left=False, has_foot=False)

    # Wooden side rails peeking between rear & front posts (x=6..7 & x=40..41, y=17..22)
    cv.vline(6, 16, 22, "wood", 0)
    cv.vline(7, 16, 22, "cedar", 4)
    cv.vline(40, 16, 22, "cedar", 2)
    cv.vline(41, 16, 22, "wood", 0)

    # 3) Fitted Cream Linen Mattress Top & Turned-Down Sheet Cuff (x=7..40, y=12..20)
    cv.rect(8, 12, 39, 17, "cream", 5)
    cv.hline(8, 39, 12, "cream", 3)
    # Plump white ruffled pillows (left: 9..22, right: 25..38, y=10..16)
    _draw_ruffled_pillow(cv, 9, 10, 22, 16, tilt_seed=0)
    _draw_ruffled_pillow(cv, 25, 10, 38, 16, tilt_seed=1)

    # Crisp folded cream top-sheet cuff across mattress (x=7..40, y=18..20)
    cv.px(6, 18, "cream", 1)
    cv.px(41, 18, "cream", 1)
    for x in range(7, 41):
        # Gentle billow in center of folded sheet
        hi = 6 if x < 33 else 5
        cv.px(x, 18, "cream", hi)
        cv.px(x, 19, "cream", 5 if x < 30 else 4)
        # Tiny alternating red & teal cross-stitch hem embroidery on y=19
        if x % 4 == 1 and 9 <= x <= 38:
            cv.px(x, 19, "red", 3)
        elif x % 4 == 3 and 9 <= x <= 38:
            cv.px(x, 19, "teal", 3)
        # Soft cast crease where folded sheet overlaps star quilt
        cv.px(x, 20, "cream", 2 if x > 12 else 3)
    cv.px(6, 19, "cream", 1)
    cv.px(41, 19, "cream", 0)
    cv.px(6, 20, "red", 1)
    cv.px(41, 20, "red", 1)

    # 4) Intricate Colorful 9-Patch & Lone-Star Country Quilt (y=21..36, x=5..42)
    # Quilt top plane covers x=7..40, y=21..35; draped overhang covers x=5..6 & x=41..42!
    # First build a logical color-map (ramp, base_idx) for the 34x15 top quilt plane (u=0..33, v=0..14)
    # Center (u=10..23, v=1..13 -> 14x13 area): Radiant 8-Point Country Star Medallion!
    # Left (u=1..8) & Right (u=25..32): Authentic 9-Patch & Pinwheel Blocks!
    # Perimeter (u=0, u=33, v=0, v=14): Crimson-red quilted binding & cream sashing!

    for y in range(21, 36):
        v = y - 21  # 0..14
        for x in range(7, 41):
            u = x - 7  # 0..33
            ramp = "cream"
            idx = 5

            # Outer crimson binding along quilt top/bottom/sides
            if v == 0:
                ramp, idx = "red", 4
            elif v == 14:
                ramp, idx = "red", 3
            elif u in (0, 33):
                ramp, idx = "red", 3
            elif u in (9, 24):
                # Vertical cream quilted sashing strips with tiny blue cornerstones
                if v in (1, 7, 13):
                    ramp, idx = "blue", 4
                else:
                    ramp, idx = "cream", 5
            elif 10 <= u <= 23:
                # --- CENTER 14x13 OHIO / LONE STAR MEDALLION ---
                # Center of star at su in [-6.5 .. +6.5], sv in [-6.0 .. +6.0]
                su = u - 16.5
                sv = v - 7.0
                adx = abs(su)
                ady = abs(sv)

                if adx <= 1.6 and ady <= 1.2:
                    # Center 9-patch jewel heart (golden core + teal ring)
                    if adx <= 0.6 and ady <= 0.5:
                        ramp, idx = "yellow", 5
                    else:
                        ramp, idx = "teal", 4
                elif adx + ady <= 4.3:
                    # Inner diamond cardinal points (warm red vs golden-yellow)
                    if adx > ady:
                        ramp, idx = "red", 4
                    elif ady > adx:
                        ramp, idx = "yellow", 4
                    else:
                        ramp, idx = "orange", 4
                elif max(adx, ady) <= 4.6 and (adx <= 3.6 and ady <= 3.6):
                    # Diagonal corner star points (cobalt blue & sage-teal!)
                    if (su * sv) > 0:
                        ramp, idx = "blue", 4
                    else:
                        ramp, idx = "teal", 3
                elif (adx <= 1.6 and ady <= 5.5) or (ady <= 1.2 and adx <= 6.2):
                    # Extended cardinal star tips
                    ramp, idx = "orange" if ady > adx else "yellow", 4
                else:
                    # Quilted cream background around the star with running-stitch diamond echo
                    if int(round(adx + ady)) == 7:
                        ramp, idx = "cream", 4
                    else:
                        ramp, idx = "cream", 5
            else:
                # --- FLANKING LEFT (u=1..8) & RIGHT (u=25..32) 9-PATCH BLOCKS ---
                lu = (u - 1) if u < 9 else (u - 25)  # 0..7 (two 4px columns or 3-2-3 9-patch)
                # Divide v=1..13 into Top 9-Patch (v=1..6), Sashing (v=7), Bottom 9-Patch (v=8..13)
                if v == 7:
                    ramp, idx = ("blue", 4) if lu in (0, 7) else ("cream", 5)
                else:
                    bv = (v - 1) if v < 7 else (v - 8)  # 0..5 -> 3 rows of 2px each (row 0,1,2)
                    pr = bv // 2                        # 0, 1, 2
                    pc = 0 if lu <= 2 else (1 if lu <= 4 else 2)  # 0, 1, 2 (3x3 9-patch!)
                    is_top_block = v < 7
                    is_left_side = u < 9
                    parity = (pr + pc) % 2

                    if (is_left_side and is_top_block) or (not is_left_side and not is_top_block):
                        # Ruby & Gold & Teal 9-patch
                        if pr == 1 and pc == 1:
                            ramp, idx = "yellow", 4
                        elif parity == 0:
                            ramp, idx = "red" if (pr == pc) else "teal", 3
                        else:
                            ramp, idx = "cream", 5
                    else:
                        # Country Blue & Gold & Sage 9-patch
                        if pr == 1 and pc == 1:
                            ramp, idx = "red", 4
                        elif parity == 0:
                            ramp, idx = "blue" if (pr != pc) else "yellow", 4
                        else:
                            ramp, idx = "cream", 5

            # Apply 3D soft mattress curvature + gentle diagonal quilt folds!
            # Top-left warmth (+1), soft drape wave hollows (-1), bottom tuck (-1)
            fold_wave = (x + y * 2) % 11
            delta = 0
            if x < 24 and y < 27 and fold_wave not in (5, 6):
                delta = 1
            elif fold_wave == 6 and 10 <= x <= 37 and 23 <= y <= 33:
                delta = -1
            if y >= 34:
                delta -= 1
            if x >= 38:
                delta -= 1

            cv.px(x, y, ramp, idx + delta)

    # Draped side quilt flaps hanging over left (x=5..6) & right (x=41..42) side rails (y=21..35)
    for y in range(21, 36):
        wy = (y - 21) % 6
        l_ramp = "red" if wy in (0, 5) else ("teal" if wy in (1, 2) else "cream")
        r_ramp = "red" if wy in (0, 5) else ("blue" if wy in (1, 2) else "cream")
        # Left overhang (sunlit top-left edge, scalloped outer edge x=5)
        if y % 4 != 3:
            cv.px(5, y, l_ramp, 1)
            cv.px(6, y, l_ramp, 3)
        else:
            cv.px(5, y, l_ramp, 2)
            cv.px(6, y, l_ramp, 4)
        # Right overhang (shaded side, scalloped outer edge x=42)
        if y % 4 != 1:
            cv.px(41, y, r_ramp, 2)
            cv.px(42, y, r_ramp, 0)
        else:
            cv.px(41, y, r_ramp, 1)
            cv.px(42, y, r_ramp, 0)

    # 5) 3/4 Honey-Oak Footboard (x=9..38, y=34..42) & Turned Front Posts (x=4..8 & x=39..43, y=30..44)
    # Shadow of footboard rail onto tucked quilt edge at y=33
    cv.hline(9, 38, 33, "wood", 1)

    # Footboard 3/4 Top Cap Rail (y=34..36, x=9..38)
    cv.hline(9, 38, 34, "cedar", 6)
    for x in range(9, 39):
        cv.px(x, 35, "cedar", 5 if x < 28 else 4)
        cv.px(x, 36, "wood", 3 if x < 26 else 2)
    # Cast shadow under footboard top rail onto recessed panels
    cv.hline(9, 38, 37, "wood", 1)

    # Three Recessed Coffered Honey-Oak Footboard Panels (y=38..41, x=9..38)
    cv.rect(9, 38, 38, 41, "wood", 2)
    for px0, px1 in ((10, 17), (20, 27), (30, 37)):
        cv.hline(px0, px1, 38, "cedar", 5)
        cv.plank_fill_h(px0, 39, px1, 40, "cedar", base_idx=4, hi_idx=5, lo_idx=3, seed=px0)
        cv.hline(px0, px1, 41, "wood", 2)
        cv.vline(px0, 38, 40, "cedar", 5)
        cv.vline(px1, 39, 41, "wood", 1)

    # Scalloped Country Base Apron of Footboard (y=42..43, x=9..38)
    for x in range(9, 39):
        cv.px(x, 42, "wood", 1 if 15 <= x <= 32 else 2)
        if x in (9, 10, 11, 36, 37, 38):
            # Bracket apron corners joining front posts
            cv.px(x, 43, "wood", 0)

    # Front Turned Posts standing proudly in front of quilt corners & footboard!
    _draw_turned_bed_post(cv, 4, y_finial=30, y_bot=44, is_left=True, has_foot=True)
    _draw_turned_bed_post(cv, 39, y_finial=30, y_bot=44, is_left=False, has_foot=True)

    return cv


# =============================================================================
# 2. fm-in-brick-fireplace.png (4x3 = 64x48px)
#    Warm red-brick hearth (brick, staggered mortar courses & stone hearth slab
#    stone), thick oak mantelpiece (darkwood) displaying brass candlesticks,
#    mantle clock & potted ivy, and roaring log fire (orange/yellow/red) on
#    iron andirons.
# =============================================================================


def _fill_running_bond_brick(
    cv: PixelCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    course_h: int = 4,
    brick_w: int = 7,
) -> None:
    """Warm farmhouse red-brick running bond with soft stone/cream mortar & brick patina."""
    for y in range(y0, y1 + 1):
        cy = (y - y0) % course_h
        row_idx = (y - y0) // course_h
        offset = (brick_w // 2) if (row_idx % 2 == 1) else 0
        is_h_mortar = (cy == course_h - 1)

        for x in range(x0, x1 + 1):
            # Left sunlit edge vs right 3/4 shaded return
            if x == x0:
                cv.px(x, y, "brick", 1 if is_h_mortar else 2)
                continue
            if x == x1:
                cv.px(x, y, "brick", 0)
                continue
            if x == x1 - 1:
                # 1px 3/4 right-side brick depth return
                cv.px(x, y, "stone" if is_h_mortar else "brick", 2 if is_h_mortar else 1)
                continue

            bx = (x - x0 + offset) % brick_w
            brick_id = (x - x0 + offset) // brick_w
            is_v_mortar = (bx == 0) and (x > x0 + 1)

            if is_h_mortar or is_v_mortar:
                # Soft warm lime-sand mortar (only 1-2 steps from brick, zero harsh white grid!)
                m_idx = 4 if (x < (x0 + x1) // 2 and not is_v_mortar) else 3
                cv.px(x, y, "stone", m_idx)
            else:
                # Varied kiln-fired farmhouse brick tones
                h = (brick_id * 17 + row_idx * 31) % 7
                ramp = "brick"
                if h == 0:
                    base = 3
                elif h in (1, 2):
                    base = 4
                elif h in (3, 4):
                    ramp, base = "aka", 4
                elif h == 5:
                    base = 5
                else:
                    ramp, base = "red", 2

                # Top edge of each brick catches light; bottom-right of brick is slightly deeper
                if cy == 0 and bx < brick_w - 1 and x < x1 - 4:
                    idx = min(6, base + 1)
                elif cy == course_h - 2 and bx >= brick_w - 2:
                    idx = max(2, base - 1)
                else:
                    idx = base
                cv.px(x, y, ramp, idx)


def build_brick_fireplace(ramps: dict[str, list[tuple[int, int, int, int]]]) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps)

    # 1) Grounded 2-tone floor shadow across hearth slab + log cradle + tool stand (y=43..47)
    cv.soft_floor_shadow(
        x0=2,
        y0=43,
        x1=62,
        y1=47,
        contact_spans=[
            (3, 9, 45),    # wrought-iron firewood cradle feet
            (8, 56, 45),   # raised flagstone hearth base contact
            (10, 55, 46),  # deep shadow under hearth lip
            (56, 61, 45),  # iron fireside tool stand base
        ],
    )

    # 2) Upper Brick Chimney Breast (x=15..49, y=1..16) with 3/4 Top Crown & Corbel
    # 3/4 Top horizontal crown cap (y=1..3, x=15..49)
    cv.hline(16, 48, 1, "brick", 1)
    cv.hline(16, 48, 2, "stone", 5)
    cv.hline(16, 47, 3, "brick", 6)
    cv.px(48, 3, "brick", 3)
    cv.px(15, 2, "brick", 1)
    cv.px(15, 3, "brick", 2)
    cv.px(49, 2, "brick", 0)
    cv.px(49, 3, "brick", 0)

    # Corbelled brick necking band (y=4..5, x=14..50)
    cv.hline(15, 49, 4, "brick", 5)
    cv.px(14, 4, "brick", 1)
    cv.px(50, 4, "brick", 0)
    for x in range(15, 50):
        cv.px(x, 5, "brick", 2 if x % 3 == 0 else 3)
    cv.px(14, 5, "brick", 1)
    cv.px(50, 5, "brick", 0)

    # Staggered brickwork on upper chimney breast (x=15..49, y=6..16)
    _fill_running_bond_brick(cv, 15, 6, 49, 16, course_h=4, brick_w=7)

    # 3) Lower Wide Red-Brick Hearth Body (x=10..53, y=22..39)
    _fill_running_bond_brick(cv, 10, 22, 53, 39, course_h=4, brick_w=7)

    # 4) Thick Hewn Dark-Oak Mantelpiece (x=8..55, y=16..22) + Carved Corbel Brackets
    # Cast shadow of mantelpiece onto lower brickwork (y=22..23)
    cv.hline(11, 52, 22, "brick", 1)
    cv.hline(12, 52, 23, "brick", 2)

    # Carved dark-oak corbel brackets under left (x=12..15) & right (x=48..51) mantel ends (y=22..25)
    for bx in (12, 48):
        cv.rect(bx, 22, bx + 3, 23, "darkwood", 3)
        cv.px(bx, 22, "darkwood", 5)
        cv.rect(bx + 1, 24, bx + 2, 25, "darkwood", 2)
        cv.px(bx, 23, "darkwood", 1)
        cv.px(bx + 3, 23, "darkwood", 0)
        cv.px(bx + 3, 24, "brick", 1)  # bracket shadow on brick

    # 3/4 Top Plane of Mantelpiece (y=16..18, x=9..54) — crisp 3px visible top surface!
    cv.hline(9, 54, 16, "darkwood", 2)
    for x in range(9, 55):
        # Sunlit honey/darkwood top plane with subtle oak grain
        use_warm = (x < 44) and ((x * 5) % 7 != 0)
        cv.px(x, 17, "wood" if use_warm else "darkwood", 5)
        cv.px(x, 18, "wood" if (x < 38 and x % 4 != 0) else "darkwood", 5 if x < 38 else 4)
    cv.px(8, 17, "darkwood", 1)
    cv.px(8, 18, "darkwood", 1)
    cv.px(55, 17, "darkwood", 0)
    cv.px(55, 18, "darkwood", 0)

    # Thick Hewn Front Timber Face of Mantelpiece (y=19..21, x=8..55)
    cv.px(8, 19, "darkwood", 1)
    cv.px(55, 19, "darkwood", 0)
    for x in range(9, 55):
        # Bright front-top arris bevel at y=19
        cv.px(x, 19, "wood", 5 if x < 34 else 4)
        # Hewn timber face at y=20 with rustic adze checks
        knot = x in (19, 36, 46)
        cv.px(x, 20, "darkwood", 2 if knot else (4 if x < 40 else 3))
        # Dark lower contour of mantel beam at y=21
        cv.px(x, 21, "darkwood", 1 if x < 30 else 0)
    cv.px(8, 20, "darkwood", 1)
    cv.px(8, 21, "darkwood", 0)
    cv.px(55, 20, "darkwood", 0)
    cv.px(55, 21, "darkwood", 0)

    # 5) Mantelpiece Props (sitting IN 3/4 on y=17..18 top plane!)
    # --- Prop A (Left, x=10..21, y=8..25): Terracotta Pot + Cascading Potted Ivy ---
    # Shadow of pot on mantel
    cv.hline(14, 19, 18, "darkwood", 2)
    # Flared terracotta pot (x=13..18, y=13..17)
    cv.hline(13, 18, 13, "aka", 6)
    cv.px(12, 13, "brick", 2)
    cv.px(19, 13, "brick", 1)
    cv.hline(13, 18, 14, "brick", 4)
    for y in range(15, 18):
        cv.px(13, y, "brick", 2)
        cv.px(14, y, "aka", 5)
        cv.px(15, y, "brick", 5)
        cv.px(16, y, "brick", 4)
        cv.px(17, y, "brick", 3)
        cv.px(18, y, "brick", 1)

    # Clustered multi-lobed ivy crown (y=8..14, x=11..20) + cascading left vine (y=15..25, x=9..14)
    ivy_clusters = [
        # (x, y, ramp, idx)
        (14, 8, "foliage", 5), (15, 8, "foliage", 6), (16, 8, "foliage", 4),
        (12, 9, "foliage", 5), (13, 9, "foliage", 6), (14, 9, "foliage", 5),
        (15, 9, "foliage", 4), (16, 9, "foliage", 5), (17, 9, "foliage", 3), (18, 9, "foliage", 2),
        (11, 10, "foliage", 4), (12, 10, "foliage", 6), (13, 10, "foliage", 5),
        (14, 10, "foliage", 3), (15, 10, "foliage", 4), (16, 10, "foliage", 6),
        (17, 10, "foliage", 4), (18, 10, "foliage", 3), (19, 10, "foliage", 1),
        (11, 11, "foliage", 3), (12, 11, "foliage", 5), (13, 11, "foliage", 4),
        (14, 11, "foliage", 2), (15, 11, "foliage", 5), (16, 11, "foliage", 4),
        (17, 11, "foliage", 2), (18, 11, "foliage", 4), (19, 11, "foliage", 3), (20, 11, "foliage", 1),
        (10, 12, "foliage", 4), (11, 12, "foliage", 6), (12, 12, "foliage", 4),
        (13, 12, "foliage", 2), (14, 12, "foliage", 4), (15, 12, "foliage", 3),
        (16, 12, "foliage", 2), (17, 12, "foliage", 5), (18, 12, "foliage", 3), (19, 12, "foliage", 1),
        (11, 13, "foliage", 5), (12, 13, "foliage", 3), (18, 13, "foliage", 4), (19, 13, "foliage", 2),
        # Trailing vine cascading over left mantel front!
        (11, 14, "foliage", 4), (12, 14, "foliage", 5),
        (10, 15, "foliage", 5), (11, 15, "foliage", 3), (12, 15, "foliage", 2),
        (10, 16, "foliage", 6), (11, 16, "foliage", 4),
        (9, 17, "foliage", 4), (10, 17, "foliage", 5), (11, 17, "foliage", 2),
        (10, 18, "foliage", 6), (11, 18, "foliage", 4), (12, 18, "foliage", 2),
        (9, 19, "foliage", 3), (10, 19, "foliage", 5), (11, 19, "foliage", 3),
        (10, 20, "foliage", 4), (11, 20, "foliage", 6), (12, 20, "foliage", 2),
        (10, 21, "foliage", 2), (11, 21, "foliage", 4),
        (11, 22, "foliage", 5), (12, 22, "foliage", 3),
        (10, 23, "foliage", 4), (11, 23, "foliage", 2),
        (11, 24, "foliage", 4),
    ]
    for ix, iy, ir, ii in ivy_clusters:
        cv.px(ix, iy, ir, ii)

    # --- Prop B (Center, x=26..37, y=6..18): Arched Walnut & Brass Mantle Clock ---
    # Clock shadow on mantel top
    cv.hline(26, 38, 18, "darkwood", 2)
    # Top brass finial & arched walnut bonnet (y=6..9)
    cv.px(31, 6, "yellow", 5)
    cv.px(32, 6, "yellow", 3)
    cv.hline(29, 34, 7, "darkwood", 1)
    cv.hline(29, 33, 7, "wood", 5)
    cv.px(27, 8, "yellow", 5)  # left brass spire
    cv.px(36, 8, "yellow", 4)  # right brass spire
    cv.hline(28, 35, 8, "wood", 4)
    cv.px(28, 8, "wood", 6)
    cv.px(35, 8, "darkwood", 2)
    # Clock body case (x=27..36, y=9..17)
    for y in range(9, 18):
        cv.px(27, y, "darkwood", 1)
        cv.px(28, y, "wood", 5 if y < 14 else 4)
        cv.px(35, y, "darkwood", 3)
        cv.px(36, y, "darkwood", 0)
        for x in range(29, 35):
            cv.px(x, y, "darkwood", 3 if y < 15 else 2)
    # Molded brass/walnut clock base plinth (y=17, x=26..37)
    cv.hline(26, 37, 17, "darkwood", 1)
    cv.hline(27, 35, 17, "wood", 4)
    cv.px(27, 17, "yellow", 4)
    cv.px(36, 17, "yellow", 3)
    # Crisp circular cream dial (x=29..34, y=9..14)
    for y in range(9, 15):
        for x in range(29, 35):
            corner = (x in (29, 34)) and (y in (9, 14))
            if corner:
                cv.px(x, y, "yellow", 3)  # brass dial bezel spandrels
            else:
                cv.px(x, y, "cream", 6 if (x + y < 44) else 5)
    # Clock hands at 10:10 + center brass pin
    cv.px(31, 11, "ink", 1)
    cv.px(30, 10, "ink", 1)
    cv.px(32, 11, "ink", 1)
    cv.px(33, 10, "ink", 2)
    cv.px(31, 12, "yellow", 4)
    # Lower glass pendulum window (x=30..33, y=15..16)
    cv.hline(30, 33, 15, "darkwood", 1)
    cv.px(31, 15, "yellow", 5)
    cv.px(32, 15, "yellow", 4)
    cv.px(31, 16, "yellow", 5)
    cv.px(32, 16, "orange", 4)

    # --- Prop C (Right, x=41..53, y=6..18): Pair of Brass Candlesticks + Enamel Matchbox ---
    # Tall brass candlestick (x=42..45, base y=17, taper y=9..12, flame y=6..8)
    cv.hline(42, 45, 17, "yellow", 4)
    cv.px(42, 17, "yellow", 5)
    cv.px(45, 17, "yellow", 2)
    cv.px(46, 18, "darkwood", 2)
    for y in range(13, 17):
        cv.px(43, y, "yellow", 5 if y % 2 == 1 else 4)
        cv.px(44, y, "yellow", 2)
    # Beeswax candle taper
    for y in range(9, 13):
        cv.px(43, y, "white", 6)
        cv.px(44, y, "cream", 4)
    # Warm candle flame + tiny halo dot
    cv.px(43, 8, "yellow", 5)
    cv.px(44, 8, "orange", 4)
    cv.px(43, 7, "orange", 5)
    cv.px(43, 6, "orange", 3)

    # Shorter brass candlestick (x=47..49, base y=17, taper y=11..13, flame y=8..10)
    cv.hline(47, 49, 17, "yellow", 4)
    cv.px(47, 17, "yellow", 5)
    cv.px(49, 17, "yellow", 2)
    cv.px(48, 15, "yellow", 5)
    cv.px(48, 16, "yellow", 3)
    cv.px(48, 14, "yellow", 4)
    for y in range(11, 14):
        cv.px(48, y, "white", 6)
    cv.px(48, 10, "yellow", 5)
    cv.px(48, 9, "orange", 4)

    # Vintage Cobalt-Blue Enamel Match Holder (x=51..54, y=14..17)
    cv.rect(51, 14, 53, 17, "blue", 3)
    cv.px(51, 14, "blue", 5)
    cv.px(52, 14, "blue", 4)
    cv.px(53, 14, "blue", 1)
    cv.vline(53, 15, 17, "blue", 1)
    cv.px(52, 15, "cream", 6)  # tiny match label
    cv.px(52, 13, "red", 4)    # match heads peeking out!

    # 6) Segmental Brick Arch & Recessed Roaring Firebox (x=19..44, y=24..39)
    # Carve segmental arch opening: x=21..42, top arch curving y=26..28
    def arch_top_y(x: int) -> int:
        dx = abs(x - 31.5)
        if dx <= 4.5:
            return 26
        if dx <= 7.5:
            return 27
        if dx <= 9.5:
            return 28
        return 29

    # Radial brick arch voussoirs (2px tall wedge ring above arch_top_y)
    for x in range(20, 44):
        ay = arch_top_y(x)
        is_joint = (x % 3 == 0)
        cv.px(x, ay - 2, "stone" if is_joint else "brick", 3 if is_joint else (5 if x < 34 else 4))
        cv.px(x, ay - 1, "brick", 2 if is_joint else 5)
        # Warm orange firelight bounce along underside of brick arch!
        if 22 <= x <= 41:
            cv.px(x, ay - 1, "orange" if not is_joint else "brick", 3 if not is_joint else 3)

    # Deep recessed firebox interior (x=21..42, y=arch_top_y..39)
    for x in range(21, 43):
        ay = arch_top_y(x)
        for y in range(ay, 40):
            if x in (21, 22):
                # Left inner jamb (in deep shadow, faint soot brick)
                cv.px(x, y, "brick" if y % 3 != 0 else "ink", 0 if x == 21 else 1)
            elif x in (41, 42):
                # Right 3/4 inner brick jamb catching warm orange firelight!
                if y % 4 == 0:
                    cv.px(x, y, "brick", 2)
                else:
                    cv.px(x, y, "orange" if x == 41 and y > 30 else "brick", 3 if x == 41 else 2)
            elif y >= 38:
                # Firebox ash bed
                cv.px(x, y, "soil", 2 if (x + y) % 2 == 0 else 1)
            else:
                # Sooty rear brick firebox wall with warm ember glow near center
                dist_fire = abs(x - 31.5) + max(0, 33 - y) * 1.1
                if dist_fire < 7.5:
                    cv.px(x, y, "brick", 2 if y % 3 != 0 else 1)
                elif dist_fire < 10.5:
                    cv.px(x, y, "brick" if y % 3 != 0 else "ink", 1)
                else:
                    cv.px(x, y, "ink", 0 if (x + y) % 4 != 0 else 1)

    # Crossed Split Oak Logs & Glowing Ember Bed (x=24..39, y=35..39)
    # Bed of hot red/orange coals at y=38..39
    for x in range(25, 39):
        cv.px(x, 38, "red" if x % 2 == 0 else "orange", 4)
        cv.px(x, 39, "red", 2 if x % 3 == 0 else 3)
    # Charred split logs angled across andirons (y=35..37)
    for x in range(24, 40):
        cv.px(x, 36, "darkwood", 2 if x % 3 != 0 else 3)
        cv.px(x, 37, "darkwood", 1)
        if x in (24, 25):
            # Cut log end on left
            cv.px(x, 36, "cedar", 4)
        elif x in (38, 39):
            cv.px(x, 36, "cedar", 3)
        elif x in (28, 30, 32, 34, 35):
            # Glowing ember cracks across burning bark
            cv.px(x, 36, "orange", 4)
            cv.px(x, 37, "red", 4)

    # Roaring Multi-Layered Flames (x=25..38, y=27..36)
    flame_pixels = [
        # Outer crimson & deep amber licks
        (26, 35, "red", 3), (25, 34, "red", 3), (26, 33, "red", 4), (27, 31, "red", 3),
        (37, 35, "red", 3), (38, 34, "red", 3), (37, 33, "red", 4), (36, 31, "red", 3),
        (29, 29, "red", 4), (31, 28, "orange", 3), (34, 29, "red", 4),
        # Mid tangerine & bright orange tongues
        (27, 35, "orange", 4), (27, 34, "orange", 4), (27, 33, "orange", 5), (28, 32, "orange", 4),
        (28, 30, "orange", 4), (30, 30, "orange", 5), (31, 29, "orange", 5),
        (32, 29, "orange", 4), (33, 30, "orange", 5), (35, 31, "orange", 4),
        (36, 33, "orange", 4), (36, 34, "orange", 5), (36, 35, "orange", 4),
        (28, 35, "orange", 5), (35, 35, "orange", 5),
        # Golden-yellow inner flame tongues
        (28, 34, "yellow", 4), (29, 33, "yellow", 5), (29, 32, "yellow", 4),
        (30, 31, "yellow", 5), (31, 30, "yellow", 5), (32, 31, "yellow", 4),
        (33, 32, "yellow", 5), (34, 33, "yellow", 4), (35, 34, "yellow", 4),
        (29, 35, "yellow", 5), (34, 35, "yellow", 5),
        (29, 34, "yellow", 5), (34, 34, "yellow", 5),
        (30, 32, "yellow", 5), (31, 31, "yellow", 5), (32, 32, "yellow", 5), (33, 33, "yellow", 5),
        # White-hot luminous core right above split logs
        (30, 35, "cream", 6), (31, 35, "white", 6), (32, 35, "white", 6), (33, 35, "cream", 6),
        (30, 34, "yellow", 5), (31, 34, "cream", 6), (32, 34, "cream", 6), (33, 34, "yellow", 5),
        (30, 33, "yellow", 5), (31, 33, "cream", 6), (32, 33, "yellow", 5),
        # Rising glowing sparks
        (27, 29, "orange", 4), (32, 27, "yellow", 5), (35, 28, "orange", 5),
    ]
    for fx, fy, fr, fi in flame_pixels:
        cv.px(fx, fy, fr, fi)

    # Pair of Wrought-Iron Andirons with Brass Finials (left x=23..25, right x=38..40, y=32..40)
    for ax in (24, 39):
        # Brass ball finial catching warm firelight
        cv.px(ax, 32, "yellow", 5)
        cv.px(ax + 1, 32, "orange", 4)
        # Iron upright shaft
        for y in range(33, 39):
            cv.px(ax, y, "steel", 3 if y < 36 else 2)
            cv.px(ax + 1, y, "kuro", 1)
        # Straddled front iron feet stepping onto stone hearth
        cv.px(ax - 1, 39, "steel", 2)
        cv.px(ax + 1, 39, "kuro", 1)
        cv.px(ax - 1, 40, "kuro", 1)
        cv.px(ax + 1, 40, "kuro", 0)

    # 7) Raised Chiseled Flagstone Hearth Slab (x=8..55, y=40..44) with Warm Firelight Spill!
    # 3/4 Top plane of flagstone hearth (y=40..41, x=9..54)
    cv.px(8, 40, "stone", 1)
    cv.px(8, 41, "stone", 1)
    cv.px(55, 40, "stone", 0)
    cv.px(55, 41, "stone", 0)
    for x in range(9, 55):
        joint = x in (18, 27, 36, 45)
        dist = abs(x - 31.5)
        if joint:
            cv.px(x, 40, "stone", 3)
            cv.px(x, 41, "stone", 3)
        elif dist < 6.0:
            # Golden-amber firelight reflection right in front of firebox!
            cv.px(x, 40, "yellow", 5)
            cv.px(x, 41, "cream", 5)
        elif dist < 10.5:
            cv.px(x, 40, "cream", 5)
            cv.px(x, 41, "stone", 6)
        else:
            cv.px(x, 40, "stone", 6 if x < 30 else 5)
            cv.px(x, 41, "stone", 5 if x < 35 else 4)

    # Chiseled front vertical face of stone hearth slab (y=42..44, x=8..55)
    for x in range(8, 56):
        if x in (8, 55):
            cv.px(x, 42, "stone", 1)
            cv.px(x, 43, "stone", 0)
            cv.px(x, 44, "stone", 0)
            continue
        joint = x in (18, 27, 36, 45)
        if joint:
            cv.px(x, 42, "stone", 2)
            cv.px(x, 43, "stone", 1)
        else:
            warm_lip = abs(x - 31.5) < 8.5
            cv.px(x, 42, "cream" if warm_lip else "stone", 4 if warm_lip else 5)
            cv.px(x, 43, "stone", 3 if x < 36 else 2)
        cv.px(x, 44, "stone", 0)

    # 8) Left Fireside Wrought-Iron Log Cradle with Stacked Split Firewood (x=2..9, y=32..44)
    # Iron cradle frame
    cv.vline(2, 33, 43, "kuro", 1)
    cv.vline(9, 34, 43, "kuro", 1)
    cv.hline(2, 9, 43, "kuro", 1)
    cv.px(2, 32, "steel", 4)
    cv.px(9, 33, "steel", 3)
    # 5 stacked split logs showing pale end-grain rings (3x3 rounds) + bark depth!
    log_ends = [(3, 40), (6, 40), (4, 37), (7, 37), (5, 34)]
    for lx, ly in log_ends:
        cv.rect(lx, ly, lx + 2, ly + 2, "wood", 2)
        cv.px(lx, ly, "cedar", 6)
        cv.px(lx + 1, ly, "cream", 5)
        cv.px(lx, ly + 1, "cream", 5)
        cv.px(lx + 1, ly + 1, "cedar", 4)

    # 9) Right Fireside Wrought-Iron & Brass Tool Stand (x=56..61, y=27..44)
    # Top crossbar & brass stand finial
    cv.px(58, 27, "yellow", 5)
    cv.px(59, 27, "yellow", 3)
    cv.hline(56, 61, 28, "steel", 3)
    cv.px(56, 28, "steel", 5)
    # Center post + hanging poker (x=56), brass-handled brush (x=58..59), shovel (x=61)
    cv.vline(58, 29, 43, "kuro", 2)
    cv.vline(59, 29, 43, "kuro", 1)
    # Poker on left hook (x=56, y=29..41)
    cv.px(56, 29, "yellow", 4)
    cv.vline(56, 30, 41, "steel", 3)
    cv.px(57, 40, "steel", 2)
    # Shovel & hearth broom on right hook (x=60..61, y=29..42)
    cv.px(61, 29, "yellow", 4)
    cv.vline(61, 30, 39, "steel", 2)
    cv.rect(60, 40, 61, 42, "steel", 3)
    cv.px(60, 40, "steel", 5)
    # Heavy cast-iron base plate (x=56..61, y=43..44)
    cv.hline(56, 61, 43, "steel", 3)
    cv.hline(56, 61, 44, "kuro", 0)

    return cv


# =============================================================================
# 3. fm-in-seed-apron-cupboard.png (3x3 = 48x48px)
#    Distressed sage-green & pine Welsh dresser cupboard (midori/cedar), upper
#    hutch shelves displaying colorful seed packets, watering can & terracotta
#    pots, lower drawers & hung gardening apron.
# =============================================================================


def _draw_seed_packet(
    cv: PixelCanvas,
    x0: int,
    y0: int,
    header_ramp: str,
    header_idx: int,
    motif: str,
) -> None:
    """5x7px crisp illustrated country seed packet (zero flat identical dashes!)."""
    # Packet occupies x0..x0+4, y0..y0+6 (bottom tucked behind keeper rail at y0+6)
    # Soft cream paper card with 1px shadow on right
    for y in range(y0, y0 + 7):
        for x in range(x0, x0 + 5):
            if x == x0 + 4:
                cv.px(x, y, "cream", 3)
            else:
                cv.px(x, y, "cream", 6 if (x < x0 + 3 and y < y0 + 5) else 5)
    # Colored top banner of seed packet (y0..y0+1)
    cv.hline(x0, x0 + 3, y0, header_ramp, min(5, header_idx + 1))
    cv.px(x0 + 4, y0, header_ramp, max(1, header_idx - 1))
    cv.hline(x0, x0 + 3, y0 + 1, header_ramp, header_idx)

    # Distinct recognizable botanical pixel icon on y0+2 .. y0+5 (x0+1..x0+3)
    if motif == "tomato":
        cv.px(x0 + 2, y0 + 2, "foliage", 4)
        cv.hline(x0 + 1, x0 + 3, y0 + 3, "red", 4)
        cv.px(x0 + 1, y0 + 3, "red", 5)
        cv.hline(x0 + 1, x0 + 3, y0 + 4, "red", 3)
    elif motif == "sunflower":
        cv.px(x0 + 2, y0 + 2, "yellow", 5)
        cv.px(x0 + 1, y0 + 3, "yellow", 5)
        cv.px(x0 + 2, y0 + 3, "wood", 2)
        cv.px(x0 + 3, y0 + 3, "yellow", 4)
        cv.px(x0 + 2, y0 + 4, "yellow", 4)
        cv.px(x0 + 2, y0 + 5, "foliage", 4)
    elif motif == "cornflower":
        cv.px(x0 + 1, y0 + 2, "blue", 5)
        cv.px(x0 + 3, y0 + 2, "blue", 4)
        cv.hline(x0 + 1, x0 + 3, y0 + 3, "blue", 4)
        cv.px(x0 + 2, y0 + 4, "foliage", 4)
        cv.px(x0 + 2, y0 + 5, "foliage", 3)
    elif motif == "carrot":
        cv.px(x0 + 1, y0 + 2, "foliage", 5)
        cv.px(x0 + 3, y0 + 2, "foliage", 4)
        cv.hline(x0 + 1, x0 + 3, y0 + 3, "orange", 5)
        cv.px(x0 + 2, y0 + 4, "orange", 4)
        cv.px(x0 + 2, y0 + 5, "orange", 3)
    else:  # lavender / sweet-pea
        cv.px(x0 + 2, y0 + 2, "pink", 4)
        cv.px(x0 + 1, y0 + 3, "pink", 5)
        cv.px(x0 + 2, y0 + 3, "pink", 3)
        cv.px(x0 + 3, y0 + 3, "pink", 4)
        cv.px(x0 + 2, y0 + 4, "foliage", 4)


def build_seed_apron_cupboard(ramps: dict[str, list[tuple[int, int, int, int]]]) -> PixelCanvas:
    cv = PixelCanvas(48, 48, ramps)

    # 1) Grounded 2-tone floor shadow (y=43..47, x=3..44)
    cv.soft_floor_shadow(
        x0=3,
        y0=43,
        x1=44,
        y1=47,
        contact_spans=[
            (4, 9, 45),    # left sage bracket foot
            (33, 39, 45),  # right sage bracket foot + side return
            (10, 32, 44),  # deep shadow under scalloped kickplate
            (6, 41, 46),   # ambient shadow band
        ],
    )

    # 2) Stepped-Back Upper Welsh Dresser Hutch (x=5..38, y=1..23)
    # 3/4 Honey-Pine Molded Cornice Crown (x=4..39, y=1..4)
    cv.hline(5, 38, 1, "wood", 1)
    for x in range(5, 39):
        cv.px(x, 2, "cedar", 6 if x < 28 else 5)
        cv.px(x, 3, "cedar", 5 if x < 24 else 4)
        cv.px(x, 4, "wood", 3 if x < 26 else 2)
    cv.px(4, 2, "wood", 1)
    cv.px(4, 3, "cedar", 2)
    cv.px(4, 4, "wood", 0)
    cv.px(39, 2, "wood", 0)
    cv.px(39, 3, "wood", 1)
    cv.px(39, 4, "wood", 0)

    # Scalloped Distressed Sage-Green Frieze Valence (y=5..6, x=5..38)
    for x in range(5, 39):
        if x in (5, 38):
            cv.px(x, 5, "midori", 0)
            cv.px(x, 6, "midori", 0)
        else:
            worn = x in (11, 29)
            cv.px(x, 5, "cedar" if worn else "midori", 4 if worn else (5 if x < 25 else 4))
            if (x - 6) % 6 in (2, 3) and 8 <= x <= 34:
                # Scalloped cutout revealing warm pine beadboard shadow
                cv.px(x, 6, "wood", 1)
            else:
                cv.px(x, 6, "midori", 3 if x < 25 else 2)

    # Recessed Warm Honey-Pine Beadboard Hutch Back (x=7..35, y=7..23)
    for y in range(7, 24):
        for x in range(7, 36):
            if (x - 7) % 4 == 0:
                # Beadboard vertical tongue-and-groove line
                cv.px(x, y, "wood", 2 if y > 8 else 1)
            else:
                sh = (y in (7, 15))  # cast shadow under crown & mid shelf
                if sh:
                    cv.px(x, y, "wood", 1 if x % 4 == 1 else 2)
                else:
                    cv.px(x, y, "cedar", 3 if (x < 24 and y not in (13, 23)) else 2)

    # Distressed Sage-Green Hutch Side Stiles + 3/4 Right Side Return (x=5..6 left, x=36..38 right, y=6..23)
    for y in range(6, 24):
        # Left stile (sunlit outer edge + distressed pine fleck)
        cv.px(5, y, "midori", 1)
        cv.px(6, y, "cedar" if y in (10, 19) else "midori", 4 if y in (10, 19) else (6 if y < 15 else 5))
        # Right stile + 2px 3/4 side panel return (midori[1..2])
        cv.px(36, y, "cedar" if y == 12 else "midori", 3 if y == 12 else 4)
        cv.px(37, y, "midori", 2)
        cv.px(38, y, "midori", 0)

    # Middle Honey-Pine Hutch Shelf (x=6..36, y=14..15)
    cv.hline(7, 35, 14, "cedar", 6)
    for x in range(7, 36):
        cv.px(x, 15, "cedar", 4 if x < 25 else 3)

    # --- Hutch Shelf 1 Props (y=6..13): Galvanized/Sage Watering Can & Nested Terracotta Pots ---
    # 1) Vintage Galvanized Steel & Brass-Rose Watering Can (x=8..20, y=6..13)
    # Diagonal spout + brass sprinkler rose on left (x=8..11, y=7..11)
    cv.px(8, 7, "yellow", 5)
    cv.px(9, 7, "yellow", 4)
    cv.px(8, 8, "yellow", 4)
    cv.px(9, 8, "orange", 4)
    cv.px(10, 9, "steel", 5)
    cv.px(10, 10, "steel", 3)
    cv.px(11, 10, "steel", 5)
    cv.px(11, 11, "steel", 3)
    cv.px(12, 11, "steel", 4)
    # Cylindrical galvanized can body (x=12..17, y=8..13)
    cv.hline(12, 17, 8, "steel", 6)
    cv.px(12, 8, "steel", 3)
    cv.px(17, 8, "steel", 2)
    for y in range(9, 14):
        cv.px(12, y, "steel", 3)
        cv.px(13, y, "coolwhite", 5)  # crisp vertical metallic highlight!
        cv.px(14, y, "steel", 5)
        cv.px(15, y, "steel", 4)
        cv.px(16, y, "steel", 3)
        cv.px(17, y, "steel", 1)
    # Brass badge / band across watering can belly
    cv.hline(13, 16, 11, "yellow", 4)
    cv.px(13, 11, "yellow", 5)
    # Arched top & rear carrying loop handle (x=14..19, y=6..12)
    cv.hline(14, 17, 6, "steel", 5)
    cv.px(13, 7, "steel", 4)
    cv.px(18, 7, "steel", 4)
    cv.px(19, 8, "steel", 4)
    cv.vline(19, 9, 11, "steel", 3)
    cv.px(18, 12, "steel", 2)

    # 2) Stacked & Sprouting Terracotta Clay Pots + Glass Tonic Bottle (x=22..34, y=6..13)
    #Pot 1 (x=22..26, y=9..13) with fresh green basil seedlings (y=6..8)
    cv.px(23, 6, "foliage", 6)
    cv.px(25, 6, "foliage", 5)
    cv.px(22, 7, "foliage", 5)
    cv.px(24, 7, "foliage", 6)
    cv.px(26, 7, "foliage", 4)
    cv.hline(23, 25, 8, "foliage", 3)
    cv.hline(22, 26, 9, "aka", 6)  # terracotta rim
    for y in range(10, 14):
        cv.px(22, y, "brick", 2)
        cv.px(23, y, "aka", 5)
        cv.px(24, y, "brick", 5)
        cv.px(25, y, "brick", 3)
        cv.px(26, y, "brick", 1)

    # Pot 2: Nested stack of 2 terracotta pots (x=28..32, y=8..13)
    cv.hline(28, 32, 8, "aka", 6)
    cv.hline(28, 32, 9, "brick", 3)
    cv.hline(28, 32, 10, "aka", 6)  # second stacked rim!
    for y in range(11, 14):
        cv.px(28, y, "brick", 2)
        cv.px(29, y, "aka", 5)
        cv.px(30, y, "brick", 4)
        cv.px(31, y, "brick", 3)
        cv.px(32, y, "brick", 1)

    # Tiny Teal Glass Plant-Tonic Vial on far right of top shelf (x=33..35, y=9..13)
    cv.px(34, 9, "cedar", 5)  # cork stopper
    cv.px(34, 10, "glass", 6)
    for y in range(11, 14):
        cv.px(33, y, "teal", 4)
        cv.px(34, y, "teal", 5 if y == 11 else 3)
        cv.px(35, y, "teal", 1)

    # --- Hutch Shelf 2 Props (y=16..23): 5 Colorful Botanical Seed Packets + Keeper Rail ---
    packets = [
        (7, 16, "red", 4, "tomato"),
        (13, 16, "yellow", 4, "sunflower"),
        (19, 16, "blue", 4, "cornflower"),
        (25, 16, "orange", 4, "carrot"),
        (31, 16, "pink", 4, "lavender"),
    ]
    for px0, py0, hr, hi, motif in packets:
        _draw_seed_packet(cv, px0, py0, hr, hi, motif)

    # Wooden keeper gallery bar across lower hutch shelf (y=22..23, x=7..35)
    cv.hline(7, 35, 22, "cedar", 5)
    cv.hline(7, 35, 23, "wood", 3)

    # 3) Projecting Honey-Pine Countertop Waist (x=3..40, y=24..28) — 3/4 Step-Forward!
    cv.px(3, 24, "wood", 1)
    cv.px(40, 24, "wood", 0)
    cv.plank_fill_h(4, 24, 39, 26, "cedar", base_idx=5, hi_idx=6, lo_idx=4, seed=21)
    cv.vline(3, 25, 27, "wood", 1)
    cv.vline(40, 25, 27, "wood", 0)
    # 3/4 Right-side counter lip return
    cv.vline(39, 25, 27, "wood", 2)
    # Bullnose front edge of pine counter (y=27) + cast shadow onto lower cupboard (y=28)
    for x in range(4, 39):
        cv.px(x, 27, "cedar", 4 if x < 26 else 3)
        cv.px(x, 28, "midori", 1)

    # Small garden twine ball & red-handled snippers resting on left pine counter (x=6..14, y=23..25)
    # Twine ball (x=6..8, y=23..25)
    cv.rect(6, 23, 8, 25, "straw", 4)
    cv.px(6, 23, "straw", 5)
    cv.px(7, 23, "straw", 5)
    cv.px(8, 25, "straw", 2)
    # Pruning shears lying flat in 3/4 (x=10..15, y=24..25)
    cv.hline(10, 12, 24, "red", 4)
    cv.hline(10, 12, 25, "red", 3)
    cv.hline(13, 15, 24, "steel", 6)
    cv.px(14, 25, "steel", 3)

    # 4) Lower Distressed Sage-Green Cupboard & Apothecary Drawers (x=4..38, y=29..45)
    # Fill sage-green carcass + 3/4 right side return (x=37..38)
    for y in range(29, 44):
        for x in range(4, 39):
            if x == 4:
                cv.px(x, y, "midori", 1)
            elif x == 5:
                # Sunlit left frame stile with subtle distressed pine patina spot
                cv.px(x, y, "cedar" if y in (32, 41) else "midori", 4 if y in (32, 41) else 5)
            elif x == 37:
                cv.px(x, y, "midori", 2)
            elif x == 38:
                cv.px(x, y, "midori", 0)
            else:
                cv.px(x, y, "midori", 4 if x < 24 else 3)

    # Two Upper Seed/Tool Drawers (x=7..19 & x=21..34, y=29..33)
    for dx0, dx1 in ((7, 19), (21, 34)):
        cv.hline(dx0, dx1, 29, "midori", 6)
        cv.plank_fill_h(dx0, 30, dx1, 32, "midori", base_idx=4, hi_idx=5, lo_idx=3, seed=dx0)
        cv.hline(dx0, dx1, 33, "midori", 1)
        cv.vline(dx0, 29, 32, "midori", 5)
        cv.vline(dx1, 30, 33, "midori", 1)
        # Distressed pine wear on drawer corner
        cv.px(dx0 + 1, 30, "cedar", 4)
        # Cream brass-framed label card + brass cup pull in center
        mid = (dx0 + dx1) // 2
        cv.hline(mid - 1, mid + 1, 30, "cream", 6)
        cv.hline(mid - 1, mid + 1, 31, "yellow", 4)
        cv.px(mid, 31, "yellow", 5)
        cv.px(mid, 32, "midori", 2)

    # Horizontal rail between drawers and doors (y=34)
    cv.hline(6, 36, 34, "midori", 5)

    # Two Lower Beadboard Cupboard Doors (x=7..19 & x=21..34, y=35..42)
    for dx0, dx1, knob_x in ((7, 19, 18), (21, 34, 22)):
        # Outer door frame
        cv.hline(dx0, dx1, 35, "midori", 5)
        cv.hline(dx0, dx1, 42, "midori", 1)
        cv.vline(dx0, 35, 41, "midori", 5)
        cv.vline(dx1, 36, 42, "midori", 1)
        # Recessed vertical grooved sage panel (dx0+2 .. dx1-2, y=37..40)
        cv.hline(dx0 + 1, dx1 - 1, 36, "midori", 2)
        cv.vline(dx0 + 1, 36, 41, "midori", 2)
        for y in range(37, 41):
            for x in range(dx0 + 2, dx1 - 1):
                groove = (x - dx0) % 3 == 0
                cv.px(x, y, "midori", 2 if groove else (4 if x < 24 else 3))
        cv.hline(dx0 + 1, dx1 - 1, 41, "midori", 5)
        # Turned honey-pine door knob + cast dot shadow
        cv.px(knob_x, 38, "cedar", 6)
        cv.px(knob_x, 39, "wood", 2)

    # Base Molding & Sturdy Country Bracket Feet (y=43..45, x=4..38)
    cv.hline(5, 37, 43, "midori", 5)
    cv.px(4, 43, "midori", 1)
    cv.px(38, 43, "midori", 0)
    # Left foot (x=4..9) & right foot (x=33..38), scalloped center opening (x=10..32)
    for fx0, fx1 in ((4, 9), (33, 38)):
        cv.rect(fx0, 44, fx1, 45, "midori", 3)
        cv.vline(fx0, 44, 45, "midori", 1)
        cv.vline(fx1, 44, 45, "midori", 0)
        cv.hline(fx0 + 1, fx1 - 1, 45, "midori", 1)
    cv.px(10, 44, "midori", 2)
    cv.px(32, 44, "midori", 2)

    # 5) Hung Oatmeal-Linen & Sage Gardening Apron on Right Side Peg (x=35..45, y=17..41)
    # Cast shadow of hung apron along right side of dresser (x=35..36, y=22..40)
    for y in range(22, 41):
        if y not in (24, 25):
            cv.px(35, y, "midori", 1)

    # Wooden peg mounted into right hutch side stile (x=39..40, y=17..18)
    cv.px(39, 17, "cedar", 6)
    cv.px(40, 17, "cedar", 4)
    cv.px(39, 18, "wood", 2)

    # Crimson-red woven neck loop hanging from peg (x=37..42, y=18..22)
    cv.px(38, 18, "red", 4)
    cv.px(41, 18, "red", 3)
    cv.px(37, 19, "red", 4)
    cv.px(42, 19, "red", 3)
    cv.px(37, 20, "red", 5)
    cv.px(42, 20, "red", 3)
    cv.px(37, 21, "red", 4)
    cv.px(42, 21, "red", 2)

    # Oatmeal-linen apron bib (x=37..43, y=22..27)
    for y in range(22, 28):
        for x in range(37, 44):
            if x == 37:
                cv.px(x, y, "cream", 2)
            elif x == 43:
                cv.px(x, y, "cream", 1)
            elif y == 22:
                cv.px(x, y, "cream", 6)
            else:
                stripe = (x == 40)
                cv.px(x, y, "midori" if stripe else "cream", 4 if stripe else (5 if x < 41 else 4))

    # Tied waist sash & trailing bow ribbon (x=36..44, y=28..29)
    cv.hline(36, 44, 28, "red", 4)
    cv.px(36, 28, "red", 2)
    cv.px(44, 28, "red", 2)
    cv.px(44, 29, "red", 3)
    cv.px(45, 30, "red", 2)

    # Flared pleated apron skirt (x=36..45, y=29..40) with sage patch pocket & hand trowel!
    for y in range(29, 41):
        left_x = 36 if y < 33 else 35
        right_x = 44 if y < 34 else 45
        for x in range(left_x, right_x + 1):
            if x == left_x:
                cv.px(x, y, "cream", 1)
            elif x == right_x:
                cv.px(x, y, "cream", 0)
            elif y == 40:
                # Soft wavy bottom hem
                cv.px(x, y, "cream", 1 if (x % 2 == 0) else 3)
            else:
                # Soft vertical cloth folds
                pleat = x in (38, 42)
                if pleat:
                    cv.px(x, y, "cream", 3)
                elif x in (37, 40, 41):
                    cv.px(x, y, "cream", 5 if y < 36 else 4)
                else:
                    cv.px(x, y, "cream", 4 if y < 36 else 3)

    # Sage-green canvas patch pocket on apron skirt (x=38..43, y=32..37) + wooden-handled trowel!
    cv.rect(38, 32, 43, 37, "midori", 3)
    cv.hline(38, 43, 32, "midori", 5)
    cv.vline(38, 32, 36, "midori", 4)
    cv.vline(43, 33, 37, "midori", 1)
    cv.hline(38, 43, 37, "midori", 1)
    # Hand trowel handle + steel blade neck & seed label peeking from pocket (y=29..32)
    cv.px(41, 29, "cedar", 6)
    cv.px(41, 30, "cedar", 5)
    cv.px(41, 31, "steel", 5)
    cv.px(39, 31, "yellow", 5)  # yellow plant marker tag in pocket!

    return cv


# =============================================================================
# 4. fm-in-farm-ledger-desk.png (3x2 = 48x32px)
#    3/4 roll-top/slanted country oak desk (floorwood/wood) with pigeonholes,
#    open farm shipping ledger (cream), brass oil lamp (yellow/orange), inkwell
#    & wooden chair.
#    Twin-anchor craftsmanship matched directly to mc-c-campus-carrel.png!
# =============================================================================


def build_farm_ledger_desk(ramps: dict[str, list[tuple[int, int, int, int]]]) -> PixelCanvas:
    cv = PixelCanvas(48, 32, ramps)

    # 1) Grounded 2-tone floor shadow (y=28..31, x=3..45)
    cv.soft_floor_shadow(
        x0=3,
        y0=28,
        x1=45,
        y1=31,
        contact_spans=[
            (4, 8, 29),    # left turned oak desk leg
            (11, 24, 30),  # tucked wooden chair legs
            (9, 28, 28),   # deep kneehole shadow recess
            (29, 43, 29),  # right oak drawer pedestal base
        ],
    )

    # 2) Upper Roll-Top Gallery Cap & Pigeonhole Hutch (x=4..43, y=1..11)
    # 3/4 Top Oak Gallery Shelf (x=5..42, y=1..3)
    cv.hline(5, 42, 1, "wood", 1)
    for x in range(5, 43):
        cv.px(x, 2, "cedar", 6 if x < 31 else 5)
        cv.px(x, 3, "floorwood", 5 if x < 28 else 4)
    cv.px(4, 2, "wood", 1)
    cv.px(4, 3, "wood", 2)
    cv.px(43, 2, "wood", 0)
    cv.px(43, 3, "wood", 1)

    # Partially Rolled-Up Tambour Slats Lip (x=6..41, y=4..5)
    for x in range(6, 42):
        cv.px(x, 4, "floorwood", 4 if x % 2 == 0 else 5)
        cv.px(x, 5, "wood", 2 if x % 3 != 0 else 1)
    # Two tiny brass tambour finger pulls on the roll-top lip
    cv.px(13, 5, "yellow", 5)
    cv.px(27, 5, "yellow", 4)

    # Recessed Pigeonhole Cubbies & Warm Lamp Alcove Back (x=6..41, y=6..11)
    cv.rect(6, 6, 41, 11, "darkwood", 1)
    cv.hline(6, 41, 6, "darkwood", 0)  # deep top shadow inside cubbies
    cv.hline(6, 41, 11, "wood", 3)     # cubby floor shelf
    # Warm amber oil-lamp glow on the right oak alcove wall (x=36..41, y=6..10)
    for y in range(6, 11):
        for x in range(36, 42):
            cv.px(x, y, "wood", 3 if (37 <= x <= 40 and 7 <= y <= 10) else 2)
    # Vertical oak cubby dividers at x=11, 17, 23, 29, 35
    for dx in (11, 17, 23, 29, 35):
        cv.vline(dx, 6, 10, "floorwood", 4)
        cv.px(dx, 6, "wood", 2)

    # Cubby 1 (x=6..10, y=7..10): Cream farm invoices tied with red string
    cv.rect(7, 8, 10, 10, "cream", 5)
    cv.hline(7, 9, 8, "cream", 6)
    cv.px(8, 9, "red", 4)
    cv.px(9, 9, "red", 3)

    # Cubby 2 (x=12..16, y=7..10): Green crop-record book + rolled parchment map
    cv.vline(12, 7, 10, "midori", 4)
    cv.vline(13, 7, 10, "midori", 3)
    cv.px(12, 8, "yellow", 4)
    cv.rect(14, 8, 16, 10, "cream", 5)
    cv.px(15, 8, "cream", 6)
    cv.px(15, 9, "straw", 3)

    # Cubby 3 (x=18..22, y=7..10): Stacked blue & white shipping bills
    cv.hline(18, 22, 8, "blue", 4)
    cv.hline(18, 22, 9, "white", 6)
    cv.hline(18, 22, 10, "cream", 4)

    # Cubby 4 (x=24..28, y=7..10): Red Farmer's Almanac spine + manila seed orders
    cv.vline(24, 7, 10, "red", 4)
    cv.vline(25, 7, 10, "red", 3)
    cv.px(24, 8, "yellow", 5)
    cv.rect(26, 8, 28, 10, "straw", 5)
    cv.hline(26, 28, 10, "straw", 3)

    # Cubby 5 (x=30..34, y=7..10): Wax-sealed letters standing upright
    cv.rect(30, 8, 33, 10, "cream", 6)
    cv.vline(33, 8, 10, "cream", 4)
    cv.px(31, 9, "red", 4)

    # 3) Slanted / Projecting Country Oak Writing Surface (x=3..44, y=12..20)
    # Fill warm sunlit country oak desk surface (x=5..42, y=12..18)
    for y in range(12, 19):
        for x in range(5, 43):
            # Subtle warm lamp glow around right side (x=33..41, y=14..18)
            dist_lamp = abs(x - 38.0) + abs(y - 15.0) * 1.3
            if dist_lamp < 4.8:
                cv.px(x, y, "cedar", 6)
            elif dist_lamp < 7.2:
                cv.px(x, y, "floorwood", 5)
            else:
                grain = ((x * 11 + y * 19) % 13 == 0)
                base = 5 if (y <= 14 and x < 30) else 4
                cv.px(x, y, "floorwood", base - (1 if grain else 0))

    # Sculpted S-Scroll Country Oak Side Cheeks stepping forward (left x=3..5, right x=42..44, y=3..19)
    for y in range(3, 20):
        step_out = y >= 10
        lx = 3 if step_out else 4
        rx = 44 if step_out else 43
        # Left cheek (sunlit 3/4 top bevel!)
        cv.px(lx, y, "wood", 1)
        cv.px(lx + 1, y, "cedar", 6 if y in (3, 10, 11) else 5)
        if step_out:
            cv.px(5, y, "floorwood", 3)
        # Right cheek + shaded outer contour
        if step_out:
            cv.px(42, y, "cedar", 5 if y in (10, 11) else 4)
            cv.px(43, y, "wood", 3)
            cv.px(44, y, "wood", 0)
        else:
            cv.px(42, y, "floorwood", 4)
            cv.px(rx, y, "wood", 0)

    # Molded Front Bullnose Edge of Desk (y=19..20, x=3..44)
    cv.px(3, 19, "wood", 1)
    cv.px(44, 19, "wood", 0)
    for x in range(4, 44):
        cv.px(x, 19, "cedar" if x < 34 else "floorwood", 6 if x < 24 else 5)
        cv.px(x, 20, "wood", 2 if x < 30 else 1)
    cv.px(3, 20, "wood", 0)
    cv.px(44, 20, "wood", 0)

    # 4) Desktop Props: Open Farm Shipping Ledger, Inkwell + Feather Quill, Brass Oil Lamp!
    # --- Prop A (x=10..27, y=12..18): Open Double-Page Farm Shipping Ledger ---
    # Leather cover border & drop shadow on oak slope
    cv.hline(11, 27, 18, "wood", 2)
    cv.rect(10, 12, 27, 17, "navy", 2)
    cv.vline(10, 12, 17, "navy", 3)
    cv.vline(27, 12, 17, "navy", 1)
    # Left & right arched cream ledger pages (x=11..18 left, x=19..26 right, y=12..16)
    for y in range(12, 17):
        for x in range(11, 27):
            if x in (18, 19):
                # Center spine gutter valley
                cv.px(x, y, "cream", 3 if x == 18 else 4)
            elif y == 16:
                # Page bottom thickness edge
                cv.px(x, y, "cream", 4)
            else:
                cv.px(x, y, "white" if (x in (13, 14, 21, 22) and y <= 14) else "cream", 6)

    # Crisp ledger ruling, red tally margin, and shipping checkmarks!
    cv.vline(12, 13, 15, "red", 4)     # left red ledger column line
    cv.vline(25, 13, 15, "red", 4)     # right red total column
    cv.hline(13, 16, 13, "stone", 3)   # ruled writing row 1
    cv.hline(13, 17, 15, "stone", 3)   # ruled writing row 2
    cv.hline(20, 23, 13, "teal", 3)    # green/teal crop shipment entry
    cv.hline(20, 24, 15, "blue", 3)    # blue tally entry
    # Dangling crimson ribbon bookmark draping over desk front lip (x=20, y=16..20)
    cv.px(20, 16, "red", 4)
    cv.px(20, 17, "red", 5)
    cv.px(20, 18, "red", 4)
    cv.px(20, 19, "red", 3)

    # --- Prop B (x=29..34, y=9..17): Cobalt Glass Inkwell & White Goose-Quill Pen ---
    # Inkwell bottle at x=29..31, y=14..17
    cv.px(30, 14, "yellow", 4)  # brass collar
    cv.rect(29, 15, 31, 17, "navy", 2)
    cv.px(29, 15, "glass", 6)   # crisp glass specular glint
    cv.px(30, 15, "blue", 4)
    cv.px(31, 17, "navy", 0)
    # Angled white feather quill (nib in inkwell at 30,14 -> feather plume up-right to 34,9)
    cv.px(31, 13, "yellow", 5)
    cv.px(31, 12, "white", 5)
    cv.px(32, 12, "white", 6)
    cv.px(32, 11, "white", 6)
    cv.px(33, 11, "coolwhite", 4)
    cv.px(33, 10, "white", 6)
    cv.px(34, 10, "coolwhite", 5)
    cv.px(34, 9, "white", 6)

    # --- Prop C (x=35..42, y=2..17): Gleaming Brass & Amber Hurricane Oil Lamp (yellow/orange) ---
    # Sculpted brass fount & stepped foot on desk (x=36..41, y=13..17)
    cv.hline(36, 41, 17, "yellow", 3)
    cv.px(37, 17, "yellow", 5)
    cv.px(41, 17, "wood", 2)
    cv.hline(37, 40, 16, "yellow", 4)
    # Round brass oil reservoir (x=36..41, y=13..15) + dainty side finger loop at x=41
    cv.rect(36, 13, 41, 15, "yellow", 3)
    cv.px(36, 13, "yellow", 4)
    cv.px(37, 13, "yellow", 5)
    cv.px(37, 14, "white", 6)   # specular brass glint!
    cv.px(38, 14, "yellow", 5)
    cv.px(39, 14, "orange", 4)
    cv.px(40, 14, "orange", 3)
    cv.vline(41, 13, 15, "orange", 2)
    # Crimped brass burner gallery & thumbwheel (y=12, x=36..41)
    cv.hline(36, 41, 12, "orange", 4)
    cv.px(36, 12, "yellow", 4)
    cv.px(38, 12, "yellow", 5)

    # Warm Amber-Brass Flared Shade & Glowing Hurricane Glass Chimney (x=35..42, y=3..11)
    # Delicate fluted glass chimney top peeking above shade (x=38..39, y=3..4)
    cv.px(38, 3, "cream", 6)
    cv.px(39, 3, "yellow", 4)
    cv.px(38, 4, "yellow", 5)
    cv.px(39, 4, "orange", 4)
    cv.hline(37, 40, 5, "orange", 3)  # brass top shade crown ring
    cv.px(38, 5, "yellow", 5)

    # Flared warm golden-amber & orange lamp shade (y=6..10) + luminous wick core (y=10..11)!
    cv.hline(36, 41, 6, "orange", 4)
    cv.px(37, 6, "yellow", 5)
    cv.px(41, 6, "orange", 2)
    for y in range(7, 10):
        x0_s = 36 if y == 7 else 35
        x1_s = 41 if y == 7 else 42
        for x in range(x0_s, x1_s + 1):
            if x == x0_s:
                cv.px(x, y, "orange", 3)
            elif x == x0_s + 1:
                cv.px(x, y, "yellow", 5)
            elif x == x1_s:
                cv.px(x, y, "orange", 1)
            elif x in (38, 39) and y >= 8:
                # Radiant white-gold wick flame glowing inside hurricane lamp!
                cv.px(x, y, "cream" if x == 38 else "yellow", 6 if x == 38 else 5)
            else:
                cv.px(x, y, "yellow" if x < 39 else "orange", 4)
    # Bright luminous brass-amber lower shade rim + glowing glass belly (y=10..11)
    cv.hline(35, 42, 10, "yellow", 5)
    cv.px(35, 10, "orange", 3)
    cv.px(42, 10, "orange", 2)
    cv.hline(37, 40, 11, "cream", 6)
    cv.px(37, 11, "yellow", 5)
    cv.px(40, 11, "orange", 4)

    # 5) Lower Desk Legs, Kneehole Recess & Right 2-Drawer Pedestal (y=21..29)
    # Deep kneehole shadow (x=8..28, y=21..28)
    cv.rect(8, 21, 28, 27, "pavement", 0)
    cv.hline(8, 28, 21, "darkwood", 0)

    # Left Turned Oak Desk Leg (x=4..7, y=21..29)
    for y in range(21, 30):
        ring = y in (23, 27)
        cv.px(4, y, "wood", 0)
        cv.px(5, y, "cedar", 3 if ring else 5)
        cv.px(6, y, "floorwood", 2 if ring else 4)
        cv.px(7, y, "wood", 0)

    # Right 2-Drawer Oak Pedestal (x=29..43, y=21..29)
    cv.rect(29, 21, 43, 29, "wood", 2)
    cv.vline(29, 21, 29, "wood", 1)
    cv.vline(43, 21, 29, "wood", 0)
    cv.hline(29, 43, 21, "darkwood", 1)
    cv.hline(29, 43, 29, "darkwood", 0)
    # Two oak drawers: top (y=22..24) & bottom (y=26..28), x=31..41
    for dy0, dy1 in ((22, 24), (26, 28)):
        cv.hline(31, 41, dy0, "cedar", 5)
        cv.plank_fill_h(31, dy0 + 1, 41, dy1, "floorwood", base_idx=4, hi_idx=5, lo_idx=3, seed=dy0)
        cv.vline(31, dy0, dy1, "cedar", 5)
        cv.vline(41, dy0 + 1, dy1, "wood", 1)
        # Gleaming brass bail pull in center (x=35..37)
        cv.px(35, dy0 + 1, "yellow", 4)
        cv.px(36, dy0 + 1, "yellow", 5)
        cv.px(37, dy0 + 1, "yellow", 3)
        cv.hline(35, 37, dy1, "wood", 2)
    cv.hline(30, 42, 25, "wood", 1)

    # 6) Tucked Country Oak Spindle-Back Chair (x=11..24, y=16..30) — 3/4 Rear-Top View!
    # Cast shadow of chair backrest onto desk front bullnose at y=19..20
    cv.px(10, 19, "wood", 2)
    cv.px(25, 19, "wood", 1)

    # Steam-bent curved oak crest rail (x=11..24, y=16..18)
    cv.hline(13, 22, 16, "wood", 1)
    cv.px(12, 17, "wood", 1)
    cv.px(23, 17, "wood", 0)
    for x in range(13, 23):
        cv.px(x, 17, "cedar", 6 if x < 20 else 5)  # sunlit 3/4 top of chair crest!
    cv.px(11, 18, "wood", 1)
    cv.px(24, 18, "wood", 0)
    for x in range(12, 24):
        cv.px(x, 18, "floorwood", 4 if x < 20 else 3)

    # Chair outer stiles / rear legs (left x=11..12, right x=23..24, y=19..30)
    for y in range(19, 31):
        cv.px(11, y, "wood", 0)
        cv.px(12, y, "cedar" if y < 25 else "floorwood", 5 if y < 25 else 4)
        cv.px(23, y, "floorwood", 3 if y < 25 else 2)
        cv.px(24, y, "wood", 0)

    # Woven Sage-Green Country Seat Cushion visible in 3/4 between spindles (x=13..22, y=22..24)
    for y in range(22, 25):
        for x in range(13, 23):
            hi = 5 if (y == 22 and x < 20) else (4 if y <= 23 else 3)
            cv.px(x, y, "midori", hi)

    # Four Turned Vertical Oak Spindles in Chair Backrest (x=14, 16, 19, 21, y=19..23)
    for sx in (14, 16, 19, 21):
        for y in range(19, 24):
            cv.px(sx, y, "cedar" if sx < 19 else "floorwood", 5 if y < 22 else 4)
            # Dark shadow gap right beside each spindle for crisp readability!
            if sx + 1 <= 22 and y <= 21:
                cv.px(sx + 1, y, "darkwood", 1)

    # Molded Oak Chair Seat Rear Apron (x=13..22, y=25..26) & Lower Spindle Stretcher (y=28)
    cv.hline(13, 22, 25, "floorwood", 4)
    cv.hline(13, 22, 26, "wood", 2)
    # Shadow under chair seat + turned horizontal stretcher at y=28
    cv.rect(13, 27, 22, 29, "pavement", 0)
    cv.hline(13, 22, 28, "floorwood", 3)
    cv.hline(13, 18, 28, "cedar", 4)

    return cv


# =============================================================================
# CLI Entrypoint
# =============================================================================


def generate_all(out_dir: Path, palette_path: Path) -> list[Path]:
    ramps = load_ramps(palette_path)
    builders = [
        ("fm-in-quilt-bed.png", build_quilt_bed),
        ("fm-in-brick-fireplace.png", build_brick_fireplace),
        ("fm-in-seed-apron-cupboard.png", build_seed_apron_cupboard),
        ("fm-in-farm-ledger-desk.png", build_farm_ledger_desk),
    ]
    written: list[Path] = []
    for filename, fn in builders:
        canvas = fn(ramps)
        p = canvas.save_1x(out_dir, filename)
        written.append(p)
        print(f"Generated {p} ({canvas.w}x{canvas.h})")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate G09 Farm-Valley Cozy Farmhouse Interiors B (4 sprites)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output directory for 1x PNGs")
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE, help="Locked palette JSON path")
    args = parser.parse_args()
    generate_all(args.out, args.palette)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
