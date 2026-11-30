#!/usr/bin/env python3
"""Worker W07: Korean Urban Cool-Granite & Block Ground Tiles (8 sprites, Carbon Medium 1-pass).

Replaces the legacy warm yellow-tan sandstone (`mc:plaza` #ddbf91/#e4cfae) and solid
indoor yellow tactile block (`mc-in-mci-tactile` #d2a54c) fallbacks in Korean city
districts with authentic Korean cool-grey / silver-granite / slate-brick paving:
  1. mc-prop-kr-pave-check.png    (32x32, 2x2) - 한국 도심 투톤 회색 투수 보도블록
  2. mc-prop-kr-pave-grey.png     (32x32, 2x2) - 한국 회색 콘크리트 보도블록
  3. mc-prop-kr-pave-granite.png  (32x32, 2x2) - 한국 포천석 은백색 화강암 판석
  4. mc-prop-kr-pave-red.png      (32x32, 2x2) - 한국 고벽돌·화강암 경계 보도블록
  5. mc-prop-kr-plaza-stone.png   (32x32, 2x2) - 한국 광장 청회색·은백색 화강암 판석
  6. mc-prop-kr-market-floor.png  (32x32, 2x2) - 한국 전통시장 배수 트렌치 석재 바닥
  7. mc-prop-kr-tactile-strip.png (32x16, 2x1) - 한국 화강암 보도 점자 유도블록
  8. mc-prop-kr-play-floor.png    (32x32, 2x2) - 한국 어린이놀이터 청록 탄성 안전매트

Strictly locked to `fable-city.json` (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-urban-std-v2/pieces"

RGBA = tuple[int, int, int, int]


class PaletteBank:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


def h2(x: int, y: int, salt: int = 0) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (salt * 83492791)
    return (v & 0x7FFFFFFF) % 97


def build_pave_check(pb: PaletteBank) -> Image.Image:
    """32x32 (2x2 tiles) Korean two-tone silver & slate-grey interlocking sidewalk block."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    # 8x8 square block grid alternating cool light silver-grey and slate-grey
    for y in range(32):
        by = y // 8
        ly = y % 8
        for x in range(32):
            bx = x // 8
            lx = x % 8
            light_block = (bx + by) % 2 == 0
            if lx == 7 or ly == 7:
                # Crisp recessed mortar joint
                col = pb.c("kuro", 4 if (lx == 7 and ly == 7) else 5)
            elif lx == 0 or ly == 0:
                # Subtle top-left bevel highlight
                col = pb.c("coolwhite", 4) if light_block else pb.c("steel", 5)
            else:
                n = h2(x // 2, y // 2, 11)
                if light_block:
                    col = pb.c("coolwhite", 3 if n < 65 else (4 if n < 85 else 2))
                else:
                    col = pb.c("steel", 4 if n < 65 else (5 if n < 85 else 3))
            px[x, y] = col
    return im


def build_pave_grey(pb: PaletteBank) -> Image.Image:
    """32x32 (2x2 tiles) Korean running-bond ash-grey concrete sidewalk bricks (8x4)."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        course = y // 4
        ly = y % 4
        stag = 4 if (course % 2 == 1) else 0
        for x in range(32):
            sx = (x + stag) % 32
            bx = sx // 8
            lx = sx % 8
            if ly == 3 or lx == 7:
                col = pb.c("kuro", 4)
            elif ly == 0:
                col = pb.c("steel", 5 if (bx + course) % 3 != 0 else 6)
            else:
                n = h2(bx, course, 23 + lx // 3)
                col = pb.c("steel", 4 if n < 60 else 3) if n < 85 else pb.c("kuro", 6)
            px[x, y] = col
    return im


def build_pave_granite(pb: PaletteBank) -> Image.Image:
    """32x32 (2x2 tiles) Korean bush-hammered silver Pocheon granite slabs (16x8)."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        course = y // 8
        ly = y % 8
        stag = 8 if (course % 2 == 1) else 0
        for x in range(32):
            sx = (x + stag) % 32
            lx = sx % 16
            if ly == 7 or lx == 15:
                col = pb.c("steel", 3)
            elif ly == 0 or lx == 0:
                col = pb.c("coolwhite", 5)
            else:
                # 2px clustered granite mineral grain (zero single-pixel salt/pepper)
                n = h2(x // 2, y // 2, 37)
                if n < 58:
                    col = pb.c("coolwhite", 4)
                elif n < 84:
                    col = pb.c("coolwhite", 3)
                else:
                    col = pb.c("steel", 5)
            px[x, y] = col
    return im


def build_pave_red(pb: PaletteBank) -> Image.Image:
    """32x32 (2x2 tiles) Korean muted clay-burgundy permeable brick with cool granite joints."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        course = y // 4
        ly = y % 4
        stag = 4 if (course % 2 == 1) else 0
        # Every 4th course is a cool silver-granite tie band (common on Korean university/market walks)
        granite_band = (course % 4) == 0
        for x in range(32):
            sx = (x + stag) % 32
            bx = sx // 8
            lx = sx % 8
            if ly == 3 or lx == 7:
                col = pb.c("pavement", 2)
            elif granite_band:
                col = pb.c("coolwhite", 3 if ly == 0 else 2) if (bx % 2 == 0) else pb.c("steel", 4)
            else:
                n = h2(bx, course, 53)
                if ly == 0:
                    col = pb.c("pink", 3 if n < 50 else 2)
                else:
                    col = pb.c("pink", 2) if n < 55 else pb.c("aka", 2 if n < 82 else 3)
            px[x, y] = col
    return im


def build_plaza_stone(pb: PaletteBank) -> Image.Image:
    """32x32 (2x2 tiles) Korean civic plaza two-tone blue-slate & silver granite ashlar slabs."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        # Subtle geometric plaza inlay: 16x16 framed granite modules
        ty, ly = y // 16, y % 16
        for x in range(32):
            tx, lx = x // 16, x % 16
            alt = (tx + ty) % 2 == 1
            if lx == 15 or ly == 15:
                col = pb.c("kawara", 3)
            elif lx == 0 or ly == 0:
                col = pb.c("coolwhite", 5 if not alt else 4)
            elif lx in (2, 13) or ly in (2, 13):
                # Subtle slate-blue inset border band
                col = pb.c("kawara", 5 if not alt else 4)
            else:
                n = h2(x // 2, y // 2, 71)
                if not alt:
                    col = pb.c("coolwhite", 4 if n < 65 else 3)
                else:
                    col = pb.c("kawara", 6 if n < 35 else 5) if n < 70 else pb.c("coolwhite", 2)
            px[x, y] = col
    return im


def build_market_floor(pb: PaletteBank) -> Image.Image:
    """32x32 (2x2 tiles) Korean market arcade clean cool-slate stone floor + subtle drain seam."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        course = y // 8
        ly = y % 8
        for x in range(32):
            lx = x % 16
            # Stainless center drainage slot strip along x=15..16
            if x in (15, 16):
                if y % 4 in (1, 2):
                    col = pb.c("kuro", 2)
                else:
                    col = pb.c("steel", 5)
            elif ly == 7 or lx == 15:
                col = pb.c("kuro", 3)
            elif ly == 0:
                col = pb.c("steel", 5 if course % 2 == 0 else 4)
            else:
                n = h2(x // 2, y // 2, 89)
                col = pb.c("kuro", 6 if n < 45 else 5) if n < 80 else pb.c("steel", 4)
            px[x, y] = col
    return im


def build_tactile_strip(pb: PaletteBank) -> Image.Image:
    """32x16 (2x1 tiles) Korean cool-granite sidewalk with slim 4px center tactile guide line."""
    im = Image.new("RGBA", (32, 16))
    px = im.load()
    for y in range(16):
        for x in range(32):
            lx = x % 8
            if 6 <= y <= 9:
                # Slim 4px tactile guide blister strip embedded in granite sidewalk
                if lx in (0, 7):
                    col = pb.c("steel", 3)
                elif y == 6:
                    col = pb.c("yellow", 4)
                elif y == 9:
                    col = pb.c("straw", 2)
                else:
                    # Raised 2px tactile bars at lx=1..2 and lx=4..5
                    col = pb.c("yellow", 3) if lx in (1, 2, 4, 5) else pb.c("straw", 3)
            elif y in (5, 10):
                # Recessed stone bezel around tactile insert
                col = pb.c("kuro", 4)
            elif lx == 7 or y == 15:
                col = pb.c("steel", 3)
            elif y == 0 or lx == 0:
                col = pb.c("coolwhite", 4)
            else:
                n = h2(x // 2, y // 2, 97)
                col = pb.c("coolwhite", 3 if n < 60 else 2)
            px[x, y] = col
    return im


def build_play_floor(pb: PaletteBank) -> Image.Image:
    """32x32 (2x2 tiles) Korean playground blue-teal & cool-slate EPDM rubber safety mat."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        by, ly = y // 16, y % 16
        for x in range(32):
            bx, lx = x // 16, x % 16
            teal_pad = (bx + by) % 2 == 0
            if lx == 15 or ly == 15:
                col = pb.c("kuro", 2)
            elif lx == 0 or ly == 0:
                col = pb.c("teal", 4) if teal_pad else pb.c("blue", 4)
            else:
                n = h2(x // 2, y // 2, 103)
                if teal_pad:
                    col = pb.c("teal", 3 if n < 70 else 2)
                else:
                    col = pb.c("blue", 3 if n < 70 else 2)
            px[x, y] = col
    return im


def validate_and_save(
    im: Image.Image, out_path: Path, allowed_rgb: set[tuple[int, int, int]]
) -> SpriteReport:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_path.parent) as tmpdir:
        stage = Path(tmpdir) / out_path.name
        im.save(stage, format="PNG")
        rep = verify_sprite(stage, allowed_rgb, forbid_pure_black=True)
        if (
            not rep.ok
            or rep.palette_violations != 0
            or rep.alpha_violations != 0
            or rep.pure_black_pixels != 0
        ):
            raise RuntimeError(f"Validation failed for {out_path.name}: {rep.errors}")
        stage.replace(out_path)
    return verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)


def main() -> int:
    pb = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    builders = [
        ("mc-prop-kr-pave-check.png", build_pave_check),
        ("mc-prop-kr-pave-grey.png", build_pave_grey),
        ("mc-prop-kr-pave-granite.png", build_pave_granite),
        ("mc-prop-kr-pave-red.png", build_pave_red),
        ("mc-prop-kr-plaza-stone.png", build_plaza_stone),
        ("mc-prop-kr-market-floor.png", build_market_floor),
        ("mc-prop-kr-tactile-strip.png", build_tactile_strip),
        ("mc-prop-kr-play-floor.png", build_play_floor),
    ]
    for filename, fn in builders:
        rep = validate_and_save(fn(pb), OUT_DIR / filename, allowed_rgb)
        print(
            f"[PASS] {filename:28s} {rep.width:2d}x{rep.height:<2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
