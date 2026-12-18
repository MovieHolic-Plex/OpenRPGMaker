#!/usr/bin/env python3
"""Gold Standard object-gen-v2 generator G26: Occult-Zombie Haunted Ward & Metro Shelter Interiors B.

Produces 6 strict 3/4 top-down pixel-art sprites locked to palettes/occult-zombie.json:
  1. oz-in-broken-med-cabinet.png (3x3 = 48x48px)
  2. oz-in-gurney-iv-stand.png    (3x2 = 48x32px)
  3. oz-in-morgue-coolers.png     (4x3 = 64x48px)
  4. oz-in-shelter-pop-tent.png   (3x3 = 48x48px)
  5. oz-in-survivor-radio-map.png (4x2 = 64x32px)
  6. oz-in-supply-water-stack.png (3x2 = 48x32px)

Anchored to Fable Gold Standard references:
  - harness/object-gen-v2/references/mc-c-campus-aid-counter.png
  - harness/object-gen-v2/references/mc-c-campus-carrel.png
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-w12" / "_stage_g26"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Typed ramp accessor backed strictly by palettes/occult-zombie.json."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {
            name: [hex_to_rgba(c) for c in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb = {
            (c[0], c[1], c[2])
            for cols in self.ramps.values()
            for c in cols
        }

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class PixelCanvas:
    """Strict binary-alpha pixel canvas with Fable 3/4 shading & prop helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px = self.img.load()

    def set_px(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get_px(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        self.set_px(x, y, self.pal.c(ramp, idx))

    def p_if_empty(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y] == TRANSPARENT:
            self.px[x, y] = self.pal.c(ramp, idx)

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        col = self.pal.c(ramp, idx)
        for x in range(x0, x1 + 1):
            self.set_px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.pal.c(ramp, idx)
        for y in range(y0, y1 + 1):
            self.set_px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        """Bresenham integer pixel line with zero anti-aliasing."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, ramp, idx)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.pal.c(ramp, idx)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set_px(x, y, col)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        self.hline(x0, x1, y0, ramp, idx)
        self.hline(x0, x1, y1, ramp, idx)
        self.vline(x0, y0, y1, ramp, idx)
        self.vline(x1, y0, y1, ramp, idx)

    def soft_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        fill_idx: int,
        hi_idx: int,
        sh_idx: int,
        contour_idx: int,
        round_corners: bool = False,
    ) -> None:
        """Sculpted Fable panel with top-left highlight, bottom-right bevel, and soft material contour."""
        self.fill_rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, ramp, fill_idx)
        self.hline(x0 + 1, x1 - 1, y0, ramp, contour_idx)
        self.hline(x0 + 1, x1 - 1, y1, ramp, contour_idx)
        self.vline(x0, y0 + 1, y1 - 1, ramp, contour_idx)
        self.vline(x1, y0 + 1, y1 - 1, ramp, contour_idx)
        if not round_corners:
            self.p(x0, y0, ramp, contour_idx)
            self.p(x1, y0, ramp, contour_idx)
            self.p(x0, y1, ramp, contour_idx)
            self.p(x1, y1, ramp, contour_idx)
        if x1 - x0 >= 3 and y1 - y0 >= 3:
            self.hline(x0 + 1, x1 - 2, y0 + 1, ramp, hi_idx)
            self.vline(x0 + 1, y0 + 1, y1 - 2, ramp, hi_idx)
            self.hline(x0 + 2, x1 - 1, y1 - 1, ramp, sh_idx)
            self.vline(x1 - 1, y0 + 2, y1 - 1, ramp, sh_idx)

    def beveled_panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        fill_idx: int,
        hi_idx: int,
        sh_idx: int,
        corner_idx: int | None = None,
    ) -> None:
        self.fill_rect(x0, y0, x1, y1, ramp, fill_idx)
        self.hline(x0, x1 - 1, y0, ramp, hi_idx)
        self.vline(x0, y0, y1 - 1, ramp, hi_idx)
        self.hline(x0 + 1, x1, y1, ramp, sh_idx)
        self.vline(x1, y0 + 1, y1, ramp, sh_idx)
        if corner_idx is not None:
            self.p(x0, y0, ramp, corner_idx)
            self.p(x1, y0, ramp, corner_idx)
            self.p(x0, y1, ramp, corner_idx)
            self.p(x1, y1, ramp, corner_idx)

    def wood_plank_plane(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        base_idx: int,
        hi_idx: int,
        dark_idx: int,
        plank_h: int = 3,
        seed: int = 7,
    ) -> None:
        """Horizontal woodgrain plane with staggered board joints and warm top-left sheen."""
        for y in range(y0, y1 + 1):
            rel_y = y - y0
            is_seam = (rel_y > 0) and (rel_y % plank_h == 0)
            row_id = rel_y // plank_h
            span = max(5, (x1 - x0 - 6))
            joint_a = x0 + ((row_id * 13 + seed) % span) + 3
            joint_b = x0 + ((row_id * 23 + seed * 3) % span) + 3
            for x in range(x0, x1 + 1):
                if is_seam:
                    idx = dark_idx if ((x + row_id) % 6 != 0) else base_idx
                elif x in (joint_a, joint_b) and (x0 + 2 < x < x1 - 2):
                    idx = dark_idx
                else:
                    grain = (x * 3 + y * 7 + seed) % 11
                    if grain in (0, 1) and y <= (y0 + y1) // 2 + 1:
                        idx = hi_idx
                    elif grain == 6:
                        idx = dark_idx
                    else:
                        idx = base_idx
                self.p(x, y, ramp, idx)

    def brushed_metal_plane(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str = "steel",
        base_idx: int = 4,
        hi_idx: int = 5,
        spec_idx: int = 6,
        sh_idx: int = 3,
        diag_offset: int = 0,
    ) -> None:
        """Brushed stainless-steel plane with diagonal sheen bands and top-left bias."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                band = (x + y * 2 + diag_offset) % 13
                if band in (2, 3):
                    idx = spec_idx if (x - x0 + y - y0) < (x1 - x0 + y1 - y0) // 2 else hi_idx
                elif band in (1, 4):
                    idx = hi_idx
                elif band in (9, 10):
                    idx = sh_idx
                else:
                    idx = base_idx
                self.p(x, y, ramp, idx)

    def draw_contact_shadow(
        self,
        x0: int,
        x1: int,
        y_base: int,
        depth: int = 2,
        right_bias: int = 1,
    ) -> None:
        """Soft stepped bottom-right contact shadow using kuro[0] & asphalt[0..1]."""
        for dy in range(depth):
            y = y_base + dy
            ramp = "kuro" if dy == 0 else "asphalt"
            idx = 0 if dy == 0 else 1
            lx = x0 + dy
            rx = x1 + right_bias - dy
            for x in range(lx, rx + 1):
                self.p_if_empty(x, y, ramp, idx)

    def draw_med_bottle(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        body_ramp: str,
        cap_ramp: str = "coolwhite",
        cap_idx: int = 4,
        has_label: bool = True,
        dot_ramp: str | None = "red",
    ) -> None:
        """Sculpted cylindrical pharmacy bottle inspired by mc-c-campus-aid-counter.png."""
        # Cap at top
        if w >= 4:
            self.hline(x + 1, x + w - 2, y, cap_ramp, cap_idx)
            self.p(x + 1, y, "white", 6)
        else:
            self.hline(x, x + w - 1, y, cap_ramp, cap_idx)
            self.p(x, y, "white", 6)

        # Cylindrical body (y+1 .. y+h-1)
        for by in range(y + 1, y + h):
            is_bottom = by == y + h - 1
            for bx in range(x, x + w):
                rel_x = bx - x
                if is_bottom and w >= 4 and rel_x in (0, w - 1):
                    self.p(bx, by, body_ramp, 1)
                    continue
                if rel_x == 0:
                    tone = 3 if by < y + h - 1 else 2
                elif rel_x == 1:
                    tone = 5 if by == y + 2 else 4
                elif rel_x == w - 1:
                    tone = 1
                else:
                    tone = 3
                self.p(bx, by, body_ramp, tone)

        # Specular shoulder glint
        if h >= 4:
            self.p(x + (1 if w >= 4 else 0), y + 1, body_ramp, 5)

        # Crisp white pharmacy label across middle
        if has_label and h >= 5 and w >= 3:
            ly = y + (h // 2)
            lx0 = x + (1 if w >= 4 else 0)
            lx1 = x + w - 2
            self.hline(lx0, lx1, ly, "white", 6)
            if h >= 6:
                self.hline(lx0, lx1, ly + 1, "coolwhite", 4)
            if dot_ramp is not None:
                self.p(lx0, ly, dot_ramp, 3)

    def draw_first_aid_box(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Rounded enamel white first-aid case with chrome clasp & bold red cross."""
        # Top handle
        mx = (x0 + x1) // 2
        self.hline(mx - 1, mx + 1, y0 - 1, "steel", 2)
        self.p(mx, y0 - 1, "steel", 5)

        # Rounded body
        self.soft_box(
            x0,
            y0,
            x1,
            y1,
            ramp="coolwhite",
            fill_idx=5,
            hi_idx=5,
            sh_idx=3,
            contour_idx=0,
            round_corners=True,
        )
        # Bright pure enamel front highlight
        if x1 - x0 >= 5 and y1 - y0 >= 5:
            self.hline(x0 + 2, x1 - 2, y0 + 1, "white", 6)
            # Lid seam & clasp
            lid_y = y0 + 2
            self.hline(x0 + 1, x1 - 1, lid_y, "coolwhite", 2)
            self.p(mx, lid_y, "steel", 1)

        # Crisp emerald medical cross centered on lower front face
        cx = (x0 + x1) // 2
        cy = (y0 + y1 + 1) // 2 + (1 if (y1 - y0) >= 6 else 0)
        self.p(cx, cy, "green", 3)
        self.p(cx - 1, cy, "green", 3)
        self.p(cx + 1, cy, "green", 2)
        self.p(cx, cy - 1, "green", 4)
        if cy + 1 < y1:
            self.p(cx, cy + 1, "green", 2)

    def verify_locked_palette(self) -> tuple[int, int, int]:
        """Return (palette_violations, alpha_violations, pure_black_pixels)."""
        pv = 0
        av = 0
        pb = 0
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                if a == 0:
                    continue
                if a != 255:
                    av += 1
                if (r, g, b) == (0, 0, 0):
                    pb += 1
                if (r, g, b) not in self.pal.allowed_rgb:
                    pv += 1
        return pv, av, pb

    def save(self, out_path: Path) -> None:
        pv, av, pb = self.verify_locked_palette()
        if pv or av or pb:
            raise ValueError(
                f"{out_path.name} failed internal check: pv={pv}, av={av}, pure_black={pb}"
            )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, format="PNG")


# ==============================================================================
# 1. oz-in-broken-med-cabinet.png (3x3 = 48x48px)
# Shattered pale-steel hospital pharmacy cabinet (coolwhite/steel, visible 3/4
# top board, one glass door cracked open glass/teal, shelves of labeled
# brown/blue medicine bottles, bandages & red-cross first-aid box).
# ==============================================================================
def draw_broken_med_cabinet(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(48, 48, pal)

    # --- 1. Grounded Hospital Cabinet Shadow & Floor Debris (y=43..47) ---
    c.fill_rect(6, 44, 42, 45, "kuro", 0)
    c.hline(5, 43, 45, "asphalt", 0)
    c.hline(7, 44, 46, "asphalt", 1)
    # Shadow cast forward by swung-open right glass door (x=36..45, y=43..46)
    c.fill_rect(36, 44, 45, 45, "kuro", 0)
    c.hline(37, 46, 46, "asphalt", 1)

    # Short hospital steel cabinet legs (left x=5..8, right x=39..42, y=42..44)
    for lx in (5, 39):
        c.fill_rect(lx, 42, lx + 2, 44, "steel", 2)
        c.vline(lx, 42, 44, "steel", 4)
        c.vline(lx + 2, 42, 44, "steel", 0)
        c.hline(lx, lx + 2, 44, "kuro", 1)

    # --- 2. Visible 3/4 Top Board of Pale-Steel Pharmacy Cabinet (y=3..10) ---
    # Perspective trapezoid: rear x=6..41 at y=3 widening to front x=4..43 at y=9
    c.hline(6, 41, 3, "coolwhite", 0)
    for ty in range(4, 10):
        inset = 2 if ty <= 5 else (1 if ty <= 7 else 0)
        lx = 4 + inset
        rx = 43 - inset
        c.p(lx, ty, "coolwhite", 0)
        c.p(rx, ty, "steel", 1)
        for tx in range(lx + 1, rx):
            # Subtle brushed pale-enamel 3/4 top sheen
            band = (tx + ty * 2) % 11
            if ty == 4 or band in (1, 2):
                c.p(tx, ty, "coolwhite", 5)
            elif ty == 9:
                c.p(tx, ty, "coolwhite", 3)
            elif band == 7:
                c.p(tx, ty, "coolwhite", 3)
            else:
                c.p(tx, ty, "coolwhite", 4)

    # Front lip cornice & under-soffit shadow (y=9..11)
    c.hline(4, 43, 9, "white", 6)
    c.p(4, 9, "coolwhite", 1)
    c.p(43, 9, "steel", 2)
    c.hline(4, 43, 10, "coolwhite", 2)
    c.hline(5, 42, 11, "steel", 1)

    # Props perched on the 3/4 Top Board (anchored to mc-c-campus-aid-counter.png!):
    # (a) Red-cross emergency first-aid case on top-left (x=7..16, y=1..8)
    c.fill_rect(8, 7, 17, 8, "coolwhite", 2)  # soft cast shadow on cabinet top
    c.draw_first_aid_box(7, 1, 16, 7)

    # (b) Tipped amber disinfectant bottle + rolled gauze pack on top-right (x=27..39, y=2..8)
    c.fill_rect(28, 7, 40, 8, "coolwhite", 2)
    # Upright amber bottle (x=35..38, y=2..7)
    c.draw_med_bottle(35, 2, 4, 6, body_ramp="orange", cap_ramp="steel", cap_idx=3, has_label=True, dot_ramp="red")
    # Small blue vaccine vial beside it (x=31..33, y=3..7) with crisp steel crimp cap
    c.draw_med_bottle(31, 3, 3, 5, body_ramp="blue", cap_ramp="steel", cap_idx=3, has_label=False)
    c.p(31, 4, "glass", 6)
    # Tipped pill bottle on its side (x=24..29, y=5..7)
    c.fill_rect(24, 5, 28, 7, "wood", 4)
    c.hline(24, 28, 5, "orange", 4)
    c.hline(25, 27, 6, "white", 6)
    c.vline(29, 5, 6, "coolwhite", 5)
    c.p(30, 7, "white", 6)  # spilled white tablet on top board

    # --- 3. Main Pale-Steel Cabinet Chassis & Pharmacy Header Band (x=4..43, y=11..42) ---
    c.soft_box(4, 11, 43, 42, ramp="coolwhite", fill_idx=4, hi_idx=5, sh_idx=2, contour_idx=0)
    # Right-hand 1px 3D side thickness strip (x=43..44, y=10..42)
    c.vline(43, 10, 42, "steel", 2)
    c.vline(44, 11, 42, "steel", 0)

    # Enamel Pharmacy Fascia Header (x=6..41, y=12..15)
    c.fill_rect(6, 12, 41, 14, "coolwhite", 5)
    c.hline(6, 41, 12, "white", 6)
    c.hline(6, 41, 15, "coolwhite", 1)
    # Green hospital pharmacy cross centered at x=23..24, y=12..14
    c.hline(22, 25, 13, "green", 3)
    c.vline(23, 12, 14, "green", 4)
    c.vline(24, 12, 14, "green", 3)
    c.p(23, 13, "green", 5)
    # Left departmental tag plate ("PHARM / 약제실")
    c.fill_rect(8, 13, 15, 14, "tile", 3)
    c.hline(9, 14, 13, "white", 5)
    # Eerie dried blood / rust hand-smudge near broken right door corner!
    c.p(37, 13, "aka", 3)
    c.p(38, 13, "red", 2)
    c.p(38, 14, "aka", 2)
    c.p(39, 14, "aka", 4)

    # --- 4. Upper Double-Bay Pharmacy Vitrine Interior (x=6..41, y=16..34) ---
    # Outer recessed dark steel vitrine frame + center mullion stile (x=23..24)
    c.fill_rect(6, 16, 41, 34, "kuro", 0)
    c.stroke_rect(6, 16, 41, 34, "steel", 2)
    c.vline(23, 16, 34, "coolwhite", 3)
    c.vline(24, 16, 34, "steel", 2)

    # Interior back-wall cool hospital shadow gradient (left bay x=7..22, right bay x=25..40)
    for bay_x0, bay_x1 in ((7, 22), (25, 40)):
        c.fill_rect(bay_x0, 17, bay_x1, 33, "kuro", 1)
        # Subtle pale-steel interior back-panel slats visible behind bottles
        for sy in (18, 24, 30):
            c.hline(bay_x0, bay_x1, sy, "tile", 0)

    # Three interior steel medicine shelves (top y=22, mid y=28, bottom floor y=34)
    for sy in (22, 28, 34):
        c.hline(7, 22, sy, "steel", 4)
        c.hline(25, 40, sy, "steel", 4)
        if sy < 34:
            c.hline(7, 22, sy + 1, "kuro", 0)
            c.hline(25, 40, sy + 1, "kuro", 0)

    # === Left Bay Contents (x=7..22): Shattered glass frame, rich pharmacy bottles & trauma kit ===
    # Shelf 1 (y=17..21): Amber syrup bottle, blue vaccine bottle, sterile bandage box
    c.draw_med_bottle(8, 17, 4, 5, body_ramp="orange", cap_ramp="coolwhite", cap_idx=5, has_label=True, dot_ramp="red")
    c.draw_med_bottle(13, 17, 3, 5, body_ramp="blue", cap_ramp="steel", cap_idx=5, has_label=True, dot_ramp="teal")
    # White & green antibiotic carton (x=17..21, y=18..21)
    c.fill_rect(17, 18, 21, 21, "white", 5)
    c.hline(17, 21, 18, "white", 6)
    c.hline(17, 21, 19, "green", 4)
    c.vline(21, 18, 21, "coolwhite", 2)

    # Shelf 2 (y=23..27): Large brown iodine bottle, green antiseptic bottle, cobalt vial
    c.draw_med_bottle(8, 23, 4, 5, body_ramp="wood", cap_ramp="steel", cap_idx=5, has_label=True, dot_ramp="orange")
    c.p(9, 24, "orange", 4)  # warm amber highlight on brown glass
    c.draw_med_bottle(13, 23, 4, 5, body_ramp="green", cap_ramp="white", cap_idx=6, has_label=True, dot_ramp="red")
    c.draw_med_bottle(18, 24, 3, 4, body_ramp="blue", cap_ramp="coolwhite", cap_idx=5, has_label=False)

    # Shelf 3 (y=29..33): Compact red-cross first-aid box + stacked rolled gauze bandages
    c.fill_rect(8, 29, 14, 33, "white", 5)
    c.hline(8, 14, 29, "white", 6)
    c.vline(14, 29, 33, "coolwhite", 2)
    # Emerald cross on inner first-aid box
    c.p(11, 31, "green", 3)
    c.p(10, 31, "green", 4)
    c.p(12, 31, "green", 2)
    c.p(11, 30, "green", 4)
    c.p(11, 32, "green", 2)
    # Two rolled sterile white gauze bandage cylinders (x=16..21, y=30..33)
    for gx in (16, 19):
        c.fill_rect(gx, 30, gx + 2, 33, "coolwhite", 4)
        c.vline(gx, 30, 33, "white", 6)
        c.vline(gx + 2, 30, 33, "coolwhite", 2)
        c.hline(gx, gx + 2, 31, "teal", 4)  # sterile wrapper band

    # Jagged shattered glass remnants clinging to corners of Left Bay!
    # Upper-left triangular glass shard (x=7..13, y=17..21)
    c.line(7, 17, 13, 17, "glass", 4)
    c.line(7, 18, 11, 18, "glass", 3)
    c.line(7, 19, 9, 19, "teal", 3)
    c.line(7, 20, 13, 17, "white", 6)  # razor-sharp white fracture edge!
    c.p(7, 21, "glass", 5)
    # Lower-right jagged shard tooth in left bay (x=18..22, y=31..33)
    c.line(20, 33, 22, 30, "white", 6)
    c.p(21, 32, "glass", 4)
    c.p(22, 32, "teal", 3)
    c.p(22, 33, "glass", 3)

    # === Right Bay Contents (x=25..40) + Swung-Open Cracked Glass Door (x=34..46) ===
    # Exposed shelves inside right bay (visible at x=25..34):
    # Shelf 1 (y=17..21): Teal vaccine ampoule rack + blue bottle
    c.fill_rect(26, 19, 32, 21, "steel", 3)
    for ax in (27, 29, 31):
        c.vline(ax, 17, 19, "teal", 4)
        c.p(ax, 17, "white", 6)
    c.draw_med_bottle(33, 17, 3, 5, body_ramp="blue", cap_ramp="white", cap_idx=6, has_label=False)

    # Shelf 2 (y=23..27): Tipped brown bottle + orange biohazard specimen box
    c.fill_rect(26, 25, 30, 27, "orange", 3)
    c.hline(26, 29, 25, "orange", 4)
    c.hline(27, 29, 26, "white", 6)
    c.fill_rect(31, 23, 35, 27, "red", 3)
    c.hline(31, 34, 23, "red", 4)
    c.p(33, 25, "yellow", 5)

    # Shelf 3 (y=29..33): Rolled gauze bandages & blue surgical mask box
    c.fill_rect(26, 30, 31, 33, "blue", 3)
    c.hline(26, 30, 30, "blue", 5)
    c.hline(27, 30, 31, "white", 6)
    c.fill_rect(32, 30, 35, 33, "white", 5)
    c.vline(32, 30, 33, "white", 6)

    # **Cracked-Open Right Glass Door Leaf** swinging outward in 3/4 perspective!
    # Hinged along right cabinet stile x=41, swinging forward-right to x=46 (y=16..37)
    # Angled steel door frame top (x=35..45, y=16..18) & bottom (x=35..45, y=34..36)
    c.line(41, 16, 35, 18, "coolwhite", 4)
    c.line(41, 17, 35, 19, "steel", 2)
    c.line(41, 34, 35, 36, "steel", 2)
    c.line(41, 35, 35, 37, "steel", 0)
    c.vline(35, 18, 36, "coolwhite", 3)  # swinging leading stile of open door
    c.vline(34, 18, 36, "steel", 1)      # leading edge contour
    c.vline(41, 16, 35, "steel", 3)      # hinge stile with two chrome knuckles
    c.p(41, 19, "steel", 6)
    c.p(41, 31, "steel", 6)

    # Translucent teal/blue glass pane inside the swung-open door (x=36..40, y=18..34)
    for gy in range(18, 35):
        for gx in range(36, 41):
            # Missing shattered notch in middle-left of the swung glass pane!
            if 24 <= gy <= 28 and gx <= 37:
                continue
            tone_ramp = "teal" if (gx + gy) % 4 == 0 else "glass"
            tone_idx = 4 if (gx + gy) % 5 in (0, 1) else 3
            c.p(gx, gy, tone_ramp, tone_idx)

    # Crisp spiderweb crack lines radiating from impact point (x=36, y=26) across glass door!
    c.line(36, 23, 40, 19, "white", 6)
    c.line(37, 25, 40, 25, "glass", 6)
    c.line(36, 28, 40, 33, "white", 6)
    c.p(38, 22, "glass", 6)
    c.p(39, 29, "glass", 6)

    # Chrome vertical door handle on swinging leading stile (x=35, y=24..28)
    c.vline(35, 24, 28, "white", 6)
    c.p(35, 28, "steel", 3)

    # --- 5. Lower Twin Apothecary Drawers (x=6..41, y=35..41, mc-c-campus-aid-counter style) ---
    # Left Drawer (closed, recessed soft bevel: x=6..22, y=36..41)
    c.beveled_panel(6, 36, 22, 40, ramp="coolwhite", fill_idx=4, hi_idx=5, sh_idx=2)
    c.hline(6, 22, 41, "steel", 1)
    # Chrome cup-pull handle + blue index sticker
    c.hline(12, 16, 38, "steel", 2)
    c.hline(13, 15, 39, "white", 6)
    c.fill_rect(18, 37, 20, 38, "teal", 4)
    c.p(18, 37, "white", 6)

    # Right Drawer (pulled slightly ajar 1px lower/forward! x=24..41, y=36..42)
    c.hline(24, 41, 36, "kuro", 0)  # dark open drawer gap revealing contents!
    c.hline(26, 31, 36, "white", 5)  # gauze roll peeking inside open drawer
    c.hline(34, 38, 36, "red", 4)    # red tourniquet/box peeking inside
    c.beveled_panel(24, 37, 41, 41, ramp="coolwhite", fill_idx=4, hi_idx=5, sh_idx=2)
    c.hline(24, 41, 42, "steel", 0)
    # Chrome handle + red biohazard label sticker on right drawer
    c.hline(30, 34, 39, "steel", 2)
    c.hline(31, 33, 40, "white", 6)
    c.fill_rect(36, 38, 39, 40, "red", 3)
    c.p(37, 39, "white", 6)

    # --- 6. Shattered Glass Shards & Spilled Vaccine Vial on Floor (y=44..47) ---
    # Tipped blue vaccine vial rolled onto floor (x=12..15, y=45..46)
    c.hline(12, 14, 45, "blue", 4)
    c.hline(12, 14, 46, "blue", 2)
    c.p(15, 45, "white", 6)
    # Sparkling glass shards & spilled white tablets across floor
    for sx, sy, sr, si in (
        (9, 45, "glass", 5),
        (18, 46, "white", 6),
        (19, 46, "glass", 4),
        (27, 45, "teal", 5),
        (32, 46, "glass", 6),
        (33, 46, "glass", 4),
        (38, 46, "white", 6),
        (39, 45, "teal", 4),
        (42, 46, "glass", 5),
    ):
        c.p(sx, sy, sr, si)

    return c


# ==============================================================================
# 2. oz-in-gurney-iv-stand.png (3x2 = 48x32px)
# Abandoned hospital wheeled gurney stretcher (steel/coolwhite crumpled sheet &
# green blanket midori) paired with a tall chrome IV drip pole hanging saline
# bag (glass/teal) & folded wheelchair beside it.
# ==============================================================================
def draw_gurney_iv_stand(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(48, 32, pal)

    # --- 1. Grounded Contact Shadows Under Gurney, IV Base, and Folded Wheelchair ---
    c.fill_rect(3, 29, 30, 30, "kuro", 0)
    c.hline(2, 31, 30, "asphalt", 0)
    c.hline(4, 31, 31, "asphalt", 1)
    # IV base & wheelchair shadow (x=28..46, y=29..31)
    c.fill_rect(29, 29, 45, 30, "kuro", 0)
    c.hline(32, 46, 31, "asphalt", 1)

    # --- 2. Tall Chrome IV Drip Pole & Hanging Saline Bag (x=26..35, y=1..29) ---
    # Drawn before foreground gurney corner / wheelchair overlap so layering is crisp!
    # 5-star wheeled spider base (x=27..34, y=27..29)
    c.hline(27, 34, 28, "steel", 3)
    c.hline(28, 33, 27, "steel", 5)
    c.p(27, 29, "kuro", 1)
    c.p(30, 29, "kuro", 1)
    c.p(34, 29, "kuro", 1)

    # Tall vertical brushed-chrome IV pole (x=30..31, y=2..27)
    c.vline(30, 2, 27, "steel", 6)
    c.vline(31, 2, 27, "steel", 3)
    c.p(30, 14, "steel", 4)  # height-adjustment locking collar
    c.p(31, 14, "steel", 1)

    # Twin curved ram's-horn IV hooks at top (x=26..34, y=1..2)
    c.hline(27, 33, 1, "steel", 5)
    c.p(26, 2, "steel", 4)
    c.p(34, 2, "steel", 4)
    c.p(30, 1, "white", 6)

    # Primary Hanging Translucent Saline Bag on Left Hook (x=25..29, y=3..10, glass/teal)
    c.p(27, 2, "steel", 4)  # hanger eyelet
    c.soft_box(25, 3, 29, 9, ramp="glass", fill_idx=4, hi_idx=6, sh_idx=2, contour_idx=1, round_corners=True)
    # Saline fluid meniscus & teal medical tint in lower half of bag
    c.hline(26, 28, 4, "white", 6)
    c.fill_rect(26, 6, 28, 8, "teal", 4)
    c.p(26, 6, "teal", 5)
    c.p(27, 5, "white", 6)  # crisp medical measurement label
    # Drip chamber & translucent IV tubing looping down onto gurney!
    c.p(27, 10, "glass", 6)
    c.p(27, 11, "teal", 4)
    c.p(26, 12, "glass", 5)
    c.p(25, 13, "teal", 4)
    c.p(24, 14, "glass", 5)

    # Secondary Small Antibiotic / Plasma Pouch on Right Hook (x=32..35, y=3..8)
    c.soft_box(32, 3, 35, 7, ramp="red", fill_idx=3, hi_idx=5, sh_idx=1, contour_idx=0, round_corners=True)
    c.p(33, 5, "white", 5)
    c.p(33, 8, "glass", 5)
    c.p(32, 9, "teal", 3)

    # --- 3. Abandoned Wheeled Hospital Gurney Stretcher (x=1..29, y=9..29) ---
    # Lower tubular steel undercarriage & oxygen-bottle tray (x=4..27, y=20..28)
    # Upper sub-frame rail directly under mattress deck (x=4..27, y=20)
    c.hline(4, 27, 20, "steel", 3)
    # Scissor-lift X-struts beneath stretcher frame (x=7..23, y=21..25)
    c.line(7, 21, 22, 25, "steel", 3)
    c.line(8, 21, 23, 25, "steel", 5)
    c.line(22, 21, 7, 25, "steel", 2)
    c.line(23, 21, 8, 25, "steel", 4)
    # Green emergency oxygen cylinder strapped onto lower gurney tray (x=11..19, y=24..25)
    c.hline(11, 18, 24, "midori", 5)
    c.hline(11, 18, 25, "midori", 3)
    c.p(19, 24, "steel", 6)  # brass/chrome regulator valve
    c.p(19, 25, "yellow", 4)

    # Lower horizontal stretcher chassis rail (x=4..27, y=26)
    c.hline(4, 27, 26, "steel", 4)
    c.hline(5, 26, 25, "steel", 2)
    # Vertical corner legs connecting mattress deck to caster forks
    for gx in (5, 25):
        c.vline(gx, 20, 26, "steel", 4)
        c.vline(gx + 1, 20, 26, "steel", 2)

    # 4 Hospital Swivel Casters with red brake levers (front-left x=4, mid-left x=10, mid-right x=20, front-right x=25)
    for wx in (4, 10, 20, 25):
        c.p(wx, 27, "red", 4)       # red locking brake pedal
        c.p(wx + 1, 27, "steel", 5)  # chrome caster fork
        c.fill_rect(wx, 28, wx + 2, 29, "kuro", 1)
        c.p(wx + 1, 28, "steel", 4)  # wheel axle hub

    # Gurney Mattress Deck & Inclined Headrest in 3/4 Top-Down Perspective (x=1..29, y=9..20)
    # Inclined 3/4 Headrest Cushion on Left (x=2..10, y=9..17)
    c.soft_box(2, 9, 10, 17, ramp="coolwhite", fill_idx=4, hi_idx=5, sh_idx=2, contour_idx=0, round_corners=True)
    # Puffy hospital pillow on headrest (x=3..9, y=10..15)
    c.fill_rect(3, 10, 8, 14, "white", 6)
    c.hline(3, 8, 14, "coolwhite", 3)
    c.vline(8, 10, 14, "coolwhite", 4)
    # Subtle eerie dark stain / triage bandage smudge on pillow corner
    c.p(7, 12, "aka", 3)
    c.p(8, 13, "aka", 2)

    # Main Horizontal 3/4 Mattress Top Plane (x=9..28, y=11..18)
    c.hline(9, 27, 11, "coolwhite", 0)
    c.fill_rect(9, 12, 27, 17, "coolwhite", 4)
    c.hline(9, 26, 12, "white", 6)
    # Crumpled white hospital bedsheet wrinkles (x=9..16, y=12..17)
    c.line(10, 13, 14, 16, "coolwhite", 2)
    c.line(11, 13, 15, 16, "white", 6)
    c.line(13, 12, 16, 15, "coolwhite", 3)
    # Rumpled corner of white sheet hanging slightly at x=10..13, y=18..19
    c.fill_rect(10, 18, 13, 19, "coolwhite", 4)
    c.hline(10, 12, 18, "white", 5)
    c.hline(10, 13, 20, "coolwhite", 1)

    # **Draped Hospital Green Blanket (`midori` ramp!)** bunched over right half & hanging over front rail!
    # Top 3/4 surface of crumpled green blanket (x=15..27, y=12..18)
    c.fill_rect(15, 12, 26, 17, "midori", 4)
    c.hline(16, 25, 12, "midori", 6)  # sunlit top fold
    c.line(16, 13, 21, 17, "midori", 5)
    c.line(18, 13, 23, 17, "midori", 2)  # deep fabric crease
    c.line(21, 12, 25, 16, "midori", 5)
    c.vline(26, 13, 17, "midori", 2)
    # Draped blanket overhang cascading down front side of gurney (x=16..24, y=18..22)
    c.fill_rect(16, 18, 23, 21, "midori", 3)
    c.vline(16, 18, 21, "midori", 2)
    c.vline(18, 18, 21, "midori", 5)
    c.vline(20, 18, 22, "midori", 2)
    c.vline(22, 18, 21, "midori", 4)
    c.vline(23, 18, 21, "midori", 1)
    c.hline(17, 22, 22, "midori", 1)  # soft bottom hem contour of draped blanket

    # Steel Gurney Bumper Chassis Rim & Corner Guards (y=18..20)
    # Left & right tubular push handles + orange rubber corner bumpers
    c.vline(1, 12, 17, "steel", 4)
    c.p(1, 11, "steel", 6)
    c.p(2, 18, "orange", 4)  # head-end rubber bumper
    c.p(3, 19, "steel", 3)
    c.hline(4, 9, 19, "steel", 4)
    c.hline(4, 9, 20, "steel", 1)
    c.hline(24, 28, 18, "steel", 4)
    c.hline(24, 28, 19, "steel", 2)
    c.p(28, 18, "orange", 4)  # foot-end rubber bumper
    c.vline(28, 13, 17, "steel", 4)  # foot-end push bow
    c.p(28, 12, "steel", 6)

    # Chrome Collapsible Side Safety Rail along front edge (x=6..16, y=15..18 — partially visible alongside blanket)
    c.hline(6, 16, 15, "white", 6)
    c.hline(6, 15, 16, "steel", 3)
    for rx in (7, 10, 13):
        c.vline(rx, 16, 18, "steel", 4)

    # Clip-on Patient Medical Chart hanging at foot end (x=25..28, y=14..18)
    c.fill_rect(25, 14, 27, 17, "cream", 5)
    c.hline(25, 27, 14, "steel", 5)
    c.p(26, 16, "red", 3)

    # --- 4. Folded Hospital Wheelchair Parked Beside IV Stand (x=33..46, y=9..29) ---
    # Viewed in realistic compact folded 3/4 profile (twin backrest posts & accordioned navy vinyl sling)
    # Rear push handles & twin vertical chrome backrest tubes (back tube x=37, front tube x=42)
    c.hline(36, 38, 9, "kuro", 1)    # rear rubber push grip
    c.hline(41, 43, 10, "kuro", 1)   # front rubber push grip
    c.vline(37, 10, 21, "steel", 4)
    c.vline(42, 11, 22, "steel", 5)

    # Folded Navy-Blue Hospital Vinyl Backrest & Accordioned Seat Sling (x=35..42, y=11..20)
    c.fill_rect(37, 11, 41, 18, "navy", 2)
    c.vline(38, 11, 17, "navy", 4)   # folded backrest cushion ridge
    c.vline(40, 12, 18, "navy", 3)
    c.hline(38, 41, 11, "blue", 4)   # top edge highlight of folded vinyl
    # Accordioned seat crease folded upward in the middle (x=34..40, y=16..20)
    c.fill_rect(34, 17, 40, 20, "navy", 3)
    c.hline(34, 39, 17, "blue", 4)   # folded seat sling crest!
    c.hline(34, 40, 20, "navy", 0)

    # Tubular Chrome Armrest & Front Leg / Footplate Frame (x=33..41, y=15..27)
    c.hline(35, 41, 15, "steel", 5)  # padded armrest bar
    c.hline(36, 39, 14, "kuro", 2)   # dark armrest pad
    c.vline(34, 16, 26, "steel", 5)  # front chrome frame downtube
    c.vline(35, 17, 26, "steel", 2)
    # Folded-up aluminum footplate at bottom-left of wheelchair (x=32..34, y=24..26)
    c.fill_rect(32, 24, 33, 26, "steel", 4)
    c.p(32, 24, "steel", 6)

    # Small Front Swivel Caster Wheel of Wheelchair (x=33..35, y=27..29)
    c.fill_rect(33, 27, 35, 29, "kuro", 1)
    c.p(34, 28, "steel", 5)

    # Sculpted Round 9x9 Spoked Rear Wheelchair Wheel (center cx=41, cy=24 -> x=37..45, y=20..28)
    wheel_rows = [
        (20, 39, 43),
        (21, 38, 44),
        (22, 37, 45),
        (23, 37, 45),
        (24, 37, 45),
        (25, 37, 45),
        (26, 37, 45),
        (27, 38, 44),
        (28, 39, 43),
    ]
    # Subtle rear wheel behind it (offset -2px in x, -1px in y for 3/4 depth!)
    for wy, wx0, wx1 in wheel_rows:
        c.p_if_empty(wx0 - 1, wy - 1, "kuro", 2)
        c.p_if_empty(wx1 - 1, wy - 1, "kuro", 1)

    # Foreground spoked wheel: dark rubber tire outer ring + brushed steel push-rim + spokes + bright hub
    for wy, wx0, wx1 in wheel_rows:
        for wx in range(wx0, wx1 + 1):
            dist_sq = (wx - 41) ** 2 + (wy - 24) ** 2
            if dist_sq >= 13:
                # Outer dark rubber tire
                c.p(wx, wy, "kuro", 1 if wy <= 24 else 0)
            elif dist_sq >= 8:
                # Brushed aluminum hand-rim
                c.p(wx, wy, "steel", 5 if (wx + wy) <= 65 else 3)
            elif dist_sq <= 1:
                # Chrome axle hub
                c.p(wx, wy, "white" if (wx == 41 and wy == 24) else "steel", 6 if (wx == 41 and wy == 24) else 4)
            else:
                # Crisp cross/diagonal wire spokes over subtle rear-wheel shadow
                if wx == 41 or wy == 24 or abs(wx - 41) == abs(wy - 24):
                    c.p(wx, wy, "steel", 4)
                elif wx <= 40 and wy <= 24:
                    c.p(wx, wy, "navy", 1)
                else:
                    c.p(wx, wy, "asphalt", 2)

    return c


# ==============================================================================
# 3. oz-in-morgue-coolers.png (4x3 = 64x48px)
# Eerie Stainless-Steel Hospital Morgue Body-Cooler Bank (steel/coolwhite 2x3
# grid of heavy latched stainless doors, digital red temperature LEDs, one lower
# tray slightly ajar & sealed with a yellow-red talisman yellow/red!).
# ==============================================================================
def draw_morgue_coolers(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(64, 48, pal)

    # --- 1. Grounded Morgue Plinth & Contact Shadow (y=43..47) ---
    c.fill_rect(4, 44, 60, 46, "kuro", 0)
    c.hline(3, 61, 46, "asphalt", 0)
    c.hline(5, 62, 47, "asphalt", 1)
    # Recessed dark hospital toe-kick plinth (x=4..59, y=42..44)
    c.fill_rect(4, 42, 59, 44, "kuro", 1)
    c.hline(4, 59, 42, "steel", 1)

    # --- 2. 3/4 Brushed Stainless-Steel Top Deck & Condenser Unit (x=3..60, y=1..10) ---
    # Perspective trapezoid top plane: rear x=6..57 at y=3 -> front x=3..60 at y=9
    c.hline(6, 57, 3, "steel", 1)
    for ty in range(4, 10):
        inset = 2 if ty <= 5 else (1 if ty <= 7 else 0)
        lx = 3 + inset
        rx = 60 - inset
        c.p(lx, ty, "steel", 2)
        c.p(rx, ty, "steel", 0)
        for tx in range(lx + 1, rx):
            band = (tx + ty * 2) % 14
            if ty == 4 or band in (2, 3):
                c.p(tx, ty, "coolwhite", 4)
            elif band in (1, 4):
                c.p(tx, ty, "steel", 5)
            elif band in (10, 11):
                c.p(tx, ty, "steel", 3)
            else:
                c.p(tx, ty, "steel", 4)

    # Modular bay expansion seams across 3/4 top plane (aligning with the 3 column bays)
    for sx in (22, 41):
        c.vline(sx, 4, 9, "steel", 2)
        c.vline(sx + 1, 4, 9, "coolwhite", 4)

    # Front stainless bullnose cornice lip (y=9..10)
    c.hline(3, 60, 9, "coolwhite", 5)
    c.p(3, 9, "steel", 3)
    c.p(60, 9, "steel", 1)
    c.hline(3, 60, 10, "steel", 2)

    # Top-Left Industrial Refrigeration Condenser & Coolant Pipe (x=7..20, y=1..7)
    c.fill_rect(8, 7, 21, 8, "steel", 2)  # cast shadow on stainless deck
    c.soft_box(7, 1, 19, 7, ramp="steel", fill_idx=3, hi_idx=5, sh_idx=1, contour_idx=0)
    # Dark louvered condenser intake grille (x=9..14, y=3..6)
    c.fill_rect(9, 3, 14, 6, "kuro", 1)
    c.hline(9, 14, 3, "kuro", 0)
    c.hline(9, 14, 5, "kuro", 0)
    # Fan/compressor badge & green power LED on right half of condenser
    c.fill_rect(16, 3, 17, 5, "steel", 4)
    c.p(17, 2, "green", 4)
    # Insulated copper refrigerant lines running right across top deck (x=20..33, y=5..6)
    c.hline(20, 32, 5, "orange", 4)
    c.hline(20, 32, 6, "wood", 3)
    c.vline(33, 5, 7, "steel", 2)  # deck manifold fitting

    # Top-Right Autopsy Log Clipboard & Steel Kidney Tray (x=45..56, y=4..8)
    c.fill_rect(45, 5, 51, 8, "wood", 4)
    c.fill_rect(46, 5, 50, 7, "cream", 5)
    c.hline(47, 49, 4, "steel", 5)
    c.p(47, 6, "red", 3)
    # Small stainless specimen tray beside clipboard (x=53..57, y=5..7)
    c.soft_box(53, 5, 57, 7, ramp="coolwhite", fill_idx=4, hi_idx=5, sh_idx=2, contour_idx=1)

    # --- 3. Main Stainless-Steel Morgue Wall Chassis & Digital LED Header (x=3..60, y=11..42) ---
    c.fill_rect(3, 11, 60, 42, "steel", 3)
    c.vline(3, 10, 42, "steel", 4)
    c.vline(2, 11, 42, "steel", 1)
    c.vline(60, 10, 42, "steel", 1)
    c.vline(61, 11, 43, "kuro", 0)  # 3D right side return wall

    # Recessed Dark Instrument & Digital Red Temperature Header Bar (x=5..58, y=11..14)
    c.fill_rect(5, 11, 58, 14, "kuro", 1)
    c.hline(5, 58, 11, "steel", 1)
    c.hline(5, 58, 14, "steel", 4)

    # Three per-column Digital Red Temperature LED Readouts!
    # Col 0 (x=9..17): "-04C" steady red LED + green compressor dot
    # Col 1 (x=28..36): "-04C" steady red LED + green dot
    # Col 2 / Talisman column or Col 1 lower alarm: let's put per-column displays & blinking alarm!
    led_Readouts = [
        (8, 17, "green", 4, False),   # Col 0 normal (-04)
        (27, 36, "red", 5, True),     # Col 1 ALARM / blinking warning above the ajar talisman bay!
        (46, 55, "green", 4, False),  # Col 2 normal (-04)
    ]
    for lx0, lx1, status_ramp, status_idx, is_alarm in led_Readouts:
        c.fill_rect(lx0, 12, lx1, 13, "kuro", 0)
        if not is_alarm:
            # Crisp glowing red digital "-04" segments
            c.p(lx0 + 1, 12, "red", 4)
            c.hline(lx0 + 3, lx0 + 4, 12, "red", 5)
            c.hline(lx0 + 3, lx0 + 4, 13, "red", 3)
            c.p(lx0 + 6, 12, "orange", 5)
            c.p(lx0 + 6, 13, "red", 4)
            c.p(lx1 - 1, 12, status_ramp, status_idx)
        else:
            # Urgent bright crimson/amber "ERR" / temperature rise warning over Col 1!
            c.hline(lx0 + 1, lx0 + 2, 12, "orange", 5)
            c.hline(lx0 + 1, lx0 + 2, 13, "red", 4)
            c.p(lx0 + 4, 12, "red", 5)
            c.p(lx0 + 4, 13, "red", 3)
            c.p(lx0 + 6, 12, "red", 5)
            c.p(lx0 + 6, 13, "red", 3)
            c.p(lx1 - 1, 12, "red", 5)
            c.p(lx1 - 1, 13, "yellow", 5)

    # Vertical column mullions & horizontal mid-rail framing the 2x3 grid
    c.vline(22, 15, 41, "steel", 2)
    c.vline(23, 15, 41, "coolwhite", 3)
    c.vline(41, 15, 41, "steel", 2)
    c.vline(42, 15, 41, "coolwhite", 3)
    c.hline(5, 58, 28, "steel", 2)
    c.hline(5, 58, 29, "coolwhite", 4)

    # Helper to draw a closed heavy latched stainless-steel morgue door
    def draw_closed_cooler_door(dx0: int, dy0: int, dx1: int, dy1: int, tag_tint: str = "coolwhite") -> None:
        # Dark rubber airtight gasket surround
        c.stroke_rect(dx0, dy0, dx1, dy1, "kuro", 1)
        # Brushed stainless door face with 3/4 bevel
        c.brushed_metal_plane(
            dx0 + 1,
            dy0 + 1,
            dx1 - 1,
            dy1 - 1,
            ramp="steel",
            base_idx=4,
            hi_idx=5,
            spec_idx=6,
            sh_idx=3,
            diag_offset=dx0 + dy0,
        )
        c.hline(dx0 + 1, dx1 - 2, dy0 + 1, "coolwhite", 5)
        c.vline(dx0 + 1, dy0 + 1, dy1 - 2, "coolwhite", 4)
        c.hline(dx0 + 2, dx1 - 1, dy1 - 1, "steel", 2)
        c.vline(dx1 - 1, dy0 + 2, dy1 - 1, "steel", 2)

        # Left heavy chrome barrel hinges (2 knuckles)
        c.vline(dx0, dy0 + 2, dy0 + 3, "coolwhite", 5)
        c.vline(dx0, dy1 - 3, dy1 - 2, "coolwhite", 5)

        # Centered stainless ID / cadaver card holder frame
        mx = (dx0 + dx1) // 2 - 1
        c.fill_rect(mx - 2, dy0 + 3, mx + 2, dy0 + 5, "steel", 2)
        c.hline(mx - 1, mx + 1, dy0 + 4, tag_tint, 5)

        # Heavy right-hand cam-action compression latch handle
        ly = (dy0 + dy1) // 2 + 1
        c.fill_rect(dx1 - 4, ly - 1, dx1 - 1, ly + 1, "steel", 2)
        c.hline(dx1 - 4, dx1 - 2, ly, "white", 6)
        c.p(dx1 - 1, ly, "coolwhite", 4)

    # --- 4. Render the 5 Closed Cooler Doors + 1 Ajar Talisman-Sealed Lower Door! ---
    # Row 0 (Upper 3 doors, y=16..27):
    draw_closed_cooler_door(5, 16, 21, 27, tag_tint="coolwhite")
    draw_closed_cooler_door(24, 16, 40, 27, tag_tint="cream")
    draw_closed_cooler_door(43, 16, 58, 27, tag_tint="coolwhite")

    # Subtle red quarantine warning sticker on Col 1 Row 0 door (x=36..38, y=18..20)
    c.fill_rect(36, 18, 38, 20, "red", 3)
    c.p(37, 19, "yellow", 5)

    # Row 1 Closed Doors: Col 0 (x=5..21, y=30..41) & Col 2 (x=43..58, y=30..41)
    draw_closed_cooler_door(5, 30, 21, 41, tag_tint="coolwhite")
    draw_closed_cooler_door(43, 30, 58, 41, tag_tint="coolwhite")

    # === EERIE FOCAL BAY: Col 1 Row 1 (x=24..40, y=30..45) — Slightly Ajar Tray + Yellow-Red Talisman! ===
    # Dark freezing interior cavity (x=24..40, y=30..41) with chilled frost mist at top
    c.fill_rect(24, 30, 40, 41, "kuro", 0)
    c.hline(25, 39, 31, "glass", 2)
    c.hline(26, 37, 32, "glass", 1)
    c.p(27, 31, "teal", 4)  # icy frost crystal glint inside dark chamber
    c.p(33, 31, "glass", 5)

    # Heavy Stainless Door cracked ajar on left hinges (x=22..28, y=30..43 — angled 3/4 door leaf!)
    c.fill_rect(23, 30, 28, 42, "steel", 4)
    c.vline(23, 30, 42, "coolwhite", 5)
    c.vline(24, 31, 41, "coolwhite", 4)
    c.vline(28, 31, 43, "steel", 5)  # sunlit inner bevel of cracked door edge
    c.vline(29, 31, 43, "kuro", 1)   # rubber gasket thickness edge
    c.hline(23, 28, 43, "steel", 1)
    # Cam-latch handle on the ajar door leaf
    c.hline(25, 27, 36, "white", 6)
    c.hline(25, 27, 37, "steel", 2)

    # Slightly Pulled-Out Stainless Cadaver Roller Tray (x=29..39, y=34..45)
    # Shrouded body contour under pale hospital morgue sheet peeking on tray!
    c.fill_rect(30, 34, 38, 41, "coolwhite", 3)
    c.fill_rect(31, 34, 36, 39, "coolwhite", 5)
    c.hline(32, 35, 34, "white", 6)
    c.vline(30, 35, 41, "coolwhite", 2)
    c.vline(37, 35, 41, "coolwhite", 2)
    # Dark bloody/necrotic seepage stain soaking corner of morgue shroud!
    c.p(31, 39, "aka", 2)
    c.p(32, 40, "aka", 3)
    c.p(31, 40, "red", 2)
    # Stainless-steel front lip & pull handle of the protruding roller tray (y=41..44)
    c.fill_rect(29, 41, 39, 43, "steel", 4)
    c.hline(29, 39, 41, "coolwhite", 5)
    c.hline(32, 36, 42, "white", 6)  # tray pull bar
    c.hline(29, 39, 44, "steel", 1)
    # Small manila toe-tag dangling over front edge of tray (x=31..32, y=42..44)
    c.fill_rect(31, 42, 32, 44, "cream", 5)
    c.p(31, 43, "red", 3)

    # **PROMINENT YELLOW-RED KOREAN OCCULT SEALING TALISMAN (`부적`, yellow/red!)**
    # Pasted right across the ajar tray/door gap & right mullion (x=35..41, y=30..41) to bind it shut!
    # First: diagonal red sealing cord / secondary narrow talisman strip stretching from ajar door (x=27,y=34) to frame (x=35,y=32)
    c.line(27, 34, 35, 32, "red", 3)
    c.p(28, 34, "yellow", 4)
    c.p(31, 33, "yellow", 5)
    c.p(34, 32, "yellow", 4)

    # Main Vertical Korean Paper Talisman (`x=36..41, y=30..40` — 6x11px crisp rice-paper talisman!)
    c.fill_rect(36, 30, 41, 40, "yellow", 4)
    c.hline(36, 40, 30, "yellow", 5)
    c.vline(36, 30, 39, "yellow", 5)   # bright sunlit yellow paper edge
    c.vline(41, 31, 40, "yellow", 2)   # shaded paper edge
    c.hline(37, 41, 40, "yellow", 2)
    # Torn bottom corner notch for authentic hand-pasted paper look
    c.p(39, 40, "steel", 2)
    # Intricate Vermilion-Red Cinnabar Talismanic Sigil (`부적 주사 문양`, red[2..4]) down the center!
    c.hline(37, 39, 31, "red", 3)      # top three-star / heaven bar
    c.p(38, 32, "red", 4)
    c.hline(37, 40, 33, "red", 3)      # talisman cross-seal
    c.vline(38, 33, 38, "red", 3)      # central spine glyph
    c.p(37, 35, "red", 4)
    c.p(40, 35, "red", 2)
    c.hline(37, 39, 37, "red", 4)      # lower binding rune
    c.p(37, 38, "red", 2)
    c.p(39, 39, "red", 3)

    # Secondary smaller talisman pasted high on upper-right corner of Col 1 frame (x=39..42, y=23..28)
    c.fill_rect(39, 23, 42, 28, "yellow", 4)
    c.vline(39, 23, 27, "yellow", 5)
    c.vline(42, 24, 28, "yellow", 2)
    c.vline(40, 24, 27, "red", 3)
    c.p(41, 25, "red", 4)
    c.p(41, 27, "red", 2)

    # Frost wisps on floor directly below the cracked morgue tray (y=45..46)
    c.p(28, 45, "glass", 5)
    c.p(34, 46, "glass", 4)
    c.p(38, 45, "teal", 4)

    return c


# ==============================================================================
# 4. oz-in-shelter-pop-tent.png (3x3 = 48x48px)
# Korean Civil-Defense Indoor Disaster Relief Privacy Tent (구호 텐트 blue/orange
# dome fiberglass poles & fabric showing 3/4 dome top, unzipped front flap
# revealing sleeping bag & lantern inside).
# ==============================================================================
def draw_shelter_pop_tent(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(48, 48, pal)

    # --- 1. Grounded EVA Shelter Floor Mat & Contact Shadow (x=2..45, y=38..46) ---
    c.fill_rect(4, 44, 44, 45, "kuro", 0)
    c.hline(3, 45, 45, "asphalt", 0)
    c.hline(5, 45, 46, "asphalt", 1)

    # Interlocking slate-blue/grey insulated shelter floor mat (`단열 매트`, x=3..44, y=38..44)
    for my in range(38, 45):
        inset = max(0, 41 - my)
        lx = 3 + inset
        rx = 44 - inset
        for mx in range(lx, rx + 1):
            if my == 44:
                c.p(mx, my, "tile", 1)
            elif mx in (lx, rx):
                c.p(mx, my, "tile", 1)
            else:
                # Subtle puzzle-mat seam at x=24
                tone = 2 if mx == 24 else (4 if (mx + my) % 7 == 0 else 3)
                c.p(mx, my, "tile", tone)
    c.hline(4, 43, 43, "tile", 2)

    # --- 2. Sculpted 3/4 Square-Dome Relief Tent Canopy & Walls (x=6..41, y=4..42) ---
    # Instead of flat stepped boxes, sculpt a genuine taut 3D curved dome:
    #   - Dome crown + 3/4 visible top roof canopy: y=4..18
    #   - Taut sloped/curved side & front tent walls: y=18..42 (x=6..41)
    for y in range(5, 43):
        if y <= 18:
            # Smooth elliptical dome profile from y=5 (x=18..29) to y=18 (x=6..41)
            t = (18 - y) / 13.0  # 0 at y=18, 1 at y=5
            half_w = round(17.5 * math.sqrt(max(0.08, 1.0 - 0.72 * (t ** 1.65))))
            lx = 24 - half_w
            rx = 23 + half_w
        else:
            # Slight taut outward belly of pop-up dome walls (widest around y=27..33, tucked at base y=42)
            belly = 1 if 24 <= y <= 35 else 0
            lx = 6 - belly
            rx = 41 + belly

        for x in range(lx, rx + 1):
            # Soft material-colored dome contour (navy[0..1] / blue[1], zero pure black!)
            if x == lx or x == rx or y == 5:
                c.p(x, y, "navy", 1 if x < 24 else 0)
                continue
            if y == 42:
                c.p(x, y, "navy", 0)
                continue

            # 3/4 Dome Lighting: sunlit upper-left canopy & left gore, mid royal-blue front, shaded right gore
            dx_norm = (x - 23.5) / max(1.0, (rx - lx) * 0.5)
            if y <= 17:
                # Visible 3/4 Top Roof Canopy! Clearly lighter sky/royal blue than front vertical wall
                if dx_norm < -0.25:
                    c.p(x, y, "blue", 5)
                elif dx_norm < 0.30:
                    c.p(x, y, "blue", 4 if y >= 15 else 5)
                else:
                    c.p(x, y, "blue", 3)
            elif y == 18:
                # Subtle horizontal eave seam separating 3/4 roof plane from front tent wall!
                c.p(x, y, "blue", 2 if x >= 24 else 3)
            else:
                # Vertical curved tent body (y=19..41)
                if dx_norm < -0.42:
                    c.p(x, y, "blue", 4)
                elif dx_norm < 0.22:
                    c.p(x, y, "blue", 3)
                elif dx_norm < 0.65:
                    c.p(x, y, "blue", 2)
                else:
                    c.p(x, y, "blue", 1)

    # --- 3. Bright Orange Rain-Fly Crown Cap & Crossed Fiberglass Dome Poles (`blue`/`orange`) ---
    # High-visibility orange hexagonal rain-fly cap on the 3/4 top dome (x=17..30, y=5..12)
    rainfly_rows = [
        (5, 20, 27),
        (6, 18, 29),
        (7, 17, 30),
        (8, 17, 30),
        (9, 18, 29),
        (10, 19, 28),
        (11, 21, 26),
    ]
    for ry, rx0, rx1 in rainfly_rows:
        for rx in range(rx0, rx1 + 1):
            if rx in (rx0, rx1) or ry in (5, 11):
                c.p(rx, ry, "orange", 2 if rx > 24 else 3)
            elif rx <= 23 and ry <= 8:
                c.p(rx, ry, "orange", 5)
            elif rx <= 25:
                c.p(rx, ry, "orange", 4)
            else:
                c.p(rx, ry, "orange", 3)

    # Korean Civil-Defense Relief Tent ID Patch (`구호 A-04`, x=9..13, y=22..26) on left front panel
    c.fill_rect(9, 22, 13, 26, "white", 5)
    c.hline(9, 13, 22, "orange", 4)
    c.p(10, 24, "red", 3)    # relief cross / civil emblem dot
    c.hline(11, 12, 25, "navy", 2)

    # Mesh ventilation window with orange trim on right front panel (x=34..38, y=22..26)
    c.fill_rect(34, 22, 38, 25, "kuro", 2)
    c.hline(34, 38, 22, "orange", 3)
    c.p(35, 24, "steel", 4)
    c.p(37, 23, "steel", 3)

    # Crossed Fiberglass Dome Poles in High-Vis Orange Pole Sleeves!
    # Drawn cleanly AFTER wall patches so the external pole sleeves run uninterrupted from apex to corners!
    # Rear upper dome pole ribs on 3/4 roof plane:
    c.line(22, 6, 9, 16, "kuro", 2)
    c.line(22, 7, 10, 16, "orange", 4)
    c.line(25, 6, 38, 16, "kuro", 1)
    c.line(25, 7, 37, 16, "orange", 3)

    # Front curved fiberglass poles descending uninterrupted along outer edges from apex to front base corners:
    for step in range(40):
        t = step / 39.0
        # Left front pole curve hugging outer-left rib: (22, 6) -> (8, 18) -> (6, 41)
        lx = round((1 - t) ** 2 * 22 + 2 * (1 - t) * t * 7 + (t ** 2) * 6)
        ly = round((1 - t) ** 2 * 6 + 2 * (1 - t) * t * 18 + (t ** 2) * 41)
        c.p(lx, ly, "kuro", 2)
        c.p(lx + 1, ly, "orange", 4 if ly < 28 else 3)

        # Right front pole curve hugging outer-right rib: (25, 6) -> (40, 18) -> (41, 41)
        rx = round((1 - t) ** 2 * 25 + 2 * (1 - t) * t * 40 + (t ** 2) * 41)
        ry = round((1 - t) ** 2 * 6 + 2 * (1 - t) * t * 18 + (t ** 2) * 41)
        c.p(rx, ry, "kuro", 1)
        c.p(rx - 1, ry, "orange", 3 if ry < 28 else 2)

    # Molded central hub connector at top of dome (x=23..24, y=5..7)
    c.fill_rect(23, 5, 24, 7, "kuro", 1)
    c.p(23, 6, "steel", 5)
    c.p(24, 6, "orange", 5)

    # High-vis orange guy-line corner tabs & reflective trim band along lower skirt (y=40..41)
    c.hline(7, 14, 40, "orange", 4)
    c.hline(33, 40, 40, "orange", 3)

    # --- 4. Unzipped Arched Front Doorway + Tied-Back Flaps + Warm Cozy Interior (x=14..33, y=19..42) ---
    # Carve arched opening (x=16..31, y=20..41)
    for iy in range(20, 42):
        arch_in = 3 if iy == 20 else (2 if iy == 21 else (1 if iy in (22, 23) else 0))
        ix0 = 16 + arch_in
        ix1 = 31 - arch_in
        for ix in range(ix0, ix1 + 1):
            # Warm lantern-lit tent interior gradient: dark navy/ink upper dome warming downward
            if iy <= 25:
                c.p(ix, iy, "ink", 0 if iy <= 22 else 1)
            elif iy <= 31:
                c.p(ix, iy, "wood", 1 if ix < 25 else 2)
            else:
                # Tent floor inside entrance warmed by glowing lantern!
                dist_lantern = abs(ix - 28) + abs(iy - 36)
                if dist_lantern <= 5:
                    c.p(ix, iy, "orange", 3)
                elif dist_lantern <= 9:
                    c.p(ix, iy, "wood", 3)
                else:
                    c.p(ix, iy, "wood", 2)

    # Zipper track piping around the arch (steel teeth + orange piping)
    c.hline(19, 28, 19, "orange", 4)
    c.p(18, 20, "orange", 4)
    c.p(29, 20, "orange", 3)
    c.p(17, 21, "steel", 5)
    c.p(30, 21, "steel", 4)

    # Rolled-back & tied-open blue tent door flaps on Left (x=14..16, y=22..41) & Right (x=31..33, y=22..41)
    for fx0, is_left in ((14, True), (31, False)):
        for fy in range(22, 42):
            c.p(fx0, fy, "blue", 5 if is_left else 3)
            c.p(fx0 + 1, fy, "blue", 4 if is_left else 4)
            c.p(fx0 + 2, fy, "navy", 2 if is_left else 1)
        # Orange fabric tie-back toggle loops at mid-height (y=29..30, y=36..37)
        c.hline(fx0, fx0 + 2, 29, "orange", 4)
        c.hline(fx0, fx0 + 1, 36, "orange", 4)

    # === Inside Tent Prop 1: Quilted Sleeping Bag & Plump Pillow (x=17..26, y=26..41) ===
    # Soft white/cream camp pillow at head of sleeping bag (x=19..24, y=26..29)
    c.fill_rect(19, 26, 24, 28, "cream", 5)
    c.hline(19, 23, 26, "white", 6)
    c.hline(19, 24, 29, "cream", 3)
    # Folded warm cream fleece liner collar (x=18..25, y=29..30)
    c.hline(18, 25, 29, "cream", 6)
    c.hline(18, 25, 30, "cream", 4)

    # Plump Quilted Olive/Teal-Green Sleeping Bag (`midori` / `green` baffles, x=17..25, y=31..41)
    for sy in range(31, 42):
        is_baffle_seam = (sy - 31) % 3 == 2
        for sx in range(17, 26):
            if sx == 17:
                c.p(sx, sy, "midori", 2)
            elif sx == 25:
                # Warm golden rim-light on right edge of sleeping bag from adjacent lantern!
                c.p(sx, sy, "yellow" if sy >= 33 else "midori", 3 if sy >= 33 else 4)
            elif is_baffle_seam:
                c.p(sx, sy, "midori", 2)
            elif sx in (19, 20):
                c.p(sx, sy, "midori", 5)
            else:
                c.p(sx, sy, "midori", 4)
    c.hline(18, 24, 41, "midori", 1)

    # === Inside Tent Prop 2: Glowing Yellow Emergency Lantern (x=27..30, y=31..39) ===
    # Wire bail handle & dark metal ventilator cap (y=31..33)
    c.hline(28, 29, 31, "steel", 4)
    c.hline(27, 30, 32, "kuro", 1)
    c.hline(27, 30, 33, "red", 3)
    # Radiant glowing lantern globe (`white[6]` core + `yellow[4..5]` warm halo, y=34..37)
    c.fill_rect(27, 34, 30, 37, "yellow", 5)
    c.fill_rect(28, 35, 29, 36, "white", 6)
    c.vline(27, 34, 37, "yellow", 4)
    c.vline(30, 34, 37, "orange", 4)
    # Red/orange battery base of emergency lantern (y=38..39)
    c.hline(27, 30, 38, "red", 4)
    c.hline(27, 30, 39, "red", 2)

    # --- 5. Exterior Relief Box & Slippers on Shelter Floor Mat Corner (x=5..13, y=39..44) ---
    # Small Korean relief supply box (`구호물품`, x=5..10, y=38..42)
    c.soft_box(5, 38, 10, 42, ramp="straw", fill_idx=4, hi_idx=5, sh_idx=2, contour_idx=0)
    c.hline(6, 9, 40, "red", 3)
    c.p(7, 40, "white", 6)
    # Pair of blue shelter slippers neatly placed outside entrance (x=11..14, y=42..43)
    c.hline(11, 12, 42, "blue", 4)
    c.p(11, 43, "white", 5)
    c.hline(13, 14, 43, "blue", 4)
    c.p(13, 44, "white", 5)

    return c


# ==============================================================================
# 5. oz-in-survivor-radio-map.png (4x2 = 64x32px)
# Survivor Situation-Room Folding Table (steel/wood 3/4 tabletop spread with
# red-circled Seoul quarantine map, military field radio transceiver with whip
# antenna, glowing emergency lantern yellow & walkie-talkies).
# ==============================================================================
def draw_survivor_radio_map(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(64, 32, pal)

    # --- 1. Grounded Contact Shadow Under Folding Table & Crates (y=29..31) ---
    c.fill_rect(4, 29, 59, 30, "kuro", 0)
    c.hline(3, 60, 30, "asphalt", 0)
    c.hline(5, 60, 31, "asphalt", 1)

    # --- 2. Under-Table Folding Steel Legs, Ammo Ration Case & Heavy Car Battery (y=20..29) ---
    # Recessed dark under-table shadow zone (x=7..56, y=20..23)
    c.fill_rect(7, 20, 56, 22, "kuro", 0)

    # Tubular Folding Steel Legs on Left (x=5..8) & Right (x=55..58), plus rear inner legs (x=10, 53)
    c.vline(10, 21, 27, "steel", 1)  # rear-left leg
    c.vline(53, 21, 27, "steel", 1)  # rear-right leg
    # Diagonal folding locking braces
    c.line(7, 25, 11, 21, "steel", 2)
    c.line(56, 25, 52, 21, "steel", 2)

    # Front-left tubular steel leg (x=5..7, y=20..29)
    c.vline(5, 20, 29, "steel", 4)
    c.vline(6, 20, 29, "steel", 2)
    c.vline(7, 20, 29, "kuro", 1)
    c.hline(5, 7, 29, "kuro", 1)  # rubber foot cap

    # Front-right tubular steel leg (x=56..58, y=20..29)
    c.vline(56, 20, 29, "steel", 4)
    c.vline(57, 20, 29, "steel", 2)
    c.vline(58, 20, 29, "kuro", 1)
    c.hline(56, 58, 29, "kuro", 1)

    # Under-Table Prop A: Olive-Drab Emergency Comms / Ammo Trunk (x=13..25, y=22..29)
    c.soft_box(13, 22, 25, 29, ramp="moss", fill_idx=2, hi_idx=4, sh_idx=1, contour_idx=0)
    c.hline(14, 24, 24, "moss", 1)
    c.p(16, 25, "steel", 5)  # metal latch left
    c.p(22, 25, "steel", 5)  # metal latch right
    c.hline(18, 20, 26, "yellow", 4)  # stenciled mark

    # Under-Table Prop B: Heavy 12V Lead-Acid Car Battery powering the field radio! (x=38..49, y=22..29)
    c.soft_box(38, 23, 49, 29, ramp="kuro", fill_idx=2, hi_idx=3, sh_idx=1, contour_idx=0)
    c.hline(39, 48, 23, "blue", 3)   # blue battery top cover typical of Korean Delkor/Rocket batteries!
    c.p(40, 22, "red", 4)            # positive (+) terminal clamp
    c.p(47, 22, "blue", 5)           # negative (-) terminal clamp
    c.fill_rect(41, 25, 46, 27, "white", 5)  # battery voltage label
    c.hline(42, 45, 26, "red", 3)
    # Red & dark power cables snaking up behind right side of table to the military radio!
    c.line(40, 22, 42, 20, "red", 3)
    c.line(47, 22, 46, 20, "kuro", 1)

    # --- 3. 3/4 Folding Wood-and-Steel Tabletop Plane (x=2..61, y=7..20) ---
    # Perspective trapezoid: rear x=5..58 at y=7 -> front x=2..61 at y=18, plus steel apron y=18..20
    c.hline(5, 58, 7, "steel", 1)
    for ty in range(8, 18):
        inset = 2 if ty <= 9 else (1 if ty <= 13 else 0)
        lx = 2 + inset
        rx = 61 - inset
        # Brushed aluminum perimeter bumper rim
        c.p(lx, ty, "steel", 2)
        c.p(lx + 1, ty, "steel", 4)
        c.p(rx - 1, ty, "steel", 3)
        c.p(rx, ty, "steel", 1)
        # Warm scarred plywood tabletop interior
        for tx in range(lx + 2, rx - 1):
            grain = (tx * 3 + ty * 5) % 13
            # Warm bounce light near emergency lantern (around x=52..57, y=10..17)
            dist_glow = abs(tx - 53) + abs(ty - 13)
            if dist_glow <= 5:
                c.p(tx, ty, "cedar", 6 if dist_glow <= 3 else 5)
            elif grain in (0, 1) and ty <= 13:
                c.p(tx, ty, "cedar", 5)
            elif grain == 7:
                c.p(tx, ty, "wood", 3)
            else:
                c.p(tx, ty, "wood", 5 if ty <= 11 else 4)

    # Front brushed-steel table rim & folding hinge apron (x=2..61, y=18..20)
    c.hline(2, 61, 18, "steel", 5)
    c.p(2, 18, "steel", 2)
    c.p(61, 18, "steel", 1)
    c.hline(2, 61, 19, "steel", 3)
    c.hline(3, 60, 20, "steel", 1)
    # Center folding table seam & chrome latch (x=31..32)
    c.vline(31, 8, 17, "wood", 3)
    c.fill_rect(31, 18, 32, 19, "white", 6)

    # --- 4. Unfolded Seoul Quarantine Map with Red-Circled Outbreak Zones (x=9..35, y=8..17) ---
    # Slight drop shadow under map paper edge
    c.hline(10, 36, 17, "wood", 2)
    c.vline(36, 9, 17, "wood", 2)
    # Cream/parchment city operations map sheet (x=9..35, y=8..16)
    for my in range(8, 17):
        for mx in range(9, 36):
            # Fold creases at x=18 and x=27
            if mx in (18, 27):
                c.p(mx, my, "cream", 3)
            elif my == 8 or mx == 9:
                c.p(mx, my, "cream", 6)
            elif (mx + my * 2) % 6 == 0:
                # Subtle urban block / district tint + green park blocks
                c.p(mx, my, "moss" if mx in (13, 14, 31, 32) else "cream", 4)
            else:
                c.p(mx, my, "cream", 5)

    # Iconic Winding Blue Han River (`한강`) snaking across the Seoul map!
    han_river_pts = [
        (10, 14), (11, 14), (12, 13), (13, 13), (14, 13), (15, 14), (16, 14),
        (17, 15), (18, 14), (19, 13), (20, 13), (21, 13), (22, 14), (23, 14),
        (24, 15), (25, 14), (26, 13), (27, 12), (28, 12), (29, 13), (30, 13),
        (31, 12), (32, 12), (33, 11), (34, 11),
    ]
    for rx, ry in han_river_pts:
        c.p(rx, ry, "blue", 4)
        if ry + 1 <= 16 and rx % 3 != 0:
            c.p(rx, ry + 1, "glass", 4)
    # Han River bridges (tiny grey/brown crossings)
    for bx in (14, 20, 27):
        c.vline(bx, 12, 15, "stone", 3)

    # **Red-Circled Quarantine / Zombie Outbreak Zones (`격리 구역`, red[3..4] rings!)**
    # Circle 1 (Northern ward / Gangbuk, center 15,10): 3x3 hollow red marker circle!
    c.stroke_rect(14, 9, 16, 11, "red", 3)
    c.p(15, 10, "yellow", 5)  # yellow pin head in center
    # Circle 2 (Central station shelter / Yongsan, center 23,11): 4x3 red circle!
    c.stroke_rect(22, 10, 25, 12, "red", 4)
    c.p(23, 11, "cream", 6)
    c.p(24, 11, "red", 2)
    # Circle 3 (South-bank bridgehead blockade, center 30,14): 3x3 red circle!
    c.stroke_rect(29, 13, 31, 15, "red", 3)
    c.p(30, 14, "orange", 5)

    # Pinned yellow sticky note at top-left corner of map + blue/red map weights
    c.fill_rect(10, 9, 11, 10, "yellow", 5)
    c.p(34, 9, "blue", 4)

    # --- 5. Left Tabletop Walkie-Talkie (x=4..8, y=11..16) ---
    c.vline(5, 9, 11, "kuro", 1)  # stubby rubberized antenna
    c.fill_rect(5, 12, 7, 16, "kuro", 2)
    c.vline(5, 12, 16, "kuro", 3)
    c.p(6, 13, "teal", 5)         # backlit mini LCD
    c.p(7, 12, "green", 5)        # active RX LED

    # --- 6. Military Field Radio Transceiver with Tall Whip Antenna (x=37..50, y=0..16) ---
    # Segmented metallic whip antenna rising cleanly to y=0! (x=48..49, y=0..6)
    c.p(49, 0, "orange", 5)       # high-vis orange antenna tip ball!
    c.vline(49, 1, 3, "steel", 6)
    c.vline(48, 3, 6, "steel", 5)
    c.fill_rect(47, 6, 49, 7, "kuro", 1)  # spring antenna base mount

    # Chunky 3/4 Military Transceiver Chassis (`moss` olive-drab top + dark gunmetal instrument face, x=37..49, y=6..16)
    # 3/4 Top housing (x=38..49, y=6..9)
    c.hline(38, 48, 6, "moss", 0)
    c.fill_rect(38, 7, 48, 9, "moss", 3)
    c.hline(38, 47, 7, "moss", 4)
    c.vline(49, 7, 15, "moss", 1)
    # Protective steel side carry handles on left & right of radio
    c.vline(37, 8, 15, "steel", 4)
    c.vline(50, 8, 15, "steel", 2)

    # Recessed Front Radio Instrument Panel (x=38..48, y=10..15)
    c.fill_rect(38, 10, 48, 15, "kuro", 1)
    c.hline(38, 48, 10, "steel", 3)
    c.hline(38, 48, 16, "kuro", 0)
    # Illuminated green frequency dial window (x=39..43, y=11..13)
    c.fill_rect(39, 11, 43, 13, "green", 2)
    c.hline(40, 42, 12, "green", 5)
    c.p(41, 11, "white", 6)  # tuning needle
    # Rotary tuning knobs & red/amber TX status LEDs (x=45..47, y=11..14)
    c.fill_rect(45, 11, 46, 12, "steel", 5)
    c.p(47, 11, "red", 5)
    c.p(47, 13, "yellow", 5)
    c.hline(39, 43, 14, "steel", 4)  # speaker louver bar

    # Coiled black handset cord & military H-250 handset resting at x=35..39, y=15..17
    c.p(38, 15, "kuro", 0)
    c.p(37, 16, "kuro", 2)
    c.hline(35, 37, 17, "kuro", 1)
    c.p(35, 16, "steel", 4)

    # --- 7. Glowing Emergency Lantern (`yellow`) & Second Walkie-Talkie on Right (x=51..60, y=6..17) ---
    # Glowing Emergency Lantern (x=51..55, y=6..15)
    c.hline(52, 54, 6, "steel", 5)   # wire carry bail
    c.hline(51, 55, 7, "kuro", 1)    # ventilator cap
    c.hline(51, 55, 8, "red", 4)
    # Bright glowing yellow/white lantern cylinder (x=51..55, y=9..13)
    c.fill_rect(51, 9, 55, 13, "yellow", 5)
    c.fill_rect(52, 10, 54, 12, "white", 6)
    c.vline(51, 9, 13, "yellow", 4)
    c.vline(55, 9, 13, "orange", 4)
    # Lantern base (y=14..15)
    c.hline(51, 55, 14, "red", 4)
    c.hline(51, 55, 15, "red", 2)

    # Right-side Dual Walkie-Talkie Charging Dock (x=56..60, y=10..17)
    c.vline(57, 9, 11, "kuro", 1)    # antenna 1
    c.vline(59, 10, 12, "kuro", 0)   # antenna 2
    c.fill_rect(56, 12, 59, 15, "kuro", 2)
    c.p(57, 13, "orange", 5)         # charging indicator LED
    c.p(59, 13, "green", 5)          # charged indicator LED
    c.fill_rect(56, 15, 60, 17, "kuro", 1)
    c.hline(56, 59, 15, "steel", 3)

    return c


# ==============================================================================
# 6. oz-in-supply-water-stack.png (3x2 = 48x32px)
# Stockpiled Korean Emergency Rations (생수 묶음 shrink-wrapped 2L blue PET
# water bottle packs blue/glass/white + stacked red Korean cup-ramen cardboard
# boxes red/straw on pallet).
# ==============================================================================
def draw_supply_water_stack(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(48, 32, pal)

    # --- 1. Grounded Contact Shadow & 3/4 Slatted Wooden Ration Pallet (x=2..45, y=23..31) ---
    c.fill_rect(4, 29, 45, 30, "kuro", 0)
    c.hline(3, 46, 30, "asphalt", 0)
    c.hline(5, 46, 31, "asphalt", 1)

    # Visible 3/4 Wooden Pallet Deck Boards (x=2..45, y=23..26)
    c.hline(3, 44, 23, "wood", 2)
    c.wood_plank_plane(3, 24, 44, 25, ramp="straw", base_idx=4, hi_idx=5, dark_idx=2, plank_h=2, seed=9)
    c.vline(2, 24, 26, "wood", 2)
    c.vline(45, 24, 26, "wood", 1)
    # Front deck-board thickness edge (y=26)
    c.hline(2, 45, 26, "cedar", 4)
    c.hline(30, 45, 26, "cedar", 3)

    # Pallet Stringer Blocks + Dark Forklift Entry Tunnels (y=27..29 — unmistakable wooden pallet!)
    c.hline(3, 44, 29, "wood", 2)  # bottom runner board
    # Dark forklift entry pockets (left tunnel x=9..19, right tunnel x=28..38)
    c.fill_rect(9, 27, 19, 28, "kuro", 0)
    c.fill_rect(28, 27, 38, 28, "kuro", 0)
    # Three solid pine stringer blocks (left x=3..8, center x=20..27, right x=39..44)
    for bx0, bx1 in ((3, 8), (20, 27), (39, 44)):
        c.fill_rect(bx0, 27, bx1, 29, "cedar", 3)
        c.hline(bx0, bx1 - 1, 27, "cedar", 4)
        c.vline(bx0, 27, 29, "wood", 2)
        c.vline(bx1, 27, 29, "wood", 1)

    # Helper: Sculpt one Korean 6-pack Shrink-Wrapped 2L Blue PET Water Bundle (`생수 2L×6 묶음`)!
    # Renders 3 visible front bottles + 3 rear-row 3/4 bottle caps peeking behind, wrapped in shiny plastic!
    def draw_water_6pack(px0: int, py0: int, cap_ramp: str = "blue") -> None:
        # Dimensions: 15px wide (3 bottles x 5px) x 11px tall (py0..py0+10)
        # Rear row of 3 bottle caps & clear shrink-wrap top plane peeking in 3/4 view (py0..py0+2)
        c.fill_rect(px0 + 1, py0 + 1, px0 + 13, py0 + 2, "glass", 4)
        for bi in range(3):
            bx = px0 + 1 + bi * 5
            # Rear bottle cap (offset +1px x, py0)
            c.hline(bx + 1, bx + 2, py0, cap_ramp, 4)
            c.p(bx + 1, py0, cap_ramp, 5)

        # Front row of 3 sculpted 2L PET bottles (py0+1 .. py0+10)
        for bi in range(3):
            bx = px0 + bi * 5  # each bottle spans bx..bx+4
            # Crisp 2L PET screw cap (bx+1..bx+3, py0+1)
            c.hline(bx + 1, bx + 3, py0 + 1, cap_ramp, 4)
            c.p(bx + 1, py0 + 1, cap_ramp, 5)
            c.p(bx + 3, py0 + 1, cap_ramp, 2)

            # Rounded translucent blue/aqua PET bottle shoulder & ribbed body (py0+2 .. py0+10)
            for ry in range(2, 11):
                y = py0 + ry
                if ry == 2:
                    # Tapered neck/shoulder wrapped in taut clear plastic film
                    c.p(bx, y, "glass", 3)
                    c.p(bx + 1, y, "glass", 6)
                    c.p(bx + 2, y, "glass", 5)
                    c.p(bx + 3, y, "blue", 3)
                    c.p(bx + 4, y, "blue", 2)
                else:
                    # Full 5px bottle width with soft rounded vertical clefts between bottles
                    c.p(bx, y, "blue", 2 if ry < 10 else 1)
                    c.p(bx + 1, y, "glass", 5 if ry in (3, 4, 8) else 4)
                    c.p(bx + 2, y, "glass", 4 if ry < 8 else 3)
                    c.p(bx + 3, y, "blue", 3)
                    c.p(bx + 4, y, "blue", 1)

            # Specular water refraction highlight on each bottle shoulder
            c.p(bx + 1, py0 + 3, "white", 6)

        # Taut Shrink-Wrap Plastic Film & Korean Mineral-Water Brand Band across the 6-pack!
        # White & sky-blue shrink-wrap belly band (py0+6 .. py0+7)
        c.hline(px0 + 1, px0 + 13, py0 + 6, "white", 6)
        c.hline(px0 + 1, px0 + 13, py0 + 7, "blue", 4)
        # Iconic Korean mineral water red/blue mountain logo dots on each bottle label!
        for bi in range(3):
            lx = px0 + 2 + bi * 5
            c.p(lx, py0 + 6, "red", 4)
            c.p(lx - 1, py0 + 7, "white", 6)

        # Crisp diagonal shrink-wrap plastic film sheen & outer contour edge
        c.vline(px0, py0 + 3, py0 + 9, "blue", 2)
        c.vline(px0 + 14, py0 + 3, py0 + 9, "blue", 1)
        c.hline(px0 + 1, px0 + 13, py0 + 10, "blue", 1)
        c.p(px0 + 3, py0 + 4, "white", 6)
        c.p(px0 + 4, py0 + 5, "glass", 6)
        c.p(px0 + 9, py0 + 4, "glass", 6)

    # --- 2. Left Stockpile: Stacked Shrink-Wrapped 2L Blue PET Water Packs (x=4..22, y=4..25) ---
    # Rear-right offset lower 6-pack peeking in 3/4 depth (x=8..22, y=12..22)
    draw_water_6pack(8, 12, cap_ramp="blue")
    # Front-left lower 6-pack resting squarely on wooden pallet (x=4..18, y=14..24)
    draw_water_6pack(4, 14, cap_ramp="blue")
    # Upper stacked 6-pack on top in matching crisp blue PET caps (x=6..20, y=4..14)
    draw_water_6pack(6, 4, cap_ramp="blue")

    # Helper: Sculpt a 3/4 Corrugated Red-and-Kraft Korean Cup-Ramen Carton (`컵라면 박스`, red/straw)!
    def draw_ramen_box(bx0: int, by0: int, bx1: int, by1: int, top_h: int = 4, accent_yellow: bool = True) -> None:
        # 1. 3/4 Top Corrugated Kraft Flaps (by0 .. by0 + top_h)
        c.hline(bx0 + 2, bx1 - 1, by0, "wood", 2)
        for ty in range(by0 + 1, by0 + top_h):
            inset = 1 if ty == by0 + 1 else 0
            lx = bx0 + inset
            rx = bx1 - inset
            c.p(lx, ty, "wood", 2)
            c.p(rx, ty, "wood", 1)
            for tx in range(lx + 1, rx):
                c.p(tx, ty, "straw", 5 if ty == by0 + 1 else 4)
        # Clear/tan packing tape strip sealing center of top flaps!
        mid_y = by0 + max(1, top_h // 2)
        c.hline(bx0 + 2, bx1 - 2, mid_y, "cream", 6)
        # Front fold crease separating top plane from front printed face
        f_y0 = by0 + top_h
        c.hline(bx0, bx1, f_y0, "straw", 5)
        c.p(bx0, f_y0, "wood", 2)
        c.p(bx1, f_y0, "wood", 1)

        # 2. Front Printed Red & Kraft Korean Cup-Ramen Carton Face (f_y0+1 .. by1)
        c.fill_rect(bx0, f_y0 + 1, bx1, by1, "red", 3)
        c.vline(bx0, f_y0 + 1, by1, "red", 1)
        # 2px 3/4 Right Side Wall of Carton (bx1-2 .. bx1) in shaded kraft/red
        c.fill_rect(bx1 - 2, f_y0 + 1, bx1 - 1, by1 - 1, "straw", 3)
        c.fill_rect(bx1 - 2, f_y0 + 2, bx1 - 1, by1 - 2, "red", 2)
        c.vline(bx1, f_y0 + 1, by1, "wood", 1)
        c.hline(bx0, bx1, by1, "wood", 1)

        # Kraft corrugated top & bottom trim bands on front face
        c.hline(bx0 + 1, bx1 - 3, by1 - 1, "straw", 3)
        # Bright crimson highlight along upper red band
        c.hline(bx0 + 1, bx1 - 3, f_y0 + 1, "red", 4)

        # Crisp White/Yellow Korean Ramen Brand Cartouche + Dark-Circle Kanji/Hangul Seal (`신`/`육개장` motif!)
        label_y = (f_y0 + 1 + by1 - 1) // 2
        c.fill_rect(bx0 + 2, label_y - 1, bx0 + 5, label_y + 1, "kuro", 1)  # iconic black/red octagon badge!
        c.p(bx0 + 3, label_y, "white", 6)
        c.p(bx0 + 4, label_y, "red", 5)
        # Bold white/yellow Korean product banner beside emblem
        c.hline(bx0 + 7, bx1 - 5, label_y - 1, "white", 6)
        if accent_yellow:
            c.hline(bx0 + 7, bx1 - 6, label_y, "yellow", 5)
        else:
            c.hline(bx0 + 7, bx1 - 6, label_y, "cream", 5)

    # --- 3. Right Stockpile: Two Stacked Red Korean Cup-Ramen Cardboard Boxes (x=22..45, y=4..25) ---
    # Lower Large Ramen Carton sitting on wooden pallet (x=22..44, y=13..24)
    draw_ramen_box(22, 13, 44, 24, top_h=3, accent_yellow=True)

    # Upper Stacked Ramen Carton slightly inset at 3/4 angle (x=24..42, y=4..14)
    c.hline(24, 42, 15, "red", 1)  # subtle overlap shadow onto lower box top
    draw_ramen_box(24, 4, 42, 14, top_h=4, accent_yellow=False)

    # --- 4. Individual Red Cup-Ramen Bowls Perched on Top & Front Pallet Corner! ---
    # Two iconic tapered red-and-white Korean paper cup-ramen bowls (`컵라면 용기`, x=35..42, y=1..6) on upper box!
    for cx in (35, 39):
        # Foil lid & crisp defined lip rim (y=1..2)
        c.p(cx, 1, "red", 2)
        c.p(cx + 1, 1, "cream", 6)    # foil lid highlight
        c.p(cx + 2, 1, "red", 4)      # foil lid logo dot
        c.p(cx + 3, 1, "red", 2)
        # Tapered cup body (y=2..5)
        c.hline(cx, cx + 3, 2, "red", 4)
        c.hline(cx, cx + 3, 3, "red", 3)
        c.p(cx + 1, 3, "white", 6)    # bold white cup band
        c.p(cx + 2, 3, "yellow", 5)
        c.hline(cx + 1, cx + 2, 4, "white", 5)
        c.hline(cx + 1, cx + 2, 5, "straw", 3)  # shadow on box top

    # Front-Right Pallet Corner Ration Extras: 4-Pack Butane Fuel Canisters (`부탄가스`, x=37..44, y=19..25)
    c.soft_box(37, 19, 44, 25, ramp="yellow", fill_idx=4, hi_idx=5, sh_idx=2, contour_idx=0)
    c.hline(38, 43, 21, "red", 4)
    c.hline(38, 43, 22, "white", 6)
    # Red safety caps of two visible butane canisters peeking at top of shrink-pack
    c.p(39, 18, "red", 4)
    c.p(42, 18, "red", 4)

    return c


# ==============================================================================
# Batch Entry Point
# ==============================================================================
SPRITE_BUILDERS = [
    ("oz-in-broken-med-cabinet.png", draw_broken_med_cabinet),
    ("oz-in-gurney-iv-stand.png", draw_gurney_iv_stand),
    ("oz-in-morgue-coolers.png", draw_morgue_coolers),
    ("oz-in-shelter-pop-tent.png", draw_shelter_pop_tent),
    ("oz-in-survivor-radio-map.png", draw_survivor_radio_map),
    ("oz-in-supply-water-stack.png", draw_supply_water_stack),
]


def generate_all(out_dir: Path, palette_path: Path = DEFAULT_PALETTE) -> list[Path]:
    pal = PaletteBank(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, builder in SPRITE_BUILDERS:
        canvas = builder(pal)
        dest = out_dir / filename
        canvas.save(dest)
        written.append(dest)
        print(f"Wrote {dest} ({canvas.w}x{canvas.h})")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate G26 Occult-Zombie Haunted Ward & Metro Shelter Interiors B (6 sprites)"
    )
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    args = parser.parse_args()
    generate_all(args.out_dir, args.palette)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
