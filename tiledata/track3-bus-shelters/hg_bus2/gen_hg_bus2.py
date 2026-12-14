#!/usr/bin/env python3
"""Generate Modern Hunter-Gate Urban Transit Bus Shelter (hg-bus2-shelter.png, 64x48).

Strict 3/4 orthographic RPG top-down pixel art locked to hunter-gate.json palette.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

BUILDING_GEN_ROOT = "/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab/harness/building-gen"
PALETTE_PATH = f"{BUILDING_GEN_ROOT}/palettes/hunter-gate.json"

sys.path.insert(0, BUILDING_GEN_ROOT)
from building_gen.palette import load_palette, pixel_sha256, verify_part_image  # noqa: E402

OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f"
    "/antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/scratch/track3_bus/hg_bus2"
)
SPRITE_PATH = OUT_DIR / "hg-bus2-shelter.png"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"

W, H = 64, 48


def set_px(buf: np.ndarray, x: int, y: int, rgb: tuple[int, int, int], alpha: int = 255) -> None:
    if 0 <= x < W and 0 <= y < H:
        buf[y, x, 0] = rgb[0]
        buf[y, x, 1] = rgb[1]
        buf[y, x, 2] = rgb[2]
        buf[y, x, 3] = alpha


def fill_rect(
    buf: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    rgb: tuple[int, int, int],
    alpha: int = 255,
) -> None:
    xa = max(0, x0)
    xb = min(W - 1, x1)
    ya = max(0, y0)
    yb = min(H - 1, y1)
    if xa <= xb and ya <= yb:
        buf[ya : yb + 1, xa : xb + 1, 0] = rgb[0]
        buf[ya : yb + 1, xa : xb + 1, 1] = rgb[1]
        buf[ya : yb + 1, xa : xb + 1, 2] = rgb[2]
        buf[ya : yb + 1, xa : xb + 1, 3] = alpha


def hline(buf: np.ndarray, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
    fill_rect(buf, x0, y, x1, y, rgb, 255)


def vline(buf: np.ndarray, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
    fill_rect(buf, x, y0, x, y1, rgb, 255)


def build_sprite() -> tuple[Image.Image, object]:
    pal = load_palette(PALETTE_PATH)
    r = pal.ramps

    ink0, ink1 = r["ink"][0], r["ink"][1]
    st1, st2, st3, st4, st5, st6 = (
        r["steel"][1],
        r["steel"][2],
        r["steel"][3],
        r["steel"][4],
        r["steel"][5],
        r["steel"][6],
    )
    gl0, gl1, gl2, gl3, gl4, gl5, gl6 = r["glass"]
    cw3, cw4, cw5 = r["coolwhite"][3], r["coolwhite"][4], r["coolwhite"][5]
    wh6 = r["white"][6]
    bl0, bl1, bl2, bl3, bl4, bl5 = r["blue"]
    tl3, tl4, tl5 = r["teal"][3], r["teal"][4], r["teal"][5]
    pv0, pv1, pv2, pv3, pv4 = (
        r["pavement"][0],
        r["pavement"][1],
        r["pavement"][2],
        r["pavement"][3],
        r["pavement"][4],
    )
    as0, as1 = r["asphalt"][0], r["asphalt"][1]
    or4, or5 = r["orange"][4], r["orange"][5]
    rd3, rd4 = r["red"][3], r["red"][4]

    buf = np.zeros((H, W, 4), dtype=np.uint8)

    # =========================================================================
    # 1. CLEAN 2PX GROUNDED CONTACT SHADOW (y=43..46) & TRANSIT PLATFORM PAD
    # =========================================================================
    # Main shelter platform contact shadow (2px band at y=43..44, stepping to y=44..45 under bench front)
    hline(buf, 5, 48, 43, ink0)
    hline(buf, 6, 48, 44, as0)
    # Slight forward drop under the bench boarding zone (y=44..45)
    hline(buf, 10, 34, 44, ink0)
    hline(buf, 11, 34, 45, as0)

    # Totem pole 2px grounded contact shadow (x=52..60 -> shadow at y=44..45 + 1px SE step at y=46)
    hline(buf, 53, 60, 44, ink0)
    hline(buf, 53, 60, 45, as0)
    hline(buf, 54, 60, 46, as0)

    # Low-profile granite & steel transit boarding plinth (x=4..48, y=38..42)
    fill_rect(buf, 5, 38, 47, 41, pv2)
    hline(buf, 5, 47, 38, pv3)
    for gx in (12, 20, 28, 36, 44):
        vline(buf, gx, 38, 41, pv1)
        set_px(buf, gx + 1, 38, pv4)
    vline(buf, 4, 38, 42, ink1)
    vline(buf, 48, 38, 42, ink1)
    set_px(buf, 5, 38, pv4)
    # Brushed steel front curb nose with embedded cyan boarding guide LEDs
    hline(buf, 5, 47, 41, st3)
    for lx in (9, 17, 25, 33, 41):
        set_px(buf, lx, 41, gl5)
        set_px(buf, lx + 1, 41, gl6)
    hline(buf, 5, 47, 42, st1)

    # =========================================================================
    # 2. REAR TEMPERED GLASS SCREEN & CANTILEVER COLUMNS (x=5..47, y=17..38)
    #    Inset 3px inside the x=2..49 canopy so the cantilevered roof overhang reads clearly!
    # =========================================================================
    # Left 3/4 tempered glass wind-wing panel (x=4..6, y=17..39)
    fill_rect(buf, 4, 17, 5, 39, gl2)
    vline(buf, 4, 17, 39, st4)  # front sunlit aluminum trim of glass wing
    vline(buf, 5, 18, 38, gl4)  # bright glass edge catchlight
    set_px(buf, 5, 22, gl6)
    set_px(buf, 5, 23, gl5)

    # Rear steel cantilever columns: left (x=6..7), center-left (x=21..22), right (x=45..46)
    fill_rect(buf, 6, 17, 7, 38, st1)
    vline(buf, 7, 17, 38, st2)
    fill_rect(buf, 21, 17, 22, 37, st1)
    vline(buf, 22, 17, 37, st2)
    fill_rect(buf, 45, 17, 46, 38, st1)
    vline(buf, 45, 17, 38, st3)
    vline(buf, 47, 17, 38, ink1)

    # Cantilever bracket gussets under canopy soffit (y=17..18) + recessed soffit LED wash
    hline(buf, 8, 20, 17, gl3)
    hline(buf, 23, 44, 17, gl4)
    set_px(buf, 8, 18, st3)
    set_px(buf, 20, 18, st2)
    set_px(buf, 23, 18, st3)
    set_px(buf, 44, 18, st2)

    # Bottom stainless glass shoe rail (y=36..37)
    hline(buf, 8, 44, 36, st3)
    hline(buf, 8, 44, 37, st1)

    # --- Left Bay: Tinted Tempered Glass Rear Windscreen (x=8..20, y=18..35) ---
    fill_rect(buf, 8, 18, 20, 35, gl1)
    # Distant urban horizon reflection & frosted safety band
    fill_rect(buf, 8, 21, 20, 24, gl2)
    hline(buf, 8, 20, 23, gl3)
    # Crisp diagonal glass reflection streaks
    for d in range(7):
        set_px(buf, 9 + d, 19 + d, gl5 if d < 3 else gl4)
        set_px(buf, 10 + d, 19 + d, gl3)
    for d in range(4):
        set_px(buf, 14 + d, 19 + d, gl4)

    # --- Right-Center Panoramic Bay: Glowing Blue Holographic Gate-Alert Route Map (x=23..44, y=18..35) ---
    # Sapphire & brushed-steel smart display frame
    fill_rect(buf, 23, 18, 44, 35, bl0)
    hline(buf, 23, 44, 18, st3)
    hline(buf, 23, 44, 35, st2)
    vline(buf, 23, 18, 35, st2)
    vline(buf, 44, 18, 35, st2)

    # Glowing blue holographic glass field (x=24..43, y=19..34)
    fill_rect(buf, 24, 19, 43, 34, bl1)
    # Top HUD Header: Hunter Association Gate-Alert & Transit Sector Bar (y=19..20)
    fill_rect(buf, 24, 19, 43, 20, bl3)
    hline(buf, 24, 36, 19, bl4)
    set_px(buf, 25, 19, gl6)
    set_px(buf, 26, 19, wh6)
    set_px(buf, 28, 19, gl5)
    set_px(buf, 29, 19, gl6)
    set_px(buf, 31, 19, cw5)
    set_px(buf, 33, 19, cw4)
    # Alert status badge at top-right of hologram (x=39..42, y=19)
    set_px(buf, 39, 19, or5)
    set_px(buf, 40, 19, rd4)
    set_px(buf, 41, 19, rd4)
    set_px(buf, 42, 19, wh6)

    # Holographic coordinate grid & diagonal Seoul river channel
    for gx in (28, 33, 38):
        vline(buf, gx, 21, 33, bl2)
    for gy in (24, 29):
        hline(buf, 24, 43, gy, bl2)
    for rx in range(24, 44):
        ry = 27 + ((rx - 24) // 7)
        set_px(buf, rx, ry, gl2)
        if rx % 2 == 0 and ry + 1 <= 33:
            set_px(buf, rx, ry + 1, bl2)

    # Upper Cyan Express Transit Line (y=22..23 — completely above bench backrest!)
    hline(buf, 25, 42, 23, gl5)
    set_px(buf, 26, 23, wh6)  # transfer station A
    set_px(buf, 31, 23, wh6)  # transfer station B
    set_px(buf, 36, 23, gl6)  # transfer station C
    set_px(buf, 41, 23, wh6)  # transfer station D

    # Vertical & Lower Loop Teal/Sapphire Transit Lines (visible on unobstructed right side x=33..43!)
    vline(buf, 35, 23, 32, tl4)
    hline(buf, 33, 42, 31, tl5)
    set_px(buf, 35, 31, wh6)
    set_px(buf, 40, 31, gl6)
    # Diagonal connector branch (x=28..31, y=23..26)
    set_px(buf, 29, 24, bl5)
    set_px(buf, 30, 25, gl5)

    # Glowing Gate-Alert Radar Zone on unobstructed right map field (x=37..41, y=25..29)
    # Outer holographic warning halo + glowing core
    hline(buf, 38, 40, 25, rd4)
    hline(buf, 38, 40, 29, rd4)
    vline(buf, 37, 26, 28, rd4)
    vline(buf, 41, 26, 28, rd4)
    fill_rect(buf, 38, 26, 40, 28, rd3)
    set_px(buf, 39, 26, or5)
    set_px(buf, 38, 27, or5)
    set_px(buf, 40, 27, or5)
    set_px(buf, 39, 28, or4)
    set_px(buf, 39, 27, wh6)  # bright portal epicenter

    # Smart Contactless Hunter/Transit Card Reader mounted on right column (x=46..48, y=27..39)
    fill_rect(buf, 46, 27, 48, 39, st2)
    vline(buf, 48, 27, 39, ink1)
    hline(buf, 46, 47, 27, cw4)
    fill_rect(buf, 46, 29, 47, 32, bl2)
    set_px(buf, 46, 30, gl6)
    set_px(buf, 47, 30, gl5)
    set_px(buf, 46, 31, tl5)
    set_px(buf, 47, 31, gl6)

    # =========================================================================
    # 3. BRUSHED STEEL BENCH (x=9..32, y=26..35, pedestal legs to y=40)
    # =========================================================================
    # Cast shadow on shelter platform under the cantilevered bench seat
    fill_rect(buf, 10, 38, 31, 40, pv0)
    hline(buf, 11, 30, 39, as1)

    # Brushed steel pedestal legs (x=12..13, x=20..21, x=28..29, y=35..40)
    for lx in (12, 20, 28):
        vline(buf, lx, 35, 40, st3)
        vline(buf, lx + 1, 35, 40, ink1)
        set_px(buf, lx, 40, st5)

    # Backrest (x=10..31, y=26..28)
    hline(buf, 10, 31, 26, cw5)  # crisp sunlit top metallic edge
    set_px(buf, 10, 26, st4)
    set_px(buf, 31, 26, st3)
    hline(buf, 10, 31, 27, st5)
    hline(buf, 10, 31, 28, st3)
    vline(buf, 10, 26, 28, st2)
    vline(buf, 31, 26, 28, ink1)
    for dx in (17, 24):
        vline(buf, dx, 27, 28, st2)

    # Shadow gap & rear support brackets (y=29)
    hline(buf, 10, 31, 29, st1)
    for sx in (13, 21, 28):
        set_px(buf, sx, 29, st3)

    # 3/4 Top Seat Plane (x=9..32, y=30..33) - 3 ergonomic brushed-steel seats + 4 armrests
    fill_rect(buf, 9, 30, 32, 33, st4)
    hline(buf, 10, 31, 30, cw4)
    hline(buf, 10, 31, 31, st6)
    hline(buf, 10, 31, 32, st5)
    hline(buf, 10, 31, 33, cw4)

    for ax in (9, 17, 24, 32):
        vline(buf, ax, 29, 34, st2)
        set_px(buf, ax, 29, st5)
        set_px(buf, ax, 30, cw4)
    vline(buf, 9, 30, 35, ink1)
    vline(buf, 32, 30, 35, ink1)

    # Rolled front steel edge & underside shadow (y=34..35)
    hline(buf, 10, 31, 34, st3)
    hline(buf, 10, 31, 35, ink1)
    set_px(buf, 17, 34, st1)
    set_px(buf, 24, 34, st1)

    # =========================================================================
    # 4. CANTILEVERED DARK-STEEL & GLASS FLAT 3/4 CANOPY ROOF (x=2..49, y=3..16)
    # =========================================================================
    # y=3: North rear metallic rim (1px chamfered corners at x=2 and x=49)
    hline(buf, 3, 48, 3, ink1)
    hline(buf, 4, 30, 4, st5)
    hline(buf, 31, 47, 4, st4)

    # Roof deck planar body (x=2..49, y=4..11)
    fill_rect(buf, 3, 4, 48, 11, st2)
    vline(buf, 2, 4, 15, ink1)
    vline(buf, 49, 4, 15, ink1)

    # Sunlit left & shaded right structural cantilever edge beams
    vline(buf, 3, 4, 11, st5)
    vline(buf, 4, 4, 11, st4)
    vline(buf, 47, 4, 11, st3)
    vline(buf, 48, 4, 11, st2)

    # 4 Recessed Tempered Glass Skylight Bays on 3/4 Flat Roof Top (y=5..10)
    skylight_bays = [(6, 14), (16, 25), (27, 36), (38, 45)]
    for idx, (bx0, bx1) in enumerate(skylight_bays):
        fill_rect(buf, bx0, 5, bx1, 10, gl1)
        hline(buf, bx0, bx1, 5, st1)
        vline(buf, bx0, 5, 10, st1)
        hline(buf, bx0 + 1, bx1, 10, gl3)
        fill_rect(buf, bx0 + 1, 6, bx1, 9, gl2)
        # Organic varied sky reflection diagonals across glass bays
        offset = 1 if idx % 2 == 0 else 2
        for d in range(4):
            rx = bx0 + offset + d
            ry = 6 + d
            if rx <= bx1 - 1:
                set_px(buf, rx, ry, gl5 if d < 2 else gl4)
            if rx + 1 <= bx1:
                set_px(buf, rx + 1, ry, gl4 if d < 2 else gl3)
        set_px(buf, bx0 + offset, 6, gl6)
        if bx0 + offset + 3 <= bx1:
            set_px(buf, bx0 + offset + 3, 7, gl3)

    # Transverse structural cantilever ribs between glass bays (x=15, 26, 37)
    for rx in (15, 26, 37):
        vline(buf, rx, 4, 11, st4)
        set_px(buf, rx, 4, st5)
        set_px(buf, rx, 11, st3)

    # Sleek Hunter-Gate GPS/Mana transponder pod on rear-left roof beam (x=7..12, y=4)
    hline(buf, 7, 12, 4, st3)
    set_px(buf, 8, 4, gl6)
    set_px(buf, 11, 4, tl5)

    # y=12: Crisp Sunlit Front Metallic Rim (platinum highlight)
    hline(buf, 3, 28, 12, cw5)
    hline(buf, 29, 48, 12, cw4)
    set_px(buf, 3, 12, wh6)
    set_px(buf, 4, 12, wh6)

    # y=13..15: Front Dark-Steel Fascia & Glowing Cyan LED Arrival Display Strip
    fill_rect(buf, 3, 13, 48, 15, st1)
    vline(buf, 3, 13, 15, st3)
    vline(buf, 48, 13, 15, st2)

    # Left Sapphire Route Emblem Plate on Fascia (x=5..10, y=13..15)
    fill_rect(buf, 5, 13, 10, 15, bl3)
    hline(buf, 5, 10, 13, bl4)
    set_px(buf, 6, 14, wh6)
    set_px(buf, 7, 14, gl6)
    set_px(buf, 9, 14, cw5)

    # Recessed Glowing Cyan LED Arrival Display Strip (x=12..46, y=13..15)
    fill_rect(buf, 12, 13, 46, 15, gl0)
    hline(buf, 12, 46, 13, ink0)
    led_y14 = [
        (13, gl6), (14, wh6), (15, gl5),               # Route 402
        (17, tl5), (18, gl6),                          # 2 min
        (21, or5),                                     # Gate alert dot
        (23, gl6), (24, gl5), (25, gl6),               # Route 710
        (27, tl5), (28, tl4),                          # 5 min
        (31, gl6), (32, wh6), (33, gl6), (34, gl5),    # H-EXPRESS
        (37, tl5), (38, gl6),
        (41, bl5), (42, gl5), (43, gl6), (44, tl5),
    ]
    for lx, col in led_y14:
        set_px(buf, lx, 14, col)
    for lx in (13, 14, 18, 23, 25, 32, 33, 38, 43):
        set_px(buf, lx, 15, gl2)

    # y=16: Razor-clean canopy bottom steel trim
    hline(buf, 3, 48, 16, ink1)
    hline(buf, 5, 46, 16, st1)
    set_px(buf, 3, 16, ink1)
    set_px(buf, 48, 16, ink1)

    # =========================================================================
    # 5. VERTICAL ILLUMINATED BUS-STOP TOTEM POLE ON RIGHT (x=52..60, y=5..43)
    # =========================================================================
    # y=5..6: 3/4 Top Metallic Crown & Glowing Cyan Beacon (x=53..59)
    hline(buf, 53, 59, 5, ink1)
    hline(buf, 53, 59, 6, cw5)
    set_px(buf, 52, 6, ink1)
    set_px(buf, 60, 6, ink1)
    set_px(buf, 55, 6, gl6)
    set_px(buf, 56, 6, wh6)
    set_px(buf, 57, 6, gl6)

    # Outer vertical contours & sunlit 3/4 left side bevel (x=52..60)
    vline(buf, 52, 7, 43, ink1)
    vline(buf, 60, 7, 43, ink1)
    vline(buf, 53, 7, 40, st4)

    # Section 1 (y=7..14): Illuminated Sapphire Bus Emblem Sign (x=54..59)
    fill_rect(buf, 54, 7, 59, 14, bl3)
    hline(buf, 54, 59, 7, bl4)
    hline(buf, 54, 59, 14, st2)
    # Mini front-view pixel bus icon (x=55..58, y=8..12)
    fill_rect(buf, 55, 8, 58, 11, wh6)
    fill_rect(buf, 55, 9, 58, 10, gl2)
    set_px(buf, 55, 9, gl5)
    set_px(buf, 55, 11, gl6)
    set_px(buf, 58, 11, gl6)
    hline(buf, 55, 58, 12, bl1)
    set_px(buf, 55, 12, st1)
    set_px(buf, 58, 12, st1)

    # Section 2 (y=15..28): BIS Real-Time Arrival Matrix Display
    fill_rect(buf, 54, 15, 59, 28, st1)
    fill_rect(buf, 54, 16, 59, 27, gl0)
    # Arrival row 1
    set_px(buf, 55, 17, gl6)
    set_px(buf, 56, 17, gl5)
    set_px(buf, 58, 17, or5)
    hline(buf, 55, 58, 18, gl2)
    # Arrival row 2
    set_px(buf, 55, 20, tl5)
    set_px(buf, 56, 20, gl6)
    set_px(buf, 58, 20, tl4)
    hline(buf, 55, 58, 21, gl2)
    # Arrival row 3
    set_px(buf, 55, 23, bl5)
    set_px(buf, 56, 23, gl5)
    set_px(buf, 58, 23, gl6)
    # Bottom Gate status bar
    hline(buf, 55, 58, 26, bl3)
    set_px(buf, 55, 26, rd4)
    set_px(buf, 57, 26, gl6)
    set_px(buf, 58, 26, tl5)

    # Section 3 (y=29..39): Brushed Steel Lower Housing & Illuminated Cyan Spine
    fill_rect(buf, 54, 29, 59, 39, st3)
    vline(buf, 54, 29, 39, st5)
    vline(buf, 59, 29, 39, st2)
    hline(buf, 53, 59, 29, cw4)
    vline(buf, 56, 31, 37, gl6)
    vline(buf, 57, 31, 37, gl4)
    set_px(buf, 56, 31, wh6)
    set_px(buf, 56, 37, tl3)

    # Section 4 (y=40..43): Anchored 3/4 Dark-Steel Plinth
    hline(buf, 52, 60, 40, st4)
    set_px(buf, 52, 40, ink1)
    set_px(buf, 60, 40, ink1)
    fill_rect(buf, 53, 41, 59, 42, st2)
    hline(buf, 53, 57, 41, st3)
    hline(buf, 52, 60, 43, ink1)

    im = Image.fromarray(buf, mode="RGBA")
    return im, pal


def build_preview_4x(sprite: Image.Image, pal: object) -> Image.Image:
    r = pal.ramps
    as1, as2, as3 = r["asphalt"][1], r["asphalt"][2], r["asphalt"][3]

    bg = np.zeros((H, W, 4), dtype=np.uint8)
    bg[:, :, 0] = as2[0]
    bg[:, :, 1] = as2[1]
    bg[:, :, 2] = as2[2]
    bg[:, :, 3] = 255

    # Subtle dark asphalt aggregate texture so contact shadow (ink0/as0) contrasts crisply
    for gy in range(1, H, 5):
        for gx in range((gy * 3) % 7, W, 8):
            set_px(bg, gx, gy, as1)
            if gx + 3 < W and gy + 2 < H:
                set_px(bg, gx + 3, gy + 2, as3)

    canvas = Image.fromarray(bg, mode="RGBA")
    canvas.alpha_composite(sprite)
    return canvas.resize((W * 4, H * 4), resample=Image.Resampling.NEAREST)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sprite, pal = build_sprite()
    sprite.save(SPRITE_PATH)

    report = verify_part_image(SPRITE_PATH, pal)
    if not report.ok:
        raise ValueError(f"verify_part_image FAILED: {report.errors}")
    if report.width != 64 or report.height != 48:
        raise ValueError(f"Expected 64x48, got {report.width}x{report.height}")
    if report.palette_violations != 0:
        raise ValueError(f"palette_violations={report.palette_violations}")
    if report.alpha_violations != 0:
        raise ValueError(f"alpha_violations={report.alpha_violations}")
    if report.pure_black_pixels != 0:
        raise ValueError(f"pure_black_pixels={report.pure_black_pixels}")

    preview = build_preview_4x(sprite, pal)
    preview.save(PREVIEW_PATH)
    if preview.size != (256, 192):
        raise ValueError(f"Expected 256x192 preview, got {preview.size}")

    sha = pixel_sha256(sprite)
    print(
        f"PASS: {SPRITE_PATH.name} ({report.width}x{report.height}) | "
        f"opaque={report.opaque_pixels} | colors={report.unique_colors} | "
        f"pv={report.palette_violations} | av={report.alpha_violations} | "
        f"pure_black={report.pure_black_pixels} | dark0_ratio={report.interior_dark0_ratio:.4f} | "
        f"sha256={sha}"
    )


if __name__ == "__main__":
    main()
