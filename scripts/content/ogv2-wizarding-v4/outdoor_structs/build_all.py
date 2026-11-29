#!/usr/bin/env python3
"""Master build, strict verification, and 2x contact-sheet renderer for Wave 3B outdoor_structs."""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

from palette import ALLOWED_RGB, OUT_DIR, PALETTE_PATH
from build_cloister_viaduct_gate_fountain import build_all_masonry
from build_quidditch_carriage_boat import build_all_props_and_quidditch

EXPECTED_SPECS: list[tuple[str, int, int, str]] = [
    ("wz-v2-wall-cloister-h.png", 64, 48, "grass"),
    ("wz-v2-wall-cloister-v.png", 32, 64, "grass"),
    ("wz-v2-prop-viaduct-bridge.png", 64, 48, "water"),
    ("wz-v2-gate-boar-arch.png", 96, 80, "grass"),
    ("wz-v2-prop-thestral-carriage.png", 80, 48, "grass"),
    ("wz-v2-prop-courtyard-fountain.png", 64, 64, "grass"),
    ("wz-v2-qd-tower-crimson.png", 48, 96, "grass"),
    ("wz-v2-qd-tower-emerald.png", 48, 96, "grass"),
    ("wz-v2-qd-tower-cobalt.png", 48, 96, "grass"),
    ("wz-v2-qd-tower-amber.png", 48, 96, "grass"),
    ("wz-v2-qd-goal-hoops.png", 80, 64, "grass"),
    ("wz-v2-prop-magic-boat.png", 32, 48, "water"),
]

GRASS_BG = (0x4C, 0x72, 0x3E, 255)
WATER_BG = (0x1D, 0x2C, 0x3F, 255)
CARD_BG = (0x1E, 0x22, 0x2B, 255)
BORDER_COL = (0x3A, 0x41, 0x52, 255)


def verify_sprite(name: str, exp_w: int, exp_h: int) -> dict:
    p = OUT_DIR / name
    assert p.exists(), f"Missing output PNG: {p}"
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    assert (w, h) == (exp_w, exp_h), f"{name}: expected {exp_w}x{exp_h}, got {w}x{h}"

    px = im.load()
    off_palette = 0
    semi_alpha = 0
    pure_black = 0
    opaque_count = 0
    isolated_dots = 0
    unique_rgb: set[tuple[int, int, int]] = set()

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                semi_alpha += 1
            opaque_count += 1
            rgb = (r, g, b)
            unique_rgb.add(rgb)
            if rgb == (0, 0, 0):
                pure_black += 1
            if rgb not in ALLOWED_RGB:
                off_palette += 1

            # Check 8-connected neighbors to catch stray floating single-pixel dots
            has_nbr = False
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        has_nbr = True
                        break
                if has_nbr:
                    break
            if not has_nbr:
                isolated_dots += 1

    # Specific geometric contracts
    if name == "wz-v2-gate-boar-arch.png":
        blocked = sum(
            1 for y in range(32, 80) for x in range(34, 62) if px[x, y][3] != 0
        )
        assert blocked == 0, f"Boar gate center passage blocked pixels: {blocked}"

    if name == "wz-v2-prop-viaduct-bridge.png":
        holes = sum(
            1 for y in range(16, 32) for x in range(0, 64) if px[x, y][3] != 255
        )
        assert holes == 0, f"Viaduct walkable deck has transparent pixels: {holes}"

    assert off_palette == 0, f"{name}: {off_palette} off-palette pixels!"
    assert semi_alpha == 0, f"{name}: {semi_alpha} semi-transparent pixels!"
    assert pure_black == 0, f"{name}: {pure_black} #000000 pixels!"
    assert isolated_dots == 0, f"{name}: {isolated_dots} isolated floating pixels!"

    return {
        "name": name,
        "size": f"{w}x{h}",
        "opaque_px": opaque_count,
        "colors": len(unique_rgb),
        "pv": off_palette,
        "av": semi_alpha,
        "black_px": pure_black,
        "floating_dots": isolated_dots,
    }


def render_contact_sheet() -> Path:
    """Render crisp 2x contact sheet over grass (#4c723e) & lake water (#1d2c3f), plus tiled checks."""
    scale = 2
    sheet_w = 780
    sheet_h = 696
    sheet = Image.new("RGBA", (sheet_w, sheet_h), CARD_BG)
    draw = ImageDraw.Draw(sheet)

    def paste_2x(im: Image.Image, dst_x: int, dst_y: int, bg_col: tuple[int, int, int, int], pad: int = 8, label: str = "") -> None:
        sw, sh = im.width * scale, im.height * scale
        box_w, box_h = sw + pad * 2, sh + pad * 2
        draw.rectangle([dst_x - 1, dst_y - 1, dst_x + box_w, dst_y + box_h], outline=BORDER_COL, fill=bg_col)
        up = im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (dst_x + pad, dst_y + pad))
        if label:
            draw.text((dst_x, dst_y + box_h + 4), label, fill=(215, 220, 230, 255))

    # Row 1: Cloister-H (single + 2x tiled), Viaduct Bridge (single + 2x tiled on water), Magic Boat (on water)
    im_ch = Image.open(OUT_DIR / "wz-v2-wall-cloister-h.png").convert("RGBA")
    paste_2x(im_ch, 16, 16, GRASS_BG, label="cloister-h (64x48)")

    ch_tiled = Image.new("RGBA", (128, 48))
    ch_tiled.paste(im_ch, (0, 0))
    ch_tiled.paste(im_ch, (64, 0))
    paste_2x(ch_tiled, 180, 16, GRASS_BG, label="cloister-h 2x H-tiled")

    im_vb = Image.open(OUT_DIR / "wz-v2-prop-viaduct-bridge.png").convert("RGBA")
    vb_tiled = Image.new("RGBA", (128, 48))
    vb_tiled.paste(im_vb, (0, 0))
    vb_tiled.paste(im_vb, (64, 0))
    paste_2x(vb_tiled, 468, 16, WATER_BG, label="viaduct-bridge (64x48 x2 on #1d2c3f)")

    # Row 2: Cloister-V (single + 2x N-S wing), Boar Gate, Courtyard Fountain, Thestral Carriage, Magic Boat
    im_cv = Image.open(OUT_DIR / "wz-v2-wall-cloister-v.png").convert("RGBA")
    paste_2x(im_cv, 16, 152, GRASS_BG, label="cloister-v (32x64)")

    # Show extended N-S wing (top 48px roof/buttress body + full 32x64 piece stacked seamlessly!)
    cv_wing = Image.new("RGBA", (32, 112))
    cv_wing.paste(im_cv.crop((0, 0, 32, 48)), (0, 0))
    cv_wing.paste(im_cv, (0, 48))
    paste_2x(cv_wing, 116, 152, GRASS_BG, label="N-S wing")

    im_gate = Image.open(OUT_DIR / "wz-v2-gate-boar-arch.png").convert("RGBA")
    paste_2x(im_gate, 216, 152, GRASS_BG, label="gate-boar-arch (96x80)")

    im_fnt = Image.open(OUT_DIR / "wz-v2-prop-courtyard-fountain.png").convert("RGBA")
    paste_2x(im_fnt, 440, 152, GRASS_BG, label="fountain (64x64)")

    im_boat = Image.open(OUT_DIR / "wz-v2-prop-magic-boat.png").convert("RGBA")
    paste_2x(im_boat, 600, 152, WATER_BG, label="magic-boat (32x48)")

    # Row 3: 4 Quidditch Towers + Goal Hoops + Thestral Carriage
    houses = ["crimson", "emerald", "cobalt", "amber"]
    for idx, h_name in enumerate(houses):
        im_qt = Image.open(OUT_DIR / f"wz-v2-qd-tower-{h_name}.png").convert("RGBA")
        paste_2x(im_qt, 16 + idx * 124, 408, GRASS_BG, label=f"qd-{h_name} (48x96)")

    im_hoops = Image.open(OUT_DIR / "wz-v2-qd-goal-hoops.png").convert("RGBA")
    paste_2x(im_hoops, 520, 380, GRASS_BG, label="qd-goal-hoops (80x64)")

    im_car = Image.open(OUT_DIR / "wz-v2-prop-thestral-carriage.png").convert("RGBA")
    paste_2x(im_car, 520, 554, GRASS_BG, label="thestral-carriage (80x48)")

    sheet_path = OUT_DIR / "_sheet.png"
    sheet.save(sheet_path)
    return sheet_path


def main() -> None:
    build_all_masonry()
    build_all_props_and_quidditch()

    print(f"Verified against palette: {PALETTE_PATH} ({len(ALLOWED_RGB)} allowed RGB colors)")
    results = []
    for name, w, h, _bg in EXPECTED_SPECS:
        res = verify_sprite(name, w, h)
        results.append(res)
        print(
            f"  [PASS] {res['name']:34s} {res['size']:7s} "
            f"opaque={res['opaque_px']:4d} cols={res['colors']:2d} "
            f"pv={res['pv']} av={res['av']} black={res['black_px']} float={res['floating_dots']}"
        )

    sheet_path = render_contact_sheet()
    print(f"Contact sheet written to: {sheet_path}")


if __name__ == "__main__":
    main()
