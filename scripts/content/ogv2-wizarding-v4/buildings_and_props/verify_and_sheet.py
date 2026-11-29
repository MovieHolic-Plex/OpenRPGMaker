#!/usr/bin/env python3
"""Build all 12 Track 4 sprites, run strict palette/alpha/stray/door verification, and render 2x _sheet.png."""

from __future__ import annotations

from collections import deque
from PIL import Image

from common import ALLOWED_RGB, OUT_DIR, c, h2d
from build_outdoor_buildings import build_all_outdoor_buildings
from build_indoor_props import build_all_indoor_props

SPECS = [
    # Outdoor buildings (name, w, h, door_dx, door_w, bg_kind)
    ("wz-v2-bld-honeydukes.png", 96, 96, 2, 2, "snow_village"),
    ("wz-v2-bld-joke-shop.png", 80, 96, 2, 1, "snow_village"),
    ("wz-v2-bld-tome-scroll-shop.png", 80, 96, 2, 1, "snow_village"),
    ("wz-v2-bld-greenhouse.png", 96, 96, 2, 2, "grass_grounds"),
    ("wz-v2-bld-hagrid-hut.png", 80, 80, 2, 1, "grass_grounds"),
    ("wz-v2-bld-three-broomsticks.png", 112, 112, 3, 1, "snow_village"),
    # Indoor furniture outliers
    ("wz-v2-in-candy-shelves.png", 48, 48, None, None, "stone_floor"),
    ("wz-v2-in-candy-table.png", 48, 32, None, None, "stone_floor"),
    ("wz-v2-in-infirmary-bed.png", 32, 48, None, None, "stone_floor"),
    ("wz-ogv2-house-hourglass-pedestal.png", 48, 48, None, None, "stone_floor"),
    ("wz-ogv2-floating-candelabra-hearth.png", 48, 48, None, None, "stone_floor"),
    ("wz-ogv2-sorting-lectern-owl.png", 48, 48, None, None, "stone_floor"),
]


def count_connected_components(im: Image.Image) -> list[int]:
    """Return sizes of all 8-connected opaque pixel components."""
    w, h = im.size
    px = im.load()
    seen = [[False] * w for _ in range(h)]
    sizes: list[int] = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0 and not seen[y][x]:
                q = deque([(x, y)])
                seen[y][x] = True
                sz = 0
                while q:
                    cx, cy = q.popleft()
                    sz += 1
                    for ny in range(max(0, cy - 1), min(h, cy + 2)):
                        for nx in range(max(0, cx - 1), min(w, cx + 2)):
                            if not seen[ny][nx] and px[nx, ny][3] > 0:
                                seen[ny][nx] = True
                                q.append((nx, ny))
                sizes.append(sz)
    sizes.sort(reverse=True)
    return sizes


def verify_all() -> None:
    print(f"{'Filename':40s} {'Size':10s} {'PV':>4s} {'AV':>4s} {'#000':>5s} {'Comps':>6s} {'Door':>12s}")
    print("-" * 88)
    for fname, exp_w, exp_h, door_dx, door_w, _ in SPECS:
        path = OUT_DIR / fname
        assert path.exists(), f"Missing output file: {path}"
        im = Image.open(path)
        assert im.mode == "RGBA", f"{fname}: expected RGBA, got {im.mode}"
        assert im.size == (exp_w, exp_h), f"{fname}: expected {(exp_w, exp_h)}, got {im.size}"

        px = im.load()
        pv = 0
        av = 0
        blk = 0
        y0_opaque = 0
        for y in range(exp_h):
            for x in range(exp_w):
                r, g, b, a = px[x, y]
                if a not in (0, 255):
                    av += 1
                if a > 0:
                    if (r, g, b) == (0, 0, 0):
                        blk += 1
                    if (r, g, b) not in ALLOWED_RGB:
                        pv += 1
                    if y == 0:
                        y0_opaque += 1

        comps = count_connected_components(im)
        assert pv == 0, f"{fname}: {pv} off-palette pixels!"
        assert av == 0, f"{fname}: {av} semi-transparent pixels!"
        assert blk == 0, f"{fname}: {blk} pure #000000 pixels!"
        assert y0_opaque == 0, f"{fname}: {y0_opaque} pixels touching y=0!"
        assert len(comps) == 1, f"{fname}: detached floating pixels detected! Component sizes={comps}"

        door_str = "-"
        if door_dx is not None and door_w is not None:
            dx0 = door_dx * 16
            dx1 = (door_dx + door_w) * 16 - 1
            dy0 = exp_h - 16
            dy1 = exp_h - 1
            door_opaque = sum(
                1 for yy in range(dy0, dy1 + 1) for xx in range(dx0, dx1 + 1) if px[xx, yy][3] == 255
            )
            expected_area = (dx1 - dx0 + 1) * 16
            assert door_opaque == expected_area, (
                f"{fname}: door bottom tile region [{dx0}..{dx1}, {dy0}..{dy1}] not solid ({door_opaque}/{expected_area})"
            )
            door_str = f"x={dx0}..{dx1} OK"

        print(f"{fname:40s} {f'{exp_w}x{exp_h}':10s} {pv:4d} {av:4d} {blk:5d} {len(comps):6d} {door_str:>12s}")


def _fill_ground_patch(im: Image.Image, x0: int, y0: int, w: int, h: int, kind: str) -> None:
    px = im.load()
    for dy in range(h):
        for dx in range(w):
            hv = h2d(dx // 2, dy // 2, 901)
            if kind == "snow_village":
                # Wintry snow-dusted cobblestone & grass border
                if dy >= h - 22 and (dx // 16 + dy // 16) >= 0:
                    # Cobblestone path along storefront foot
                    if dy % 6 == 0 or (dx + (dy // 6 % 2) * 4) % 8 == 0:
                        col = c("pavement", 2)
                    else:
                        col = c("coolwhite", 3 if hv < 150 else 4)
                else:
                    col = c("coolwhite", 4 if hv > 80 else 3)
                    if hv < 35:
                        col = c("moss", 3)
            elif kind == "grass_grounds":
                # Calm Beodeul meadow grass
                idx = 2 if hv > 90 else (3 if hv > 30 else 1)
                col = c("lawn", idx)
            else:
                # Calm Scottish castle flagstone indoor floor
                if dy % 8 == 0 or (dx + (dy // 8 % 2) * 8) % 16 == 0:
                    col = c("pavement", 1)
                else:
                    col = c("pavement", 3 if hv > 90 else 2)
            px[x0 + dx, y0 + dy] = col


def render_contact_sheet() -> None:
    """
    Render a clean 2x nearest-neighbor contact sheet at:
    tiledata/wizarding-ogv2-v4/buildings_and_props/_sheet.png
    """
    # 1x logical canvas width = 420, height = 396 -> 2x = 840x792
    cw, ch = 432, 376
    sheet_1x = Image.new("RGBA", (cw, ch), c("tarmac", 0))
    spx = sheet_1x.load()

    # Row 1 (Outdoor Row A, y=10): Honeydukes (96x96), Joke Shop (80x96), Tome & Scroll (80x96), Hagrid's Hut (80x80)
    row1 = [
        ("wz-v2-bld-honeydukes.png", 12, 10, 96, 96, 2, 2, "snow_village"),
        ("wz-v2-bld-joke-shop.png", 122, 10, 80, 96, 2, 1, "snow_village"),
        ("wz-v2-bld-tome-scroll-shop.png", 216, 10, 80, 96, 2, 1, "snow_village"),
        ("wz-v2-bld-hagrid-hut.png", 310, 18, 80, 80, 2, 1, "grass_grounds"),
    ]
    # Row 2 (Outdoor Row B, y=122): Greenhouse (96x96), Three Broomsticks (112x112)
    row2 = [
        ("wz-v2-bld-greenhouse.png", 12, 124, 96, 96, 2, 2, "grass_grounds"),
        ("wz-v2-bld-three-broomsticks.png", 124, 116, 112, 112, 3, 1, "snow_village"),
    ]
    # Indoor Props Panel on right of Row 2 + Row 3 (6 props on stone_floor)
    indoor = [
        ("wz-v2-in-candy-shelves.png", 254, 124, 48, 48),
        ("wz-v2-in-candy-table.png", 314, 132, 48, 32),
        ("wz-v2-in-infirmary-bed.png", 374, 124, 32, 48),
        ("wz-ogv2-house-hourglass-pedestal.png", 254, 188, 48, 48),
        ("wz-ogv2-floating-candelabra-hearth.png", 314, 188, 48, 48),
        ("wz-ogv2-sorting-lectern-owl.png", 374, 188, 48, 48),
    ]
    # Also add a bottom strip (y=252..364) showing outdoor buildings on lush green Beodeul lawn too!
    row3_lawn = [
        ("wz-v2-bld-honeydukes.png", 12, 254, 96, 96),
        ("wz-v2-bld-joke-shop.png", 118, 254, 80, 96),
        ("wz-v2-bld-tome-scroll-shop.png", 208, 254, 80, 96),
        ("wz-v2-bld-three-broomsticks.png", 298, 246, 112, 112),
    ]

    for fname, x0, y0, w, h, d_dx, d_w, bg in row1 + row2:
        _fill_ground_patch(sheet_1x, x0 - 4, y0 - 4, w + 8, h + 10, bg)
        spr = Image.open(OUT_DIR / fname)
        sheet_1x.alpha_composite(spr, (x0, y0))
        # Subtle warm amber door-alignment tick bar right below bottom row (y0 + h + 2)
        for dx in range(d_dx * 16, (d_dx + d_w) * 16):
            spx[x0 + dx, y0 + h + 2] = c("yellow", 4)

    for fname, x0, y0, w, h in indoor:
        _fill_ground_patch(sheet_1x, x0 - 4, y0 - 4, w + 8, h + 8, "stone_floor")
        spr = Image.open(OUT_DIR / fname)
        sheet_1x.alpha_composite(spr, (x0, y0))

    for fname, x0, y0, w, h in row3_lawn:
        _fill_ground_patch(sheet_1x, x0 - 3, y0 - 3, w + 6, h + 6, "grass_grounds")
        spr = Image.open(OUT_DIR / fname)
        sheet_1x.alpha_composite(spr, (x0, y0))

    sheet_2x = sheet_1x.resize((cw * 2, ch * 2), Image.Resampling.NEAREST)
    out_sheet = OUT_DIR / "_sheet.png"
    sheet_2x.save(out_sheet)
    print(f"\nSaved 2x contact sheet -> {out_sheet} ({sheet_2x.size[0]}x{sheet_2x.size[1]})")


if __name__ == "__main__":
    build_all_outdoor_buildings()
    build_all_indoor_props()
    verify_all()
    render_contact_sheet()
