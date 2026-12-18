"""Global Modern 2,000 Pack `m023_cn_tonglau_hk` — Hong Kong & Cantonese Tong-Lau / Qilou Arcade Neon (20 buildings).

Generates:
- 6 bespoke Hong Kong & Cantonese Tong-Lau / Qilou 16px modular parts (`m023_*`) in
  `tiledata/modern-city/global2000/packs/m023_cn_tonglau_hk/parts/`
- 20 distinct Hong Kong & Cantonese Tong-Lau / Qilou arcade neon buildings
  (widths 5..11, heights 6..12) compiled through `build_modern_pack(...)` into
  2-layer RPG Maker tiles, assembled PNGs, contact sheet, and `manifest.json`.

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m023_cn_tonglau_hk.py
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.modern2000_lib import (  # noqa: E402
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
    verify_modern_part,
)

PACK_ID = "m023_cn_tonglau_hk"
PACK_CODE = "m023"
REGION = "cn"
PACK_TITLE = "중국 홍콩·광둥 통라우·네온 상가 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# Pixel Helpers & Strict Bespoke Part Verification
# ---------------------------------------------------------------------------

def _fill(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    px = im.load()
    w, h = im.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = col


def _set(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = im.size
    if 0 <= x < w and 0 <= y < h:
        im.putpixel((x, y), col)


def _check_single_component(im: Image.Image, pid: str) -> None:
    """Verify opaque pixels of a bespoke part form a single 8-connected island."""
    arr = np.asarray(im.convert("RGBA"))
    mask = arr[:, :, 3] == 255
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=np.bool_)
    comps = 0
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or visited[sy, sx]:
                continue
            comps += 1
            q = deque([(sy, sx)])
            visited[sy, sx] = True
            while q:
                y, x = q.popleft()
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= h:
                        continue
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        nx = x + dx
                        if 0 <= nx < w and mask[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            q.append((ny, nx))
    assert comps == 1, f"{pid}: expected 1 8-connected component, got {comps}"


# ---------------------------------------------------------------------------
# 6 Bespoke Hong Kong & Cantonese Tong-Lau / Qilou Parts (`m023_*`)
# ---------------------------------------------------------------------------

def _make_m023_sign_neon_pawn_2x1() -> Image.Image:
    """32x16 iconic Hong Kong Bat-and-Coin Pawnshop (`押` 蝠鼠吊金錢) neon sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    rd_out, rd_lo, rd_mid, rd_hi = rc("red", 0), rc("red", 1), rc("red", 3), rc("red", 4)
    yl_mid, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    tl_mid, tl_hi, tl_top = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    wh_hi = rc("white", 6)

    # Top horizontal iron suspension bar with dual brackets (y=0..2)
    _fill(im, 2, 1, 30, 3, st_lo)
    _fill(im, 3, 1, 29, 2, st_hi)
    _fill(im, 5, 0, 7, 3, st_mid)
    _fill(im, 25, 0, 27, 3, st_mid)

    # Stylized upside-down bat wing silhouette crowning the coin (y=2..6)
    _fill(im, 6, 2, 26, 5, rd_out)
    _fill(im, 4, 3, 28, 5, rd_mid)
    _fill(im, 5, 3, 27, 4, rd_hi)
    _fill(im, 13, 2, 19, 5, rd_hi)
    _set(im, 14, 3, yl_top)
    _set(im, 17, 3, yl_top)

    # Flanking glowing teal-jade neon side tabs (x=2..9 and x=23..30, y=5..13)
    _fill(im, 2, 5, 10, 13, st_lo)
    _fill(im, 3, 6, 10, 12, tl_mid)
    _fill(im, 4, 6, 9, 7, tl_top)
    _fill(im, 4, 8, 9, 10, wh_hi)
    _fill(im, 4, 11, 9, 12, tl_hi)

    _fill(im, 22, 5, 30, 13, st_lo)
    _fill(im, 22, 6, 29, 12, tl_mid)
    _fill(im, 23, 6, 28, 7, tl_top)
    _fill(im, 23, 8, 28, 10, wh_hi)
    _fill(im, 23, 11, 28, 12, tl_hi)

    # Central circular golden-red neon coin medallion (`押`) (x=9..23, y=4..15)
    _fill(im, 10, 4, 22, 15, rd_out)
    _fill(im, 9, 5, 23, 14, rd_out)
    _fill(im, 11, 5, 21, 14, yl_hi)
    _fill(im, 10, 6, 22, 13, yl_mid)
    # Bright neon gold rim
    _fill(im, 12, 5, 20, 6, yl_top)
    _fill(im, 10, 6, 11, 13, yl_top)
    _fill(im, 21, 6, 22, 13, yl_top)
    _fill(im, 12, 13, 20, 14, yl_top)
    # Inner crimson disc + crisp white/gold `押` character motif
    _fill(im, 12, 6, 20, 13, rd_lo)
    _fill(im, 13, 7, 19, 12, rd_mid)
    # Stylized `押` strokes (horizontal + box + vertical spine)
    _fill(im, 13, 7, 19, 8, wh_hi)
    _fill(im, 14, 8, 18, 11, yl_top)
    _fill(im, 15, 9, 17, 10, rd_mid)
    _fill(im, 15, 7, 17, 12, wh_hi)
    _set(im, 13, 10, yl_top)
    _set(im, 18, 10, yl_top)
    return im


def _make_m023_sign_neon_hk_tall_1x3() -> Image.Image:
    """16x48 tall Mong Kok overhanging neon vertical blade sign (`旺角霓虹直招`)."""
    im = Image.new("RGBA", (16, 48), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    rd_lo, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    pk_mid, pk_hi, pk_top = rc("pink", 3), rc("pink", 4), rc("pink", 5)
    tl_mid, tl_hi, tl_top = rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    wh_hi = rc("white", 6)

    # Heavy tubular iron truss mounting brackets along left & right edges (y=6, 22, 38)
    for by in (6, 22, 38):
        _fill(im, 0, by, 4, by + 3, st_lo)
        _fill(im, 1, by + 1, 3, by + 2, st_hi)
        _fill(im, 13, by + 1, 16, by + 3, st_lo)
        _fill(im, 13, by + 1, 15, by + 2, st_mid)

    # Tall stepped Cantonese neon frame (x=3..14, y=1..47)
    _fill(im, 3, 1, 14, 47, st_lo)
    _fill(im, 4, 2, 13, 46, rd_lo)

    # Dual-tube neon perimeter (top/left radiant pink-red, right glowing cyan-teal)
    _fill(im, 4, 2, 13, 3, yl_top)
    _fill(im, 4, 45, 13, 46, tl_top)
    _fill(im, 4, 3, 5, 45, pk_hi)
    _fill(im, 12, 3, 13, 45, tl_hi)

    # Ornate scalloped neon crown topper (y=3..9)
    _fill(im, 5, 3, 12, 9, rd_mid)
    _fill(im, 6, 4, 11, 8, rd_hi)
    _fill(im, 7, 5, 10, 7, yl_top)
    _set(im, 8, 6, wh_hi)

    # 5 stacked glowing Chinese-character neon glyph blocks (y=11..42)
    for idx, gy in enumerate((11, 17, 23, 29, 35)):
        bg = tl_mid if idx % 2 == 1 else rd_mid
        fg = wh_hi if idx % 3 == 0 else (yl_top if idx % 3 == 1 else pk_top)
        _fill(im, 5, gy, 12, gy + 5, bg)
        # Abstract kanji/hanzi stroke composition
        _fill(im, 6, gy + 1, 11, gy + 2, fg)
        _fill(im, 8, gy + 1, 9, gy + 4, fg)
        if idx % 2 == 0:
            _fill(im, 6, gy + 3, 11, gy + 4, fg)
            _set(im, 6, gy + 2, yl_hi)
        else:
            _fill(im, 6, gy + 2, 7, gy + 4, fg)
            _fill(im, 10, gy + 2, 11, gy + 4, fg)
            _set(im, 8, gy + 4, tl_top)

    # Bottom glowing teal-gold neon bar (y=41..44)
    _fill(im, 5, 41, 12, 44, tl_mid)
    _fill(im, 6, 42, 11, 43, yl_top)
    return im


def _make_m023_sign_canton_marquee_3x1() -> Image.Image:
    """48x16 wide Cantonese teahouse / cinema / arcade illuminated neon marquee (`霓虹橫額`)."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    rd_lo, rd_mid, rd_hi = rc("red", 1), rc("red", 3), rc("red", 4)
    tl_lo, tl_mid, tl_hi, tl_top = rc("teal", 1), rc("teal", 3), rc("teal", 4), rc("teal", 5)
    yl_mid, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    pk_top = rc("pink", 5)
    wh_hi = rc("white", 6)

    # Stepped Cantonese ornamental neon crown (y=0..3)
    _fill(im, 14, 0, 34, 3, st_lo)
    _fill(im, 15, 1, 33, 2, yl_top)
    _fill(im, 21, 0, 27, 2, rd_hi)
    _fill(im, 22, 1, 26, 2, yl_top)

    # Main marquee steel & gold-framed lightbox (x=1..47, y=2..15)
    _fill(im, 1, 2, 47, 15, st_lo)
    _fill(im, 2, 3, 46, 14, tl_lo)
    # Glowing double-line neon border (top gold, bottom teal)
    _fill(im, 2, 3, 46, 4, yl_hi)
    _fill(im, 2, 13, 46, 14, tl_hi)
    _fill(im, 2, 4, 3, 13, yl_mid)
    _fill(im, 45, 4, 46, 13, yl_mid)

    # Chasing marquee incandescent bulbs along top & bottom edge
    for bx in range(4, 45, 4):
        _set(im, bx, 3, wh_hi)
        _set(im, bx + 2, 13, yl_top if (bx // 4) % 2 == 0 else pk_top)

    # Crimson backlit central fascia panel (x=4..44, y=5..12)
    _fill(im, 4, 5, 44, 12, rd_lo)
    _fill(im, 5, 6, 43, 11, rd_mid)

    # Left & right jade-teal corner lotus/cloud brackets
    _fill(im, 4, 5, 8, 12, tl_mid)
    _fill(im, 5, 6, 7, 11, tl_top)
    _set(im, 6, 8, yl_top)

    _fill(im, 40, 5, 44, 12, tl_mid)
    _fill(im, 41, 6, 43, 11, tl_top)
    _set(im, 41, 8, yl_top)

    # 5 crisp glowing Chinese-character neon blocks across the marquee (x=10..38)
    for idx, gx in enumerate(range(10, 38, 6)):
        col = yl_top if idx % 2 == 0 else wh_hi
        _fill(im, gx, 6, gx + 4, 7, col)
        _fill(im, gx + 1, 6, gx + 3, 11, col)
        _fill(im, gx, 9, gx + 4, 10, col)
        _set(im, gx + 1, 8, rd_mid)
        if idx == 2:
            _set(im, gx + 2, 7, pk_top)
            _set(im, gx + 2, 10, tl_top)

    # Grounded steel underside trim
    _fill(im, 3, 14, 45, 15, st_mid)
    return im


def _make_m023_win_caged_balc_1x1() -> Image.Image:
    """16x16 Kowloon caged-balcony / iron flower-grille tenement window with AC box (`鐵籠露台窗`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    gl_dk, gl_mid, gl_hi = rc("glass", 1), rc("glass", 3), rc("glass", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    cw_mid, cw_hi = rc("coolwhite", 3), rc("coolwhite", 5)
    rd_hi = rc("red", 4)
    cn_mid, cn_hi = rc("concrete", 3), rc("concrete", 5)

    # Top cantilevered tin rain-canopy hood (y=0..3)
    _fill(im, 1, 0, 15, 3, st_lo)
    _fill(im, 2, 1, 14, 2, tl_hi)
    _fill(im, 2, 2, 14, 3, tl_mid)

    # Window opening + warm lit tenement glass behind iron cage (x=2..14, y=3..13)
    _fill(im, 2, 3, 14, 14, st_lo)
    _fill(im, 3, 3, 13, 12, gl_dk)
    _fill(im, 3, 4, 12, 11, gl_mid)
    # Warm golden interior glow on upper-left panes
    _fill(im, 4, 4, 8, 9, yl_hi)
    _fill(im, 4, 4, 7, 7, yl_top)
    _set(im, 10, 5, gl_hi)
    _set(im, 11, 4, gl_hi)

    # Protruding rusted-steel / teal iron security cage grille bars (x=1..15, y=3..14)
    _fill(im, 1, 3, 2, 14, st_mid)
    _fill(im, 14, 3, 15, 14, st_mid)
    for bx in (4, 7, 10, 13):
        _fill(im, bx, 3, bx + 1, 13, st_hi if bx in (4, 10) else st_mid)
    _fill(im, 1, 8, 15, 9, st_mid)
    _fill(im, 1, 12, 15, 13, st_hi)

    # Tiny protruding window AC unit in bottom-right corner of cage (x=9..14, y=9..13)
    _fill(im, 9, 9, 14, 13, st_lo)
    _fill(im, 10, 9, 13, 10, cw_hi)
    _fill(im, 10, 10, 13, 12, cw_mid)
    _set(im, 11, 11, st_lo)
    _set(im, 12, 11, st_lo)

    # Tiny bright laundry towel / potted accent hanging on left rail (x=2..5, y=9..12)
    _fill(im, 2, 9, 5, 12, rd_hi)
    _set(im, 3, 9, yl_top)

    # Molded concrete balcony sill & underside shadow (y=13..16)
    _fill(im, 1, 13, 15, 15, cn_hi)
    _fill(im, 1, 14, 15, 15, cn_mid)
    _fill(im, 2, 15, 14, 16, st_lo)
    return im


def _make_m023_prop_rooftop_shack_2x2() -> Image.Image:
    """32x32 grounded Kowloon rooftop corrugated-tin shack (`天台屋`) with aerial & clothes pole."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_lo, st_mid, st_hi, st_top = rc("steel", 1), rc("steel", 3), rc("steel", 5), rc("steel", 6)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    br_lo, br_mid, br_hi = rc("brick", 1), rc("brick", 3), rc("brick", 4)
    cn_lo, cn_mid, cn_hi = rc("concrete", 2), rc("concrete", 4), rc("concrete", 5)
    wd_lo, wd_mid, wd_hi = rc("wood", 1), rc("wood", 3), rc("wood", 5)
    yl_hi, yl_top = rc("yellow", 4), rc("yellow", 5)
    rd_hi = rc("red", 4)
    cw_hi = rc("coolwhite", 5)

    # Rooftop TV aerial mast rising from shack roof on right (x=23..28, y=1..9)
    _fill(im, 25, 2, 27, 10, st_lo)
    _fill(im, 25, 2, 26, 9, st_hi)
    _fill(im, 22, 3, 30, 4, st_mid)
    _fill(im, 23, 5, 29, 6, st_hi)
    _set(im, 22, 2, st_hi)
    _set(im, 29, 2, st_hi)

    # Slanted 3/4 corrugated tin & teal patched shed roof (x=2..30, y=8..16)
    _fill(im, 2, 8, 30, 16, st_lo)
    for rx in range(3, 29):
        rib = rx % 3
        if rx < 18:
            # Weathered galvanized steel sheets
            c_top = st_top if rib == 0 else (st_hi if rib == 1 else st_mid)
            c_bot = st_hi if rib == 0 else (st_mid if rib == 1 else cn_lo)
        else:
            # Patched teal corrugated iron extension
            c_top = tl_hi if rib == 0 else (tl_mid if rib == 1 else tl_lo)
            c_bot = tl_mid if rib == 0 else tl_lo
        _fill(im, rx, 9, rx + 1, 13, c_top)
        _fill(im, rx, 13, rx + 1, 15, c_bot)
    # Rusted metal weight bricks holding down roof corners
    _fill(im, 5, 10, 8, 12, br_mid)
    _set(im, 6, 10, br_hi)
    _fill(im, 15, 10, 18, 12, br_lo)
    _fill(im, 3, 15, 29, 16, st_lo)

    # Shack front wall (concrete block + corrugated metal siding, x=4..28, y=16..29)
    _fill(im, 3, 16, 29, 30, st_lo)
    _fill(im, 4, 16, 28, 29, cn_mid)
    _fill(im, 4, 16, 28, 18, cn_hi)
    # Timber vertical corner framing & weathered patchwork panel
    _fill(im, 4, 16, 6, 29, wd_mid)
    _fill(im, 26, 16, 28, 29, wd_lo)
    _fill(im, 18, 18, 26, 29, cn_lo)
    for sx in range(19, 26, 2):
        _fill(im, sx, 18, sx + 1, 29, st_mid)

    # Warm lit louvred shack window (x=7..14, y=19..25)
    _fill(im, 7, 19, 15, 26, wd_lo)
    _fill(im, 8, 20, 14, 25, yl_hi)
    _fill(im, 8, 20, 13, 22, yl_top)
    _fill(im, 8, 22, 14, 23, wd_mid)
    _fill(im, 10, 20, 11, 25, wd_mid)

    # Side wooden doorway with iron bolt (x=19..25, y=19..29)
    _fill(im, 19, 19, 25, 29, wd_lo)
    _fill(im, 20, 20, 24, 28, wd_mid)
    _fill(im, 20, 20, 22, 28, wd_hi)
    _set(im, 23, 24, yl_top)

    # Bamboo clothes-drying pole tucked along upper eaves with hanging garments (x=5..17, y=17..20)
    _fill(im, 5, 17, 18, 18, wd_hi)
    _fill(im, 15, 18, 17, 21, rd_hi)
    _fill(im, 17, 18, 19, 20, cw_hi)

    # Grounded concrete footing slab flush at bottom (y=29..32)
    _fill(im, 2, 29, 30, 32, st_lo)
    _fill(im, 3, 29, 29, 31, cn_hi)
    _fill(im, 3, 30, 29, 31, cn_lo)
    return im


def _make_m023_door_qilou_arch_2x1() -> Image.Image:
    """32x16 Cantonese Qilou / Tong-Lau ground-floor arched shopfront arcade entrance (`騎樓拱門舖口`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_lo, st_mid, st_hi = rc("steel", 1), rc("steel", 3), rc("steel", 5)
    cr_lo, cr_mid, cr_hi, cr_top = rc("cream", 2), rc("cream", 4), rc("cream", 5), rc("cream", 6)
    tl_lo, tl_mid, tl_hi = rc("teal", 1), rc("teal", 3), rc("teal", 4)
    dw_lo, dw_mid = rc("darkwood", 1), rc("darkwood", 2)
    yl_mid, yl_hi, yl_top = rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)
    gl_mid, gl_hi = rc("glass", 3), rc("glass", 5)
    pv_mid, pv_hi = rc("pavement", 4), rc("pavement", 5)

    # Outer molded cream & teal Qilou arched portal frame (x=0..32, y=0..16)
    _fill(im, 0, 0, 32, 16, st_lo)
    _fill(im, 1, 0, 31, 15, cr_mid)
    _fill(im, 1, 0, 31, 2, cr_top)
    _fill(im, 1, 2, 31, 3, tl_mid)
    _fill(im, 1, 2, 12, 3, tl_hi)
    # Ornate center keystone medallion on arch lintel
    _fill(im, 14, 0, 18, 4, tl_lo)
    _fill(im, 15, 1, 17, 3, cr_top)

    # Fluted flanking arcade pilasters (x=1..5 and x=27..31)
    _fill(im, 1, 3, 5, 14, cr_mid)
    _fill(im, 2, 3, 3, 14, cr_hi)
    _fill(im, 4, 3, 5, 14, cr_lo)
    _fill(im, 27, 3, 31, 14, cr_mid)
    _fill(im, 28, 3, 29, 14, cr_hi)
    _fill(im, 30, 3, 31, 14, cr_lo)

    # Stepped arched recessed shopfront cavity (x=5..27, y=3..14)
    _fill(im, 7, 3, 25, 14, dw_lo)
    _fill(im, 5, 5, 27, 14, dw_lo)
    # Arch inner bevel highlight
    _set(im, 6, 4, tl_hi)
    _set(im, 25, 4, tl_mid)

    # Warm-lit retro shop interior with glass transom & glowing signboard inside
    _fill(im, 8, 4, 24, 6, gl_mid)
    _fill(im, 9, 4, 23, 5, gl_hi)
    _fill(im, 8, 6, 24, 14, dw_mid)
    _fill(im, 10, 6, 22, 13, yl_mid)
    _fill(im, 11, 7, 21, 12, yl_hi)
    _fill(im, 13, 7, 19, 10, yl_top)
    # Interior counter silhouette
    _fill(im, 10, 11, 22, 13, tl_lo)
    _fill(im, 11, 11, 21, 12, tl_mid)

    # Iconic HK collapsible scissor iron gate (`鐵閘`) stacked neatly on both jambs
    for gx in (5, 7, 24, 26):
        _fill(im, gx, 5, gx + 1, 14, st_hi if gx in (5, 26) else st_mid)
    for gy in (6, 9, 12):
        _set(im, 6, gy, st_hi)
        _set(im, 25, gy, st_hi)

    # Checkered Hong Kong terrazzo threshold step flush on bottom row (y=14..16)
    _fill(im, 1, 14, 31, 16, pv_mid)
    for tx in range(2, 30, 2):
        _set(im, tx, 14, pv_hi)
        _set(im, tx + 1, 15, st_mid)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m023_sign_neon_pawn_2x1": _make_m023_sign_neon_pawn_2x1,
        "m023_sign_neon_hk_tall_1x3": _make_m023_sign_neon_hk_tall_1x3,
        "m023_sign_canton_marquee_3x1": _make_m023_sign_canton_marquee_3x1,
        "m023_win_caged_balc_1x1": _make_m023_win_caged_balc_1x1,
        "m023_prop_rooftop_shack_2x2": _make_m023_prop_rooftop_shack_2x2,
        "m023_door_qilou_arch_2x1": _make_m023_door_qilou_arch_2x1,
    }
    created: list[str] = []
    for pid, fn in builders.items():
        im = fn()
        _check_single_component(im, pid)
        info = verify_modern_part(im, pid)
        assert info["dark0Ratio"] <= 0.32, f"{pid}: dark0Ratio={info['dark0Ratio']} > 0.32"
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        created.append(pid)
    return created


# ---------------------------------------------------------------------------
# Recipe Macro Helpers (Guaranteed >= 2 Roof Rows & Clean 3/4 Layering)
# ---------------------------------------------------------------------------

def deck_block(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Roof deck at ({x},{y}) must have >= 2 rows (got {h})"
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": f"{prefix}_nw",
        "n": f"{prefix}_n",
        "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w",
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
    }


def sloped_roof_block(prefix: str, x: int, y: int, w: int, h: int = 2) -> list[dict[str, Any]]:
    assert h >= 2, f"Sloped roof at ({x},{y}) must have >= 2 rows (got {h})"
    ops: list[dict[str, Any]] = [
        {
            "macro": "wall_span", "x": x, "y": y, "w": w,
            "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r",
        },
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"], "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def wall_rows(prefix: str, x: int, y0: int, y1: int, w: int, *, ground_floor: bool = False) -> list[dict[str, Any]]:
    """Build wall spans for y in [y0, y1). If ground_floor=True, uses `_gf_` on y1 - 1."""
    ops: list[dict[str, Any]] = []
    for y in range(y0, y1):
        if ground_floor and y == y1 - 1:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": y, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return ops


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


def win_row(part: str, xs: list[int], y: int) -> list[dict[str, Any]]:
    return [p(part, x, y) for x in xs]


# ---------------------------------------------------------------------------
# 20 Distinct Hong Kong & Cantonese Tong-Lau / Qilou Arcade Neon Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic 4F teal-plaster tong-lau with qilou ground arcade (7x9)
    b01_stamps = [
        deck_block("cn_deck_conc", 0, 0, 7, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 9, 7, ground_floor=True),
        # Grounded rooftop equipment strictly on solid deck cells (y=0..1)
        p("cn_prop_tank", 1, 0),
        p("cn_prop_solar_2x1", 3, 0),
        p("cn_prop_hvac", 5, 1),
        # 4F balconies, 3F caged balconies, 2F lit casements
        *win_row("cn_win_balc", [1, 3, 5], 2),
        *win_row("m023_win_caged_balc_1x1", [1, 3, 5], 4),
        *win_row("cn_win_casement_lit", [1, 2, 4, 5], 6),
        # Neon signs & teal qilou awning
        p("cn_sign_neon_teal_1x2", 0, 3),
        p("cn_sign_neon_hk_1x2", 6, 4),
        p("cn_sign_gold_red_2x1", 1, 7),
        p("cn_awning_teal_2x1", 4, 7),
        # Ground Qilou colonnade arcade (y=8)
        p("cn_prop_arcade_col_1x1", 0, 8),
        p("m023_door_qilou_arch_2x1", 1, 8),
        p("cn_prop_arcade_col_1x1", 3, 8),
        p("cn_win_shop_2x1", 4, 8),
        p("cn_prop_arcade_col_1x1", 6, 8),
    ]
    buildings.append({
        "id": "m023_01_teal_tonglau_qilou",
        "nameKo": "청록 회벽 기루 통라우",
        "nameEn": "Classic 4F Teal-Plaster Tong-Lau with Qilou Arcade",
        "category": "residential",
        "style": "hk_tonglau",
        "interior": "shophouse",
        "width": 7, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["홍콩", "통라우", "기루", "아케이드", "주상복합", "hong-kong", "tong-lau", "qilou", "arcade", "cantonese"],
        "stamps": b01_stamps,
    })

    # 2. Mong Kok vertical-neon corner tower (8x12)
    b02_stamps = [
        # Lower full-width podium (y=5..11, 2 roof rows at y=5..6 on right terrace x=6..7)
        deck_block("cn_deck_tile", 0, 5, 8, 2),
        *wall_rows("cn_wall_tonglau", 0, 7, 12, 8, ground_floor=True),
        # Tall left corner tower (x=0..5, roof y=0..1, walls y=2..6)
        deck_block("cn_deck_conc", 0, 0, 6, 2),
        *wall_rows("cn_wall_xiaoqu", 0, 2, 7, 6, ground_floor=False),
        # Grounded rooftop props
        p("cn_prop_tank", 1, 0),
        p("gl_prop_antenna", 4, 0),
        p("cn_prop_hvac", 3, 1),
        p("cn_prop_hvac", 6, 5),
        # Dense tower & podium windows
        *win_row("cn_win_casement_lit", [1, 2, 3, 4], 3),
        *win_row("m023_win_caged_balc_1x1", [1, 3, 4], 5),
        *win_row("cn_win_balc", [1, 2, 4, 5, 6], 8),
        *win_row("cn_win_casement_lit", [1, 3, 5, 6], 9),
        # Mong Kok layered neon blade signage
        p("m023_sign_neon_hk_tall_1x3", 0, 2),
        p("cn_sign_neon_hk_1x2", 5, 2),
        p("m023_sign_neon_hk_tall_1x3", 7, 7),
        p("m023_sign_neon_pawn_2x1", 1, 6),
        p("m023_sign_canton_marquee_3x1", 2, 10),
        # Ground corner arcade entrances (y=11)
        p("cn_prop_arcade_col_1x1", 0, 11),
        p("m023_door_qilou_arch_2x1", 1, 11),
        p("cn_win_shop_2x1", 3, 11),
        p("cn_door_shop_2x1", 5, 11),
        p("cn_prop_arcade_col_1x1", 7, 11),
    ]
    buildings.append({
        "id": "m023_02_mongkok_neon_corner",
        "nameKo": "몽콕 네온 코너 타워",
        "nameEn": "Mong Kok Vertical-Neon Corner Tower",
        "category": "commercial",
        "style": "hk_mongkok_neon",
        "interior": "commercial_tower",
        "width": 8, "height": 12,
        "doorEvents": [{"x": 1, "y": 11, "w": 2, "h": 1}, {"x": 5, "y": 11, "w": 2, "h": 1}],
        "tags": ["홍콩", "몽콕", "네온", "코너타워", "통라우", "hong-kong", "mong-kok", "neon", "corner-tower", "kowloon"],
        "stamps": b02_stamps,
    })

    # 3. Cha chaan teng cafe tong-lau (7x8)
    b03_stamps = [
        deck_block("cn_deck_conc", 0, 0, 7, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 8, 7, ground_floor=True),
        # Grounded rooftop shack + equipment on y=0..1
        p("m023_prop_rooftop_shack_2x2", 4, 0),
        p("cn_prop_hvac", 1, 0),
        p("cn_prop_sat_dish", 2, 1),
        # Upper residential floors over bustling cafe
        *win_row("m023_win_caged_balc_1x1", [1, 3, 5], 3),
        *win_row("cn_win_casement_lit", [1, 2, 4, 5], 5),
        # Cafe neon & striped teal awning
        p("cn_sign_neon_teal_1x2", 0, 3),
        p("cn_sign_neon_hk_1x2", 6, 3),
        p("m023_sign_canton_marquee_3x1", 1, 6),
        p("cn_awning_teal_2x1", 4, 6),
        # Ground cafe storefront (y=7)
        p("cn_prop_arcade_col_1x1", 0, 7),
        p("cn_door_shop_2x1", 1, 7),
        p("cn_prop_arcade_col_1x1", 3, 7),
        p("cn_win_shop_2x1", 4, 7),
        p("cn_prop_arcade_col_1x1", 6, 7),
    ]
    buildings.append({
        "id": "m023_03_cha_chaan_teng",
        "nameKo": "홍콩 차찬탱 카페 통라우",
        "nameEn": "Hong Kong Cha Chaan Teng Cafe Tong-Lau",
        "category": "dining",
        "style": "hk_tonglau",
        "interior": "cafe",
        "width": 7, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["홍콩", "차찬탱", "카페", "밀크티", "식당", "통라우", "cha-chaan-teng", "cafe", "diner", "hong-kong"],
        "stamps": b03_stamps,
    })

    # 4. Dim sum teahouse block (9x9)
    b04_stamps = [
        deck_block("cn_deck_tile", 0, 0, 9, 2),
        *wall_rows("cn_wall_shikumen", 0, 2, 7, 9, ground_floor=False),
        *wall_rows("cn_wall_tonglau", 0, 7, 9, 9, ground_floor=True),
        # Grounded ornate Cantonese rooftop pavilion crown + utilities
        p("cn_prop_pavilion_2x2", 3, 0),
        p("cn_prop_hvac", 1, 0),
        p("cn_prop_tank", 7, 0),
        p("cn_prop_hvac", 6, 1),
        # Traditional lattice & balcony banquet floors
        *win_row("cn_win_lattice", [1, 3, 5, 7], 3),
        *win_row("cn_win_balc", [1, 2, 4, 6, 7], 5),
        # Festive crimson marquee, gold plaques & glowing red lanterns
        p("m023_sign_canton_marquee_3x1", 3, 6),
        p("cn_prop_lanterns_2x1", 1, 7),
        p("cn_sign_gold_red_2x1", 3, 7),
        p("cn_prop_lanterns_2x1", 6, 7),
        p("cn_sign_neon_hk_1x2", 0, 3),
        p("cn_sign_neon_hk_1x2", 8, 3),
        # Ground dim sum banquet hall entrance (y=8)
        p("cn_prop_arcade_col_1x1", 0, 8),
        p("cn_win_shop_2x1", 1, 8),
        p("cn_door_crimson_2x1", 3, 8),
        p("cn_prop_arcade_col_1x1", 5, 8),
        p("cn_win_shop_2x1", 6, 8),
        p("cn_prop_arcade_col_1x1", 8, 8),
    ]
    buildings.append({
        "id": "m023_04_dimsum_teahouse",
        "nameKo": "광둥 딤섬 차루·주루",
        "nameEn": "Cantonese Dim Sum Teahouse Block",
        "category": "dining",
        "style": "canton_teahouse",
        "interior": "restaurant",
        "width": 9, "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["홍콩", "광둥", "딤섬", "차루", "주루", "음식점", "dim-sum", "teahouse", "cantonese", "restaurant"],
        "stamps": b04_stamps,
    })

    # 5. Chinese herbalist & dried-seafood shop (6x8)
    b05_stamps = [
        *sloped_roof_block("cn_roof_crimson", 0, 0, 6, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 8, 6, ground_floor=True),
        # Traditional wooden lattice & balcony upper floors
        *win_row("cn_win_lattice", [1, 2, 3, 4], 3),
        *win_row("cn_win_balc", [1, 4], 5),
        *win_row("cn_win_casement_lit", [2, 3], 5),
        # Traditional gold-on-red herbalist signboard, lanterns & neon blades
        p("cn_prop_lanterns_2x1", 2, 2),
        p("cn_sign_neon_hk_1x2", 0, 3),
        p("cn_sign_neon_teal_1x2", 5, 3),
        p("cn_sign_gold_red_2x1", 1, 6),
        p("cn_awning_red_2x1", 3, 6),
        # Ground arched qilou shopfront (y=7)
        p("cn_prop_arcade_col_1x1", 0, 7),
        p("m023_door_qilou_arch_2x1", 1, 7),
        p("cn_win_shop_2x1", 3, 7),
        p("cn_prop_arcade_col_1x1", 5, 7),
    ]
    buildings.append({
        "id": "m023_05_herbalist_seafood",
        "nameKo": "한약방·건어물 통라우 상가",
        "nameEn": "Sheung Wan Herbalist & Dried-Seafood Shop",
        "category": "commercial",
        "style": "hk_shophouse",
        "interior": "herbalist",
        "width": 6, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["홍콩", "한약방", "건어물", "성완", "전통상점", "herbalist", "dried-seafood", "sheung-wan", "shophouse"],
        "stamps": b05_stamps,
    })

    # 6. Pawnshop neon building (6x10)
    b06_stamps = [
        deck_block("cn_deck_tile", 0, 0, 6, 2),
        *wall_rows("cn_wall_shikumen", 0, 2, 7, 6, ground_floor=False),
        *wall_rows("cn_wall_tonglau", 0, 7, 10, 6, ground_floor=True),
        # Grounded rooftop props
        p("cn_prop_tank", 1, 0),
        p("gl_prop_antenna", 3, 0),
        p("cn_prop_hvac", 4, 1),
        # Heritage arched & balcony windows
        *win_row("cn_win_arched", [1, 2, 3, 4], 3),
        *win_row("cn_win_balc", [1, 4], 5),
        *win_row("cn_win_casement_lit", [2, 3], 5),
        *win_row("cn_win_arched", [1, 4], 7),
        # Iconic bat-and-coin pawnshop neon sign + tall vertical blade
        p("m023_sign_neon_hk_tall_1x3", 0, 3),
        p("cn_sign_neon_hk_1x2", 5, 4),
        p("cn_sign_gold_red_2x1", 2, 6),
        p("m023_sign_neon_pawn_2x1", 1, 8),
        p("cn_awning_red_2x1", 3, 8),
        # Ground fortified heritage pawnshop entrance (y=9)
        p("cn_prop_arcade_col_1x1", 0, 9),
        p("cn_door_shikumen_2x1", 1, 9),
        p("cn_win_shop_2x1", 3, 9),
        p("cn_prop_arcade_col_1x1", 5, 9),
    ]
    buildings.append({
        "id": "m023_06_pawnshop_neon",
        "nameKo": "홍콩 전당포 네온 빌딩",
        "nameEn": "Hong Kong Pawnshop Neon Building",
        "category": "commercial",
        "style": "hk_pawnshop_neon",
        "interior": "pawnshop",
        "width": 6, "height": 10,
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}],
        "tags": ["홍콩", "전당포", "네온", "통라우", "상가", "pawnshop", "neon", "hong-kong", "bat-coin"],
        "stamps": b06_stamps,
    })

    # 7. Narrow 5-wide Kowloon walkup (5x10)
    b07_stamps = [
        deck_block("cn_deck_conc", 0, 0, 5, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 10, 5, ground_floor=True),
        # Grounded rooftop tank, hvac & dish
        p("cn_prop_tank", 1, 0),
        p("cn_prop_hvac", 3, 0),
        p("cn_prop_sat_dish", 2, 1),
        # Tight pencil-tenement caged & casement windows
        *win_row("m023_win_caged_balc_1x1", [1, 2, 3], 3),
        *win_row("cn_win_casement", [1, 3], 5),
        p("cn_win_casement_lit", 2, 5),
        *win_row("m023_win_caged_balc_1x1", [1, 2, 3], 7),
        # Compact vertical neon & teal awning
        p("cn_sign_neon_teal_1x2", 0, 4),
        p("cn_sign_neon_hk_1x2", 4, 6),
        p("cn_awning_teal_2x1", 1, 8),
        # Ground shutter shop + narrow tenement stairwell door (y=9)
        p("cn_prop_arcade_col_1x1", 0, 9),
        p("cn_door_shutter_2x1", 1, 9),
        p("cn_door_apt_1x1", 3, 9),
        p("cn_prop_arcade_col_1x1", 4, 9),
    ]
    buildings.append({
        "id": "m023_07_kowloon_narrow_walkup",
        "nameKo": "구룡 협소 통라우 워크업",
        "nameEn": "Narrow 5-Wide Kowloon Walkup Tenement",
        "category": "residential",
        "style": "hk_kowloon_walkup",
        "interior": "apartment",
        "width": 5, "height": 10,
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}, {"x": 3, "y": 9, "w": 1, "h": 1}],
        "tags": ["구룡", "홍콩", "워크업", "협소주택", "통라우", "kowloon", "walkup", "tenement", "narrow", "tong-lau"],
        "stamps": b07_stamps,
    })

    # 8. Roast-duck diner shophouse (6x7)
    b08_stamps = [
        deck_block("cn_deck_tile", 0, 0, 6, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 7, 6, ground_floor=True),
        # Rooftop solar water heater & exhaust unit
        p("cn_prop_solar_2x1", 1, 0),
        p("cn_prop_hvac", 4, 0),
        # Cozy 2-story dining shophouse windows
        *win_row("cn_win_casement_lit", [1, 4], 2),
        *win_row("cn_win_balc", [1, 2, 3, 4], 4),
        # Roast-duck crimson signage & warm lanterns
        p("cn_prop_lanterns_2x1", 2, 2),
        p("cn_sign_neon_hk_1x2", 0, 3),
        p("cn_sign_gold_red_2x1", 1, 5),
        p("cn_awning_red_2x1", 3, 5),
        # Ground siu-mei glass display window & shop entrance (y=6)
        p("cn_prop_arcade_col_1x1", 0, 6),
        p("cn_door_shop_2x1", 1, 6),
        p("cn_win_shop_2x1", 3, 6),
        p("cn_prop_arcade_col_1x1", 5, 6),
    ]
    buildings.append({
        "id": "m023_08_roast_duck_diner",
        "nameKo": "광둥 로스트덕·시우메이 식당",
        "nameEn": "Cantonese Roast-Duck Diner Shophouse",
        "category": "dining",
        "style": "canton_shophouse",
        "interior": "restaurant",
        "width": 6, "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["홍콩", "광둥", "로스트덕", "오리구이", "시우메이", "식당", "roast-duck", "siu-mei", "diner", "shophouse"],
        "stamps": b08_stamps,
    })

    # 9. Gold & jewelry arcade shop (8x9)
    b09_stamps = [
        *sloped_roof_block("cn_roof_gold", 0, 0, 8, 2),
        *wall_rows("gl_wall_sandstone", 0, 2, 7, 8, ground_floor=False),
        *wall_rows("cn_wall_tonglau", 0, 7, 9, 8, ground_floor=True),
        # Opulent arched upper bays & classical Cantonese balconies
        *win_row("cn_win_arched", [1, 2, 3, 4, 5, 6], 3),
        *win_row("cn_win_balc", [1, 3, 4, 6], 5),
        # Gilded neon & crimson bullion signage
        p("cn_sign_neon_hk_1x2", 0, 3),
        p("cn_sign_neon_hk_1x2", 7, 3),
        p("m023_sign_neon_pawn_2x1", 3, 6),
        p("cn_awning_red_2x1", 1, 7),
        p("cn_sign_gold_red_2x1", 3, 7),
        p("cn_awning_red_2x1", 5, 7),
        # Ground jewelry display arcades & crimson double entrance (y=8)
        p("cn_prop_arcade_col_1x1", 0, 8),
        p("cn_win_shop_2x1", 1, 8),
        p("cn_door_crimson_2x1", 3, 8),
        p("cn_win_shop_2x1", 5, 8),
        p("cn_prop_arcade_col_1x1", 7, 8),
    ]
    buildings.append({
        "id": "m023_09_gold_jewelry_arcade",
        "nameKo": "금은방·보석 아케이드 상가",
        "nameEn": "Nathan Road Gold & Jewelry Arcade Shop",
        "category": "commercial",
        "style": "hk_jewelry_arcade",
        "interior": "jewelry_shop",
        "width": 8, "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["홍콩", "금은방", "보석상", "네이선로드", "아케이드", "gold", "jewelry", "arcade", "hong-kong"],
        "stamps": b09_stamps,
    })

    # 10. Wet-market corner tong-lau (9x8)
    b10_stamps = [
        deck_block("cn_deck_conc", 0, 0, 9, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 8, 9, ground_floor=True),
        # Rooftop shack + solar + tank
        p("m023_prop_rooftop_shack_2x2", 1, 0),
        p("cn_prop_solar_2x1", 4, 0),
        p("cn_prop_tank", 7, 0),
        p("cn_prop_hvac", 6, 1),
        # Tenement flats above bustling wet market
        *win_row("m023_win_caged_balc_1x1", [1, 2, 4, 5, 7], 3),
        *win_row("cn_win_balc", [1, 3, 5, 7], 5),
        # Continuous alternating market stall awnings + vertical neon
        p("cn_sign_neon_teal_1x2", 0, 3),
        p("cn_sign_neon_hk_1x2", 8, 3),
        p("cn_awning_red_2x1", 1, 6),
        p("cn_awning_teal_2x1", 3, 6),
        p("cn_awning_red_2x1", 5, 6),
        p("cn_awning_teal_2x1", 7, 6),
        # Ground wet-market shutter stall + qilou entrance + fish/produce window (y=7)
        p("cn_prop_arcade_col_1x1", 0, 7),
        p("cn_door_shutter_2x1", 1, 7),
        p("cn_prop_arcade_col_1x1", 3, 7),
        p("m023_door_qilou_arch_2x1", 4, 7),
        p("cn_prop_arcade_col_1x1", 6, 7),
        p("cn_win_shop_2x1", 7, 7),
    ]
    buildings.append({
        "id": "m023_10_wet_market_corner",
        "nameKo": "홍콩 재래시장 코너 통라우",
        "nameEn": "Hong Kong Wet-Market Corner Tong-Lau",
        "category": "commercial",
        "style": "hk_wet_market",
        "interior": "market",
        "width": 9, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}, {"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["홍콩", "재래시장", "시장", "코너", "통라우", "wet-market", "market", "tong-lau", "kowloon"],
        "stamps": b10_stamps,
    })

    # 11. Retro Cantonese cinema (10x10)
    b11_stamps = [
        # Broad auditorium body (roof y=2..3 at outer flanks, walls y=4..9)
        deck_block("cn_deck_tile", 0, 2, 10, 2),
        *wall_rows("cn_wall_tonglau", 0, 4, 10, 10, ground_floor=True),
        # Raised Streamline Moderne central projection tower (x=2..7, roof y=0..1, walls y=2..4)
        deck_block("cn_deck_conc", 2, 0, 6, 2),
        *wall_rows("gl_wall_civic_white", 2, 2, 5, 6, ground_floor=False),
        # Grounded rooftop cooling tower & cinema aerial on tower roof
        p("gl_prop_cooling_tower_2x2", 4, 0),
        p("gl_prop_antenna", 2, 0),
        p("cn_prop_hvac", 6, 1),
        # Retro theater ribbon glazing & flanking arch windows
        *win_row("cn_win_ribbon", [3, 4, 5, 6], 3),
        *win_row("cn_win_ribbon", [2, 3, 4, 5, 6, 7], 5),
        *win_row("cn_win_arched", [1, 8], 5),
        # Giant twin cinema marquees & flanking tall neon blades
        p("m023_sign_neon_hk_tall_1x3", 0, 4),
        p("m023_sign_neon_hk_tall_1x3", 9, 4),
        p("cn_sign_gold_red_2x1", 4, 6),
        p("m023_sign_canton_marquee_3x1", 2, 7),
        p("m023_sign_canton_marquee_3x1", 5, 7),
        # Grand theater lobby entrances & movie-poster showcases (y=9)
        p("cn_prop_arcade_col_1x1", 0, 9),
        p("cn_win_shop_2x1", 1, 9),
        p("gl_door_terminal_2x1", 3, 9),
        p("cn_door_crimson_2x1", 5, 9),
        p("cn_win_shop_2x1", 7, 9),
        p("cn_prop_arcade_col_1x1", 9, 9),
    ]
    buildings.append({
        "id": "m023_11_retro_canton_cinema",
        "nameKo": "레트로 광둥 대극장·시네마",
        "nameEn": "Retro Cantonese Grand Cinema",
        "category": "entertainment",
        "style": "hk_retro_cinema",
        "interior": "cinema",
        "width": 10, "height": 10,
        "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1}, {"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["홍콩", "광둥", "극장", "시네마", "영화관", "네온", "cinema", "theater", "retro", "cantonese", "neon"],
        "stamps": b11_stamps,
    })

    # 12. Mahjong parlor building (7x10)
    b12_stamps = [
        deck_block("cn_deck_conc", 0, 0, 7, 2),
        *wall_rows("cn_wall_xiaoqu", 0, 2, 7, 7, ground_floor=False),
        *wall_rows("cn_wall_shikumen", 0, 7, 10, 7, ground_floor=True),
        # Grounded rooftop utilities
        p("cn_prop_tank", 1, 0),
        p("cn_prop_hvac", 4, 0),
        p("cn_prop_hvac", 5, 1),
        # Glowing night-owl parlor windows
        *win_row("cn_win_casement_lit", [1, 2, 4, 5], 3),
        *win_row("cn_win_balc", [1, 3, 5], 5),
        *win_row("cn_win_casement_lit", [2, 4], 7),
        # Heavy double-sided Mong Kok neon signage & red lanterns
        p("m023_sign_neon_hk_tall_1x3", 0, 2),
        p("m023_sign_neon_hk_tall_1x3", 6, 3),
        p("cn_sign_gold_red_2x1", 2, 6),
        p("cn_prop_lanterns_2x1", 0, 8),
        p("m023_sign_canton_marquee_3x1", 2, 8),
        p("cn_prop_lanterns_2x1", 5, 8),
        # Ground crimson club entrance (y=9)
        p("cn_prop_arcade_col_1x1", 0, 9),
        p("cn_door_crimson_2x1", 2, 9),
        p("cn_win_shop_2x1", 4, 9),
        p("cn_prop_arcade_col_1x1", 6, 9),
    ]
    buildings.append({
        "id": "m023_12_mahjong_parlor",
        "nameKo": "홍콩 마작관 네온 빌딩",
        "nameEn": "Kowloon Mahjong Parlor Neon Building",
        "category": "entertainment",
        "style": "hk_neon_parlor",
        "interior": "mahjong_parlor",
        "width": 7, "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}],
        "tags": ["홍콩", "구룡", "마작관", "마작", "네온", "유흥", "mahjong", "parlor", "neon", "kowloon"],
        "stamps": b12_stamps,
    })

    # 13. Electronics alley shophouse (7x9)
    b13_stamps = [
        deck_block("gl_deck_steel", 0, 0, 7, 2),
        *wall_rows("cn_wall_xiaoqu", 0, 2, 9, 7, ground_floor=True),
        # Grounded rooftop comms dish, aerial & AC units
        p("cn_prop_sat_dish", 1, 0),
        p("gl_prop_antenna", 3, 0),
        p("cn_prop_hvac", 5, 0),
        p("cn_prop_hvac", 4, 1),
        # Upper computer-mall ribbon glazing & caged windows
        *win_row("cn_win_ribbon", [1, 2, 3, 4, 5], 3),
        *win_row("m023_win_caged_balc_1x1", [1, 3, 5], 5),
        *win_row("cn_win_casement_lit", [2, 4], 5),
        # Cyan/teal electronics neon signage & cool awnings
        p("cn_sign_neon_teal_1x2", 0, 3),
        p("cn_sign_neon_teal_1x2", 6, 3),
        p("cn_sign_gold_red_2x1", 2, 6),
        p("gl_awning_blue_2x1", 1, 7),
        p("cn_awning_teal_2x1", 4, 7),
        # Ground electronics shopfront & parts shutter bay (y=8)
        p("cn_prop_arcade_col_1x1", 0, 8),
        p("cn_door_shop_2x1", 1, 8),
        p("cn_win_shop_2x1", 3, 8),
        p("cn_door_shutter_2x1", 5, 8),
    ]
    buildings.append({
        "id": "m023_13_electronics_alley_shop",
        "nameKo": "삼수이포 전자골목 상가",
        "nameEn": "Sham Shui Po Electronics Alley Shophouse",
        "category": "commercial",
        "style": "hk_electronics_shop",
        "interior": "electronics_shop",
        "width": 7, "height": 9,
        "doorEvents": [{"x": 1, "y": 8, "w": 2, "h": 1}],
        "tags": ["홍콩", "삼수이포", "전자상가", "컴퓨터", "통라우", "electronics", "sham-shui-po", "shophouse", "tech"],
        "stamps": b13_stamps,
    })

    # 14. Caged-balcony tenement tower (8x12)
    b14_stamps = [
        deck_block("cn_deck_conc", 0, 0, 8, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 12, 8, ground_floor=True),
        # Grounded rooftop shack, twin water tanks & condenser
        p("m023_prop_rooftop_shack_2x2", 1, 0),
        p("cn_prop_tank", 4, 0),
        p("cn_prop_tank", 6, 0),
        p("cn_prop_hvac", 5, 1),
        # Iconic Kowloon wall-to-wall caged-balcony grid across 4 upper floors
        *win_row("m023_win_caged_balc_1x1", [1, 2, 4, 5, 6], 3),
        *win_row("m023_win_caged_balc_1x1", [1, 3, 5, 6], 5),
        *win_row("cn_win_casement_lit", [2, 4], 5),
        *win_row("m023_win_caged_balc_1x1", [1, 2, 3, 5, 6], 7),
        *win_row("cn_win_balc", [1, 3, 4, 6], 9),
        # Lower shop signage & awnings
        p("cn_sign_neon_teal_1x2", 0, 6),
        p("cn_sign_neon_hk_1x2", 7, 7),
        p("cn_awning_teal_2x1", 1, 10),
        p("cn_awning_red_2x1", 5, 10),
        # Ground shop shutter, stairwell entry & arched qilou shop (y=11)
        p("cn_prop_arcade_col_1x1", 0, 11),
        p("cn_door_shutter_2x1", 1, 11),
        p("cn_door_apt_1x1", 3, 11),
        p("cn_prop_arcade_col_1x1", 4, 11),
        p("m023_door_qilou_arch_2x1", 5, 11),
        p("cn_prop_arcade_col_1x1", 7, 11),
    ]
    buildings.append({
        "id": "m023_14_caged_balcony_tenement",
        "nameKo": "철창 발코니 통라우 아파트",
        "nameEn": "Kowloon Caged-Balcony Tenement Tower",
        "category": "residential",
        "style": "hk_caged_tenement",
        "interior": "apartment",
        "width": 8, "height": 12,
        "doorEvents": [{"x": 3, "y": 11, "w": 1, "h": 1}, {"x": 5, "y": 11, "w": 2, "h": 1}],
        "tags": ["홍콩", "구룡", "철창", "발코니", "아파트", "통라우", "caged-balcony", "tenement", "kowloon", "tong-lau"],
        "stamps": b14_stamps,
    })

    # 15. Laundry & tailor tong-lau (6x8)
    b15_stamps = [
        deck_block("cn_deck_garden", 0, 0, 6, 2),
        *wall_rows("gl_wall_civic_white", 0, 2, 6, 6, ground_floor=False),
        *wall_rows("cn_wall_tonglau", 0, 6, 8, 6, ground_floor=True),
        # Rooftop solar heater & AC unit on garden deck
        p("cn_prop_solar_2x1", 1, 0),
        p("cn_prop_hvac", 4, 0),
        # Crisp Wan Chai tailor loft windows + hanging-laundry caged balconies
        *win_row("cn_win_casement", [1, 4], 3),
        *win_row("cn_win_casement_lit", [2, 3], 3),
        *win_row("m023_win_caged_balc_1x1", [1, 2, 3, 4], 5),
        # Tailor plaque, neon blade & crisp blue awning
        p("cn_sign_neon_teal_1x2", 0, 3),
        p("cn_sign_gold_red_2x1", 1, 6),
        p("gl_awning_blue_2x1", 3, 6),
        # Ground tailor & laundry arcade (y=7)
        p("cn_prop_arcade_col_1x1", 0, 7),
        p("m023_door_qilou_arch_2x1", 1, 7),
        p("cn_win_shop_2x1", 3, 7),
        p("cn_prop_arcade_col_1x1", 5, 7),
    ]
    buildings.append({
        "id": "m023_15_laundry_tailor_tonglau",
        "nameKo": "완차이 세탁소·양복점 통라우",
        "nameEn": "Wan Chai Laundry & Bespoke Tailor Tong-Lau",
        "category": "commercial",
        "style": "hk_tonglau",
        "interior": "tailor_shop",
        "width": 6, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["홍콩", "완차이", "세탁소", "양복점", "테일러", "통라우", "laundry", "tailor", "wan-chai", "tong-lau"],
        "stamps": b15_stamps,
    })

    # 16. Rooftop-shack Kowloon walkup (6x10)
    b16_stamps = [
        deck_block("cn_deck_conc", 0, 0, 6, 2),
        *wall_rows("cn_wall_hutong", 0, 2, 7, 6, ground_floor=False),
        *wall_rows("cn_wall_tonglau", 0, 7, 10, 6, ground_floor=True),
        # Twin grounded corrugated-tin rooftop shacks (`天台屋`) + satellite dish
        p("m023_prop_rooftop_shack_2x2", 1, 0),
        p("m023_prop_rooftop_shack_2x2", 3, 0),
        p("cn_prop_sat_dish", 5, 0),
        # Weathered tenement windows & balconies
        *win_row("m023_win_caged_balc_1x1", [1, 2, 3, 4], 3),
        *win_row("cn_win_casement_lit", [1, 3], 5),
        *win_row("m023_win_caged_balc_1x1", [2, 4], 5),
        *win_row("cn_win_balc", [1, 2, 3, 4], 7),
        # Neighbourhood neon & twin shop awnings
        p("cn_sign_neon_hk_1x2", 0, 5),
        p("cn_awning_red_2x1", 1, 8),
        p("cn_awning_teal_2x1", 3, 8),
        # Ground shutter shop + walkup stairwell entry (y=9)
        p("cn_prop_arcade_col_1x1", 0, 9),
        p("cn_door_shutter_2x1", 1, 9),
        p("cn_door_apt_1x1", 3, 9),
        p("cn_win_casement_lit", 4, 9),
        p("cn_prop_arcade_col_1x1", 5, 9),
    ]
    buildings.append({
        "id": "m023_16_rooftop_shack_walkup",
        "nameKo": "옥상 천대옥 구룡 워크업",
        "nameEn": "Rooftop-Shack Kowloon Walkup",
        "category": "residential",
        "style": "hk_rooftop_shack",
        "interior": "apartment",
        "width": 6, "height": 10,
        "doorEvents": [{"x": 1, "y": 9, "w": 2, "h": 1}, {"x": 3, "y": 9, "w": 1, "h": 1}],
        "tags": ["홍콩", "구룡", "천대옥", "옥상집", "워크업", "통라우", "rooftop-shack", "kowloon", "walkup", "tong-lau"],
        "stamps": b16_stamps,
    })

    # 17. Pastel Guangzhou qilou row (10x8)
    b17_stamps = [
        *sloped_roof_block("cn_roof_grey", 0, 0, 10, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 8, 10, ground_floor=True),
        # Rhythmic 3-bay Lingnan Qilou arched windows & balconies
        *win_row("cn_win_arched", [1, 2, 4, 5, 7, 8], 3),
        *win_row("cn_win_balc", [1, 2, 4, 5, 7, 8], 5),
        # Hanging silk lanterns, gold shop plaque & pastel teal neon blades
        p("cn_sign_neon_teal_1x2", 0, 3),
        p("cn_sign_neon_teal_1x2", 9, 3),
        p("cn_prop_lanterns_2x1", 1, 6),
        p("cn_sign_gold_red_2x1", 4, 6),
        p("cn_prop_lanterns_2x1", 7, 6),
        # Full colonnaded Lingnan Qilou ground arcade (y=7)
        p("cn_prop_arcade_col_1x1", 0, 7),
        p("m023_door_qilou_arch_2x1", 1, 7),
        p("cn_prop_arcade_col_1x1", 3, 7),
        p("cn_win_shop_2x1", 4, 7),
        p("cn_prop_arcade_col_1x1", 6, 7),
        p("m023_door_qilou_arch_2x1", 7, 7),
        p("cn_prop_arcade_col_1x1", 9, 7),
    ]
    buildings.append({
        "id": "m023_17_guangzhou_pastel_qilou",
        "nameKo": "광저우 파스텔 기루 연립상가",
        "nameEn": "Pastel Guangzhou Qilou Colonnade Row",
        "category": "commercial",
        "style": "guangzhou_qilou",
        "interior": "shophouse",
        "width": 10, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}, {"x": 7, "y": 7, "w": 2, "h": 1}],
        "tags": ["광저우", "광둥", "기루", "파스텔", "아케이드", "상가", "guangzhou", "qilou", "lingnan", "pastel", "arcade"],
        "stamps": b17_stamps,
    })

    # 18. 24h noodle & congee block (7x6)
    b18_stamps = [
        deck_block("cn_deck_conc", 0, 0, 7, 2),
        *wall_rows("cn_wall_tonglau", 0, 2, 6, 7, ground_floor=True),
        # Grounded rooftop tank & kitchen exhaust condensers
        p("cn_prop_tank", 1, 0),
        p("cn_prop_hvac", 3, 0),
        p("cn_prop_hvac", 5, 0),
        # Warm 24h upstairs dining room windows
        *win_row("cn_win_casement_lit", [1, 2, 4, 5], 3),
        # Bright late-night neon marquee, flanking blades & red awning
        p("cn_sign_neon_hk_1x2", 0, 2),
        p("cn_sign_neon_teal_1x2", 6, 2),
        p("m023_sign_canton_marquee_3x1", 1, 4),
        p("cn_awning_red_2x1", 4, 4),
        # Ground 24h noodle shop entrance & steamy showcase window (y=5)
        p("cn_prop_arcade_col_1x1", 0, 5),
        p("cn_door_shop_2x1", 1, 5),
        p("cn_prop_arcade_col_1x1", 3, 5),
        p("cn_win_shop_2x1", 4, 5),
        p("cn_prop_arcade_col_1x1", 6, 5),
    ]
    buildings.append({
        "id": "m023_18_noodle_congee_24h",
        "nameKo": "24시간 완탕면·죽 전문점",
        "nameEn": "24h Hong Kong Wonton Noodle & Congee Block",
        "category": "dining",
        "style": "hk_diner_24h",
        "interior": "noodle_shop",
        "width": 7, "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["홍콩", "완탕면", "국수", "죽집", "24시간", "야식", "noodle", "congee", "24h", "wonton", "hong-kong"],
        "stamps": b18_stamps,
    })

    # 19. Neon karaoke & arcade tong-lau (9x11)
    b19_stamps = [
        deck_block("gl_deck_steel", 0, 0, 9, 2),
        *wall_rows("cn_wall_glass", 0, 2, 6, 9, ground_floor=False),
        *wall_rows("cn_wall_xiaoqu", 0, 6, 11, 9, ground_floor=True),
        # Grounded rooftop stair penthouse, cooling tower & antenna
        p("gl_prop_penthouse_2x2", 1, 0),
        p("gl_prop_cooling_tower_2x2", 6, 0),
        p("gl_prop_antenna", 4, 0),
        # Glass KTV lounge floors + bright arcade windows
        *win_row("cn_win_ribbon", [1, 2, 3, 4, 5, 6, 7], 3),
        *win_row("cn_win_ribbon", [1, 2, 3, 4, 5, 6, 7], 5),
        *win_row("cn_win_casement_lit", [1, 3, 5, 7], 7),
        *win_row("cn_win_balc", [2, 4, 6], 7),
        # Towering dual-flank neon blades & layered marquees
        p("m023_sign_neon_hk_tall_1x3", 0, 2),
        p("m023_sign_neon_hk_tall_1x3", 8, 2),
        p("cn_sign_neon_hk_1x2", 0, 7),
        p("cn_sign_neon_teal_1x2", 8, 7),
        p("cn_sign_gold_red_2x1", 1, 9),
        p("m023_sign_canton_marquee_3x1", 3, 9),
        p("cn_sign_gold_red_2x1", 6, 9),
        # Ground dual arcade/karaoke entrances (y=10)
        p("cn_prop_arcade_col_1x1", 0, 10),
        p("cn_door_shop_2x1", 1, 10),
        p("cn_win_shop_2x1", 3, 10),
        p("gl_door_terminal_2x1", 5, 10),
        p("cn_prop_arcade_col_1x1", 7, 10),
        p("cn_door_apt_1x1", 8, 10),
    ]
    buildings.append({
        "id": "m023_19_neon_karaoke_arcade",
        "nameKo": "홍콩 네온 가라오케·오락실",
        "nameEn": "Hong Kong Neon Karaoke & Arcade Tong-Lau",
        "category": "entertainment",
        "style": "hk_neon_karaoke",
        "interior": "karaoke",
        "width": 9, "height": 11,
        "doorEvents": [{"x": 1, "y": 10, "w": 2, "h": 1}, {"x": 5, "y": 10, "w": 2, "h": 1}],
        "tags": ["홍콩", "가라오케", "노래방", "오락실", "아케이드", "네온", "karaoke", "arcade", "neon", "hong-kong"],
        "stamps": b19_stamps,
    })

    # 20. Flagship Hong Kong corner arcade (11x12)
    b20_stamps = [
        # Broad 11-wide Qilou podium (terrace roofs y=5..6 at x=0..1 and x=9..10, walls y=7..11)
        deck_block("cn_deck_tile", 0, 5, 11, 2),
        *wall_rows("cn_wall_tonglau", 0, 7, 12, 11, ground_floor=True),
        # Rising central flagship heritage tower (x=2..8, roof y=0..1, walls y=2..6)
        deck_block("cn_deck_garden", 2, 0, 7, 2),
        *wall_rows("cn_wall_shikumen", 2, 2, 5, 7, ground_floor=False),
        *wall_rows("cn_wall_tonglau", 2, 5, 7, 7, ground_floor=False),
        # Grounded crown pavilion & rooftop props strictly on solid roof cells
        p("cn_prop_pavilion_2x2", 4, 0),
        p("cn_prop_tank", 2, 0),
        p("gl_prop_antenna", 7, 0),
        p("cn_prop_hvac", 7, 1),
        # Stepped wing terrace props strictly on solid podium terrace cells (y=5..6)
        p("m023_prop_rooftop_shack_2x2", 0, 5),
        p("cn_prop_solar_2x1", 9, 5),
        # Upper tower arched & balcony fenestration
        *win_row("cn_win_arched", [3, 4, 5, 6, 7], 3),
        *win_row("cn_win_balc", [3, 5, 7], 5),
        *win_row("cn_win_casement_lit", [4, 6], 5),
        # Broad podium caged-balcony & colonnade upper floors
        *win_row("m023_win_caged_balc_1x1", [1, 2, 4, 5, 6, 8, 9], 7),
        *win_row("cn_win_balc", [1, 3, 5, 7, 9], 9),
        # Landmark multi-tier Hong Kong neon symphony
        p("m023_sign_neon_hk_tall_1x3", 2, 2),
        p("m023_sign_neon_hk_tall_1x3", 8, 2),
        p("m023_sign_neon_hk_tall_1x3", 0, 7),
        p("m023_sign_neon_hk_tall_1x3", 10, 7),
        p("m023_sign_neon_pawn_2x1", 4, 6),
        p("cn_awning_red_2x1", 1, 10),
        p("m023_sign_canton_marquee_3x1", 4, 10),
        p("cn_awning_teal_2x1", 8, 10),
        # Grand symmetrical Qilou ground arcade (y=11)
        p("cn_prop_arcade_col_1x1", 0, 11),
        p("m023_door_qilou_arch_2x1", 1, 11),
        p("cn_win_shop_2x1", 3, 11),
        p("cn_prop_arcade_col_1x1", 5, 11),
        p("cn_win_shop_2x1", 6, 11),
        p("m023_door_qilou_arch_2x1", 8, 11),
        p("cn_prop_arcade_col_1x1", 10, 11),
    ]
    buildings.append({
        "id": "m023_20_hk_flagship_corner_arcade",
        "nameKo": "홍콩 플래그십 코너 아케이드",
        "nameEn": "Flagship Hong Kong Corner Arcade Emporium",
        "category": "landmark",
        "style": "hk_flagship_arcade",
        "interior": "arcade_emporium",
        "width": 11, "height": 12,
        "doorEvents": [{"x": 1, "y": 11, "w": 2, "h": 1}, {"x": 8, "y": 11, "w": 2, "h": 1}],
        "tags": ["홍콩", "플래그십", "코너아케이드", "랜드마크", "통라우", "기루", "네온", "hong-kong", "flagship", "landmark", "qilou", "arcade"],
        "stamps": b20_stamps,
    })

    # Sanity-check requested counts & dimensions (widths 5..11, heights 6..12)
    assert len(buildings) == 20
    for b in buildings:
        w, h = b["width"], b["height"]
        assert 5 <= w <= 11, f"{b['id']}: width {w} outside 5..11"
        assert 6 <= h <= 12, f"{b['id']}: height {h} outside 6..12"
    return buildings


def main() -> None:
    created_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Verified {len(created_parts)} bespoke parts: {', '.join(created_parts)}")
    buildings = build_20_buildings()
    manifest = build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)
    print(
        f"[{PACK_ID}] DONE: count={manifest['count']}, "
        f"uniqueTilesInPack={manifest['uniqueTilesInPack']}, "
        f"bespokeParts={len(created_parts)}"
    )


if __name__ == "__main__":
    main()
