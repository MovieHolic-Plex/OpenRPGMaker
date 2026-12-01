#!/usr/bin/env python3
"""Shared Carbon Medium 1-Pass helper for Wave 1+2 object-gen-v2 workers (w01..w20).

Loads `harness/object-gen-v2/palettes/fable-city.json` strictly:
- Every opaque pixel is guaranteed in `fable-city.json` (`palette_violations == 0`)
- Binary alpha `0` or `255` (`alpha_violations == 0`)
- Pure black `#000000` is impossible (`pure_black == 0`)
- Provides `verify_and_publish(...)` so each worker verifies in an isolated staging dir
  (`wXX_ground` with `--max-oklab-dl 20.0 --max-adj-dl 3.2`, `wXX_objs` with standard `verify`)
  before publishing into `tiledata/<theme>/ogv2-f180p1/pieces/` + `meta_wXX.json`.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Iterable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
REF_DIR = ROOT / "harness" / "object-gen-v2" / "references"

_RAW = json.loads(PAL_PATH.read_text(encoding="utf-8"))["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black forbidden"
    return (r, g, b, 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_rgba(c) for c in cols] for name, cols in _RAW.items()
}
ALLOWED_RGB: list[tuple[int, int, int]] = sorted(
    {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}
)
ALLOWED_SET = set(ALLOWED_RGB)
TRANSPARENT = (0, 0, 0, 0)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """16px-grid RGBA pixel canvas strictly locked to `fable-city.json`."""

    def __init__(self, w_tiles: int, h_tiles: int, bg: tuple[int, int, int, int] = TRANSPARENT) -> None:
        self.wt = w_tiles
        self.ht = h_tiles
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.im = Image.new("RGBA", (self.w, self.h), bg)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Inclusive-exclusive `[x0, x1) x [y0, y1)` fill."""
        xa, xb = max(0, x0), min(self.w, x1)
        ya, yb = max(0, y0), min(self.h, y1)
        for y in range(ya, yb):
            for x in range(xa, xb):
                self.px_access[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y + 1, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x + 1, y1, col)

    def outline_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
        hi: tuple[int, int, int, int] | None = None,
        sh: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1 - 1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1 - 1, y0, y1, border)
        if hi and x1 - x0 > 2 and y1 - y0 > 2:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi)
        if sh and x1 - x0 > 2 and y1 - y0 > 2:
            self.hline(x0 + 1, x1 - 1, y1 - 2, sh)

    def drop_shadow(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        """Opaque ground contact shadow along bottom/right edge (only where currently transparent)."""
        sc = col or c("asphalt", 0)
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                if self.px_access[x, y][3] == 0:
                    self.px_access[x, y] = sc

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px_access[x, y] = col

    def brick_course(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str = "brick",
        base_i: int = 3,
        mortar_i: int = 1,
        hi_i: int = 4,
        row_h: int = 4,
        brick_w: int = 8,
    ) -> None:
        for y in range(y0, y1):
            ry = (y - y0) % row_h
            row_idx = (y - y0) // row_h
            offset = (brick_w // 2) if (row_idx % 2 == 1) else 0
            for x in range(x0, x1):
                if ry == row_h - 1 or ((x - x0 + offset) % brick_w == 0):
                    self.px(x, y, c(ramp, mortar_i))
                elif ry == 0 and ((x + row_idx * 3) % 5 != 0):
                    self.px(x, y, c(ramp, hi_i))
                else:
                    v = base_i - 1 if ((x // brick_w + row_idx) % 4 == 0) else base_i
                    self.px(x, y, c(ramp, v))

    def roof_shingles(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str = "kawara",
        dark_i: int = 1,
        mid_i: int = 3,
        light_i: int = 5,
        step_y: int = 4,
        step_x: int = 6,
    ) -> None:
        for y in range(y0, y1):
            ry = (y - y0) % step_y
            row_idx = (y - y0) // step_y
            off = (step_x // 2) if (row_idx % 2) else 0
            for x in range(x0, x1):
                rx = (x - x0 + off) % step_x
                if ry == step_y - 1:
                    self.px(x, y, c(ramp, dark_i))
                elif rx == 0:
                    self.px(x, y, c(ramp, dark_i + 1))
                elif ry == 0:
                    self.px(x, y, c(ramp, light_i if (y - y0) < (y1 - y0) // 2 else mid_i + 1))
                else:
                    self.px(x, y, c(ramp, mid_i))

    def foliage_mound(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        ramp: str = "foliage",
        seed: int = 7,
    ) -> None:
        """Clustered 2-5px leaf pockets (never smooth radial gradient), top-left lit."""
        self.ellipse_fill(cx, cy + 1, rx, ry, c(ramp, 1))
        clusters = [
            (-rx * 0.45, -ry * 0.35, rx * 0.52, ry * 0.50, 5),
            (rx * 0.25, -ry * 0.38, rx * 0.48, ry * 0.46, 4),
            (-rx * 0.50, ry * 0.15, rx * 0.46, ry * 0.44, 3),
            (0.0, -ry * 0.10, rx * 0.55, ry * 0.50, 4),
            (rx * 0.38, ry * 0.18, rx * 0.45, ry * 0.42, 2),
            (0.0, ry * 0.34, rx * 0.52, ry * 0.36, 2),
        ]
        for dx, dy, crx, cry, ci in clusters:
            self.ellipse_fill(cx + dx, cy + dy, max(2, crx), max(2, cry), c(ramp, ci))
        # Crisp 2x2 leaf highlights on upper-left crown & deep crevices on lower-right
        for k in range(8):
            hx = int(cx - rx * 0.55 + ((k * 7 + seed) % max(4, int(rx * 1.1))))
            hy = int(cy - ry * 0.60 + ((k * 5 + seed) % max(3, int(ry * 0.65))))
            self.rect(hx, hy, hx + 2, hy + 2, c(ramp, min(len(RAMPS[ramp]) - 1, 5)))
            sx = int(cx - rx * 0.3 + ((k * 9 + seed) % max(4, int(rx * 0.95))))
            sy = int(cy + ry * 0.15 + ((k * 3 + seed) % max(3, int(ry * 0.55))))
            self.rect(sx, sy, sx + 2, sy + 1, c(ramp, 1))

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        # Final sanity lock: binary alpha + palette check
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px_access[x, y]
                if a < 128:
                    self.px_access[x, y] = TRANSPARENT
                else:
                    if (r, g, b) not in ALLOWED_SET:
                        # Snap to nearest allowed color
                        best = min(ALLOWED_RGB, key=lambda rgb: (rgb[0] - r) ** 2 + (rgb[1] - g) ** 2 + (rgb[2] - b) ** 2)
                        r, g, b = best
                    self.px_access[x, y] = (r, g, b, 255)
        self.im.save(path, format="PNG")


def verify_and_publish(
    worker_id: str,
    theme_slug: str,
    built_items: Iterable[dict],
) -> None:
    """Verify staged pieces via official `object-gen-v2 verify`, then publish to `pieces/` + `meta_<worker_id>.json`.

    Each dict in `built_items` must contain:
      `id`, `name`, `type` (`terrain`|`building`|`structure`|`prop`|`tall_furniture`|`low_furniture`|`wall_mounted`|`organic`|`container`|`vehicle`),
      `w`, `h`, `tags` (list[str]), `description` (str), and optional `place` (`"ground"`), `passage` (`"blocked"`), `hang` (bool), `urbanClass` (str).
      And `canvas` (`Canvas` instance).
    """
    base = ROOT / "tiledata" / theme_slug / "ogv2-f180p1"
    g_dir = base / f"_stage_{worker_id}_ground"
    o_dir = base / f"_stage_{worker_id}_objs"
    if g_dir.exists():
        shutil.rmtree(g_dir)
    if o_dir.exists():
        shutil.rmtree(o_dir)
    g_dir.mkdir(parents=True, exist_ok=True)
    o_dir.mkdir(parents=True, exist_ok=True)

    meta_out = []
    has_ground = False
    has_objs = False
    has_urban = False

    for it in built_items:
        pid = it["id"]
        cv: Canvas = it["canvas"]
        assert cv.wt == it["w"] and cv.ht == it["h"], f"{pid}: size mismatch"
        is_ground = it.get("place") == "ground"
        target_dir = g_dir if is_ground else o_dir
        cv.save(target_dir / f"{pid}.png")
        if is_ground:
            has_ground = True
        else:
            has_objs = True
        if it.get("urbanClass"):
            has_urban = True
        clean = {k: v for k, v in it.items() if k != "canvas"}
        meta_out.append(clean)

    import os
    env = {**os.environ, "PYTHONPATH": str(ROOT / "harness" / "object-gen-v2")}
    base_cmd = [
        "python3",
        "-m",
        "objectgen_v2.cli",
        "verify",
        "--palette",
        str(PAL_PATH),
        "--no-pure-black",
    ]

    if has_ground:
        subprocess.run(
            [*base_cmd, "--max-oklab-dl", "20.0", "--max-adj-dl", "3.2", str(g_dir)],
            cwd=ROOT,
            env=env,
            check=True,
        )

    if has_objs:
        subprocess.run([*base_cmd, str(o_dir)], cwd=ROOT, env=env, check=True)
        if has_urban:
            for it in meta_out:
                uc = it.get("urbanClass")
                if uc:
                    subprocess.run(
                        [*base_cmd, "--urban-class", uc, str(o_dir / f"{it['id']}.png")],
                        cwd=ROOT,
                        env=env,
                        check=True,
                    )

    pieces_dir = base / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)
    for p in list(g_dir.glob("*.png")) + list(o_dir.glob("*.png")):
        shutil.copy2(p, pieces_dir / p.name)

    shutil.rmtree(g_dir, ignore_errors=True)
    shutil.rmtree(o_dir, ignore_errors=True)

    meta_path = base / f"meta_{worker_id}.json"
    meta_path.write_text(json.dumps(meta_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[{worker_id}] VERIFIED & PUBLISHED {len(meta_out)} pieces -> {pieces_dir} & {meta_path}")
