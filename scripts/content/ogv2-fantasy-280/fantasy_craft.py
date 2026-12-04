#!/usr/bin/env python3
"""Shared Carbon Medium 1-Pass 3/4 Pixel-Art Craftsmanship Toolkit for `fantasy-ogv2-280`.

Guarantees on every generated sprite:
  - 16px-grid multiple dimensions `(w * 16, h * 16)`.
  - 100% palette lock (`palette_violations == 0`), binary alpha (`0` or `255`, `alpha_violations == 0`),
    and ZERO pure black `#000000` (`pure_black == 0`).
  - Authentic 3/4 top-down RPG perspective: visible lit top planes (25-45% depth), textured front faces,
    material-native dark contours (`wood[0]`, `stone[0]`, `steel[0]`, `kuro[0]`, `ink[0]`), and grounded
    2-tone opaque contact shadow at bottom-right.
  - Strict metadata validation: Korean-only names/descriptions (zero `[A-Za-z]{2,}`), `len(desc) <= 58`,
    and zero collision with `ask.json` story-object trigger words.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SUBREPO = ROOT / "harness" / "object-gen-v2"
if str(SUBREPO) not in sys.path:
    sys.path.insert(0, str(SUBREPO))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)
T = 16

ASCII_WORD_RE = re.compile(r"[A-Za-z]{2,}")

# Reserved story-object trigger words from tiledata/**/ask.json that must NEVER appear in new kit names/tags
FORBIDDEN_WORDS: dict[str, tuple[str, ...]] = {
    "atlas_biome_interior": (
        "족쇄", "벽 사슬", "감방 소품", "짚 침상", "감옥 침상", "철창", "감옥 철창",
        "감옥 철창 문", "철창 문", "기록부", "기록장", "장부", "관측 작업대", "열쇠", "쪽지",
        "선장",  # keep searchParts("선장") <= 12 in editorToolsSuite11
    ),
    "desert_east": (
        "봉인 제단", "제단", "봉인", "화단", "샘", "물이 솟는 돌 샘", "기록부", "장부", "쪽지",
        "두루마리", "표식", "돌무더기", "빛나는 파편", "샘의 심장", "비문 돌", "비문",
        "통", "나무 통", "술통", "게시판", "알림판", "레버", "바닥 레버",
        "지하 입구", "내려가는 계단", "방문", "나무 문", "세이브 수정", "세이브",
    ),
    "pirate_isles": (
        "보물 지도", "쪽지", "항해일지", "항해 일지", "기록부",
    ),
    "sky_island": (
        "봉인 제단", "봉인", "제단",
    ),
    "prehistoric": (
        "표식", "뼈 표식", "샘",
    ),
    "snow_north": (),
}


def load_ramps(palette_name: str = "fable-city.json") -> tuple[dict[str, list[Color]], set[tuple[int, int, int]], Path]:
    pal_path = SUBREPO / "palettes" / palette_name
    raw = json.loads(pal_path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }
    allowed = load_palette(pal_path)
    return ramps, allowed, pal_path


def h2d(x: int, y: int, seed: int = 17) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """1x pixel-art canvas with 3/4 geometry & material primitives."""

    def __init__(self, w_tiles: int, h_tiles: int, ramps: dict[str, list[Color]]) -> None:
        self.wt = w_tiles
        self.ht = h_tiles
        self.w = w_tiles * T
        self.h = h_tiles * T
        self.R = ramps
        self.im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set_px(self, x: int, y: int, col: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get_px(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def fill_rect(self, x0: int, y0: int, w: int, h: int, col: Color) -> None:
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if 0 <= y < self.h:
            xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if 0 <= x < self.w:
            ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
            for y in range(max(0, ya), min(self.h - 1, yb) + 1):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            for oy in range(-(thick // 2), (thick + 1) // 2):
                for ox in range(-(thick // 2), (thick + 1) // 2):
                    self.set_px(cx + ox, cy + oy, col)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[x, y] = col

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        steps = max(24, int(max(rx, ry) * 8))
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.set_px(x, y, col)

    def fill_poly(self, pts: list[tuple[float, float]], col: Color) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px[x, y] = col

    def ground_shadow(self, cx: float, cy: float, rx: float, ry: float, ramp: str = "pavement") -> None:
        """2-tone opaque grounded contact shadow shifted slightly down-right (top-left light)."""
        self.fill_ellipse(cx + 1.5, cy + 1.0, rx, ry, self.c(ramp, 1))
        self.fill_ellipse(cx + 0.5, cy, max(1.0, rx - 2.0), max(1.0, ry - 1.0), self.c(ramp, 0))

    def rect_shadow(self, x0: int, y0: int, w: int, h: int, ramp: str = "pavement") -> None:
        """Rounded rectangular grounded contact shadow."""
        self.fill_rect(x0 + 1, y0 + 1, w, h, self.c(ramp, 1))
        self.fill_rect(x0 + 2, y0 + 2, max(1, w - 2), max(1, h - 2), self.c(ramp, 0))
        self.set_px(x0 + 1, y0 + 1, TRANSPARENT)
        self.set_px(x0 + w, y0 + h, TRANSPARENT)

    def box34(
        self,
        x0: int,
        y0: int,
        w: int,
        top_h: int,
        front_h: int,
        ramp: str,
        *,
        seed: int = 7,
        grain: str = "wood",
        bevel: bool = True,
    ) -> None:
        """Authentic 3/4 rectangular volume with lit top plane, front face, native dark contour, and grain."""
        c0 = self.c(ramp, 0)
        c1 = self.c(ramp, 1)
        c2 = self.c(ramp, 2)
        c3 = self.c(ramp, 3)
        c4 = self.c(ramp, 4)
        c5 = self.c(ramp, 5)
        c6 = self.c(ramp, 6)

        # Top plane (y0 .. y0 + top_h - 1)
        for y in range(y0, y0 + top_h):
            for x in range(x0, x0 + w):
                on_border = (x == x0 or x == x0 + w - 1 or y == y0)
                if on_border:
                    self.set_px(x, y, c1 if y == y0 and x < x0 + w - 1 else c0)
                else:
                    n = h2d(x, y, seed) % 11
                    col = c5 if (y <= y0 + 2 or x <= x0 + 2) else c4
                    if grain == "wood" and (y - y0) % 3 == 1 and n < 4:
                        col = c3
                    elif grain == "stone" and ((x + (y // 3) * 4) % 7 == 0 or (y - y0) % 4 == 0):
                        col = c3
                    elif n == 0 and y < y0 + top_h - 1:
                        col = c6
                    self.set_px(x, y, col)

        # Lip highlight between top plane and front face
        lip_y = y0 + top_h
        if bevel and top_h >= 2:
            self.hline(x0 + 1, x0 + w - 2, lip_y - 1, c6 if grain != "dark" else c5)

        # Front vertical face (lip_y .. lip_y + front_h - 1)
        for y in range(lip_y, lip_y + front_h):
            ry = y - lip_y
            for x in range(x0, x0 + w):
                if x == x0 or x == x0 + w - 1 or y == lip_y + front_h - 1:
                    self.set_px(x, y, c0)
                elif ry == 0:
                    self.set_px(x, y, c1)
                else:
                    # Top-left directional shading across front face
                    right_shade = 1 if x >= x0 + (w * 3) // 4 else 0
                    bot_shade = 1 if ry >= (front_h * 2) // 3 else 0
                    idx = max(1, 3 - right_shade - bot_shade)
                    n = h2d(x, y, seed + 31) % 13
                    if grain == "wood":
                        if (x - x0) % 5 == 0:
                            idx = max(1, idx - 1)
                        elif n == 0:
                            idx = min(4, idx + 1)
                    elif grain == "stone":
                        row_idx = ry // 4
                        mortar_x = (x - x0 + (row_idx % 2) * 3) % 6 == 0
                        if ry % 4 == 0 or mortar_x:
                            idx = max(1, idx - 1)
                        elif n < 2:
                            idx = min(5, idx + 1)
                    elif grain == "metal":
                        # Diagonal specular sheen
                        d = (x - x0) + ry
                        if d % 9 in (2, 3):
                            idx = min(6, idx + 2)
                        elif d % 9 == 4:
                            idx = min(5, idx + 1)
                    self.set_px(x, y, self.c(ramp, idx))

    def cylinder34(
        self,
        cx: int,
        y_top: int,
        rx: int,
        ry_top: int,
        body_h: int,
        ramp: str,
        *,
        rim_ramp: str | None = None,
        liquid_ramp: str | None = None,
        seed: int = 19,
    ) -> None:
        """3/4 cylindrical barrel / pot / pillar / basin with elliptical top & shaded vertical body."""
        rr = rim_ramp or ramp
        # Body first
        for dy in range(body_h):
            y = y_top + dy
            curve = int(round(ry_top * math.sqrt(max(0.0, 1.0))))
            for dx in range(-rx, rx + 1):
                x = cx + dx
                # Bottom curvature
                bot_drop = int(round(ry_top * math.sqrt(max(0.0, 1.0 - (dx / max(1, rx)) ** 2))))
                for ey in range(y, y + bot_drop + 1 if dy == body_h - 1 else y + 1):
                    if abs(dx) == rx or (dy == body_h - 1 and ey == y + bot_drop):
                        self.set_px(x, ey, self.c(ramp, 0))
                    else:
                        u = dx / max(1.0, float(rx))  # -1 (left lit) .. +1 (right shaded)
                        if u < -0.55:
                            idx = 3
                        elif u < -0.1:
                            idx = 5
                        elif u < 0.25:
                            idx = 4
                        elif u < 0.65:
                            idx = 2
                        else:
                            idx = 1
                        if (h2d(x, ey, seed) % 9 == 0) and 1 < idx < 5:
                            idx += 1 if u < 0 else -1
                        self.set_px(x, ey, self.c(ramp, idx))

        # Elliptical top plane
        self.fill_ellipse(cx, y_top, rx, ry_top, self.c(rr, 0))
        self.fill_ellipse(cx, y_top, max(1, rx - 1), max(1, ry_top - 1), self.c(rr, 5))
        if liquid_ramp:
            self.fill_ellipse(cx, y_top, max(1, rx - 2), max(1, ry_top - 2), self.c(liquid_ramp, 3))
            self.fill_ellipse(cx - max(1, rx // 4), y_top - 0.5, max(1, rx // 2), max(1, ry_top - 2.5), self.c(liquid_ramp, 5))
        else:
            self.fill_ellipse(cx - 1, y_top - 0.5, max(1, rx - 3), max(1, ry_top - 2), self.c(rr, 4))

    def crystal_spire(
        self,
        cx: int,
        y_base: int,
        half_w: int,
        height: int,
        ramp: str,
        *,
        tilt: int = 0,
    ) -> None:
        """Faceted 3/4 crystal / gem spire with lit left facet, mid center, shaded right facet & specular glint."""
        tip_x = cx + tilt
        tip_y = y_base - height
        left_pts = [(tip_x, tip_y), (cx - half_w, y_base - height // 4), (cx, y_base), (cx + tilt // 2, y_base - height // 2)]
        right_pts = [(tip_x, tip_y), (cx + half_w, y_base - height // 4), (cx, y_base), (cx + tilt // 2, y_base - height // 2)]
        self.fill_poly(left_pts, self.c(ramp, 4))
        self.fill_poly(right_pts, self.c(ramp, 2))
        self.line(tip_x, tip_y, cx - half_w, y_base - height // 4, self.c(ramp, 0))
        self.line(cx - half_w, y_base - height // 4, cx, y_base, self.c(ramp, 0))
        self.line(tip_x, tip_y, cx + half_w, y_base - height // 4, self.c(ramp, 0))
        self.line(cx + half_w, y_base - height // 4, cx, y_base, self.c(ramp, 0))
        self.line(tip_x, tip_y + 1, cx, y_base - 1, self.c(ramp, 5))
        self.set_px(tip_x, tip_y + 2, self.c(ramp, 6 if len(self.R[ramp]) > 6 else 5))

    def flame(self, cx: int, y_base: int, h: int, outer_ramp: str = "orange", core_ramp: str = "yellow") -> None:
        """Crisp pixel-art flickering flame tongue."""
        w = max(2, h // 2)
        self.fill_ellipse(cx, y_base - h // 3, w, max(2, h // 2), self.c(outer_ramp, 3))
        self.fill_poly([(cx, y_base - h), (cx - w, y_base - h // 4), (cx + w, y_base - h // 4)], self.c(outer_ramp, 4))
        self.fill_ellipse(cx, y_base - h // 3, max(1, w - 1), max(1, h // 3), self.c(core_ramp, 4))
        self.set_px(cx, y_base - h // 2, self.c(core_ramp, 5))

    def outline_silhouette(self, dark_col: Color) -> None:
        """Softens any exposed raw silhouette pixels that lack a dark material contour."""
        to_set: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[x, y][3] == 0:
                    continue
                # Check if on outer boundary
                edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < self.w and 0 <= ny < self.h) or self.px[nx, ny][3] == 0:
                        edge = True
                        break
                if edge:
                    r, g, b, _ = self.px[x, y]
                    # Only darken overly bright boundary pixels at bottom/right
                    if (r + g + b) > 540 and (y == self.h - 1 or x == self.w - 1):
                        to_set.append((x, y))
        for x, y in to_set:
            self.px[x, y] = dark_col


def save_and_verify(
    cv: Canvas,
    out_dir: Path,
    piece_id: str,
    allowed_rgb: set[tuple[int, int, int]],
    *,
    min_colors: int = 7,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{piece_id}.png"
    cv.im.save(out_path)
    rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
    if not rep.ok:
        raise RuntimeError(f"[VERIFY FAIL] {piece_id}: {rep.errors}")
    if rep.unique_colors < min_colors:
        raise RuntimeError(f"[LOW DETAIL] {piece_id}: only {rep.unique_colors} colors (< {min_colors})")
    # Check non-empty transparency unless flat decal
    arr_a = cv.im.getchannel("A")
    bbox = arr_a.getbbox()
    if bbox is None:
        raise RuntimeError(f"[EMPTY SPRITE] {piece_id}")
    return {
        "id": piece_id,
        "width": rep.width,
        "height": rep.height,
        "colors": rep.unique_colors,
        "sha": rep.pixel_sha256[:12],
    }


def validate_worker_meta(items: list[dict], expected_count: int, tileset_id: str) -> None:
    if len(items) != expected_count:
        raise RuntimeError(f"Expected {expected_count} items, got {len(items)}")
    forb = FORBIDDEN_WORDS.get(tileset_id, ())
    seen_ids: set[str] = set()
    seen_names: set[str] = set()
    for it in items:
        pid = it["id"]
        ko = it["name"]
        desc = it["desc"]
        tags = it.get("tags") or []
        if pid in seen_ids:
            raise RuntimeError(f"Duplicate id: {pid}")
        if ko in seen_names:
            raise RuntimeError(f"Duplicate name: {ko}")
        seen_ids.add(pid)
        seen_names.add(ko)
        if ASCII_WORD_RE.search(ko):
            raise RuntimeError(f"ASCII word in Korean name '{ko}' ({pid})")
        if ASCII_WORD_RE.search(desc):
            raise RuntimeError(f"ASCII word in Korean desc '{desc}' ({pid})")
        if len(desc) > 58:
            raise RuntimeError(f"desc too long ({len(desc)} > 58) for {pid}: '{desc}'")
        if not tags:
            raise RuntimeError(f"Empty tags on {pid}")
        hay = " ".join([ko, desc, *tags])
        for fw in forb:
            if fw in hay:
                raise RuntimeError(f"Forbidden ask.json word '{fw}' found in {pid} ({tileset_id}): {hay}")
