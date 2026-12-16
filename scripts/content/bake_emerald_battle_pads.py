#!/usr/bin/env python3
"""Bake true 1:1 native GBA pixel-art terrain battle pads & sendout pixel starburst.

Eliminates smooth vector CSS border-radius: 50% ellipses from battle scenes so every
pixel on the 240x160 (2x=480x320) battle canvas shares one authentic GBA pixel grid.

Outputs (all exact 1:1 pixel art, displayed 2x nearest-neighbor):
  public/assets/emerald-monster/battle/pads/<biome>-enemy.png  (96x20)
  public/assets/emerald-monster/battle/pads/<biome>-player.png (104x20)
  public/assets/emerald-monster/battle/pads/sendout-burst.png  (144x36, 4x 36x36 frames)
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "public/assets/emerald-monster/battle/pads"

# Palette tuple per biome: (outline, rim_dark, rim_mid, base_shadow, base_mid, base_light, accent_hi, accent_lo)
BIOMES: dict[str, tuple[tuple[int, int, int], ...]] = {
    "grass": (
        (36, 56, 44),    # outline
        (68, 114, 62),   # rim_dark
        (98, 154, 76),   # rim_mid
        (114, 174, 82),  # base_shadow
        (146, 204, 104), # base_mid
        (184, 228, 134), # base_light
        (216, 244, 168), # accent_hi (clover/sunlit tuft)
        (84, 138, 68),   # accent_lo (grass blade)
    ),
    "forest": (
        (28, 46, 38),
        (52, 92, 54),
        (74, 126, 68),
        (88, 142, 76),
        (118, 174, 92),
        (156, 206, 118),
        (192, 232, 146),
        (62, 108, 58),
    ),
    "sand": (
        (78, 56, 40),
        (152, 114, 68),
        (188, 148, 92),
        (206, 170, 110),
        (232, 200, 138),
        (246, 224, 172),
        (252, 242, 208),
        (174, 134, 82),
    ),
    "water": (
        (30, 56, 94),
        (56, 108, 168),
        (78, 146, 208),
        (96, 168, 226),
        (124, 196, 242),
        (166, 222, 250),
        (232, 248, 255),
        (68, 130, 192),
    ),
    "cave": (
        (36, 38, 52),
        (70, 74, 94),
        (96, 102, 124),
        (112, 118, 140),
        (138, 144, 166),
        (168, 174, 194),
        (198, 204, 220),
        (82, 86, 108),
    ),
    "shrine": (
        (46, 44, 74),
        (88, 90, 126),
        (124, 128, 164),
        (146, 152, 186),
        (178, 184, 214),
        (212, 218, 240),
        (244, 226, 168), # subtle gold temple inlay
        (106, 108, 146),
    ),
    "snow": (
        (56, 72, 102),
        (126, 148, 184),
        (166, 188, 218),
        (192, 212, 236),
        (220, 234, 248),
        (242, 248, 255),
        (255, 255, 255),
        (146, 170, 204),
    ),
    "indoor": (
        (48, 56, 70),
        (108, 120, 136),
        (148, 160, 174),
        (174, 186, 198),
        (204, 214, 224),
        (228, 236, 242),
        (248, 250, 252),
        (128, 140, 156),
    ),
}


def make_pad(biome: str, w: int, h: int) -> Image.Image:
    outline, rim_dk, rim_md, b_sh, b_md, b_lt, acc_hi, acc_lo = BIOMES[biome]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()

    cx = (w - 1) / 2.0
    # Top surface ellipse is lifted slightly so the bottom 3px form a solid 3/4 rim lip!
    cy_body = h / 2.0 + 0.3
    rx_outer = w / 2.0 - 1.2
    ry_outer = h / 2.0 - 1.2

    cy_top = h / 2.0 - 1.2
    rx_top = rx_outer - 2.2
    ry_top = ry_outer - 2.1

    def inside_ell(x: int, y: int, cy: float, rx: float, ry: float) -> float:
        return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2

    # First pass: solid stepped ellipse body + 3/4 lip + top sunlit surface
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            d_outer = inside_ell(x, y, cy_body, rx_outer, ry_outer)
            if d_outer > 1.0:
                continue
            mask[y][x] = True
            d_top = inside_ell(x, y, cy_top, rx_top, ry_top)
            if d_top <= 1.0:
                # Top surface with gentle GBA 3-band lighting (top-left lit, bottom-right shaded)
                grad = ((x - cx) / rx_top) * 0.32 + ((y - cy_top) / ry_top) * 0.72
                if d_top > 0.78 and y < cy_top + 1.0:
                    col = b_lt
                elif grad < -0.18:
                    col = b_lt
                elif grad < 0.35:
                    col = b_md
                else:
                    col = b_sh
                # Subtle inner ring for indoor / shrine / water
                if biome == "indoor":
                    if 0.62 <= d_top <= 0.75:
                        col = acc_hi if y < cy_top else rim_md
                    elif 0.10 <= d_top <= 0.18:
                        col = acc_lo
                elif biome == "shrine":
                    if 0.66 <= d_top <= 0.77:
                        col = acc_hi if ((x + y) % 5 != 0) else acc_lo
                    elif ((x - int(cx)) % 14 == 0 or (y - int(cy_top)) % 5 == 0) and d_top < 0.66:
                        col = b_sh
                elif biome == "water":
                    if 0.42 <= d_top <= 0.52 and (x + y * 2) % 6 < 4:
                        col = acc_hi
                    elif 0.14 <= d_top <= 0.22 and (x % 5 < 3):
                        col = b_lt
                elif biome in ("grass", "forest"):
                    # Crisp 2px organic pixel grass tufts & clover dots (non-linear hash, zero diagonal stripes)
                    hval = ((x * 374761393 + y * 668265263) ^ (x * y * 1274126177)) & 0xFFFF
                    hmod = (hval >> 4) % 43
                    if hmod == 0 and d_top < 0.85:
                        col = acc_lo
                    elif hmod == 1 and d_top < 0.76 and y < cy_top + 2:
                        col = acc_hi
                    elif hmod in (2, 3) and d_top < 0.82:
                        col = b_sh
                elif biome == "sand":
                    # Subtle horizontal wind-ripples
                    if (y % 4 == 0) and ((x + y * 3) % 13 < 5) and d_top < 0.82:
                        col = b_sh
                    elif (y % 4 == 1) and ((x + y * 3) % 13 < 4) and d_top < 0.75:
                        col = acc_hi
                elif biome == "cave":
                    hval = ((x * 2654435761 + y * 2246822519) ^ ((x // 2) * 3266489917)) & 0xFFFF
                    hmod = (hval >> 5) % 31
                    if hmod in (0, 1) and d_top < 0.84:
                        col = acc_lo
                    elif hmod == 7 and d_top < 0.76:
                        col = acc_hi
                elif biome == "snow":
                    hval = ((x * 374761393 + y * 668265263) ^ (x * 1597334677)) & 0xFFFF
                    hmod = (hval >> 4) % 37
                    if hmod == 0 and d_top < 0.78:
                        col = acc_hi
                    elif hmod == 5 and d_top < 0.85 and y > cy_top:
                        col = acc_lo
                px[x, y] = (*col, 255)
            else:
                # 3/4 rim lip: lighter on top edge, deeper earthen/stone shade on bottom lip
                col = rim_md if y < cy_body + 1.5 else rim_dk
                px[x, y] = (*col, 255)

    # Second pass: clean 1px dark tinted GBA outer contour (top slightly softer rim_dk, bottom crisp outline)
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                edge_col = outline if y >= cy_body - 0.5 else rim_dk
                px[x, y] = (*edge_col, 255)

    # Soft pixel-stepped ground contact shadow directly under bottom lip (2px max, crisp GBA alpha)
    for x in range(w):
        for y in range(h - 1, -1, -1):
            if mask[y][x]:
                if y + 1 < h and not mask[y + 1][x]:
                    px[x, y + 1] = (*outline, 96)
                break

    return im


def make_sendout_burst() -> Image.Image:
    """4-frame 36x36 crisp GBA pixel Pokeball release starburst (144x36 horizontal strip)."""
    fw, fh = 36, 36
    strip = Image.new("RGBA", (fw * 4, fh), (0, 0, 0, 0))
    white = (255, 255, 255, 255)
    cream = (255, 244, 184, 255)
    coral = (248, 120, 96, 255)
    cyan = (168, 240, 255, 255)

    for fi in range(4):
        frame = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        px = frame.load()
        cx, cy = 18, 18
        if fi == 0:
            # Compact bright core diamond + 4 cardinal spikes
            for y in range(fh):
                for x in range(fw):
                    d = abs(x - cx) + abs(y - cy)
                    if d <= 5:
                        px[x, y] = white
                    elif d <= 8:
                        px[x, y] = cream
            for s in range(6, 12):
                px[cx + s, cy] = cream
                px[cx - s, cy] = cream
                px[cx, cy + s] = cream
                px[cx, cy - s] = cream
        elif fi == 1:
            # Expanding crisp pixel ring + 8 ray bursts
            for y in range(fh):
                for x in range(fw):
                    r = math.hypot(x - cx, y - cy)
                    if r <= 6.5:
                        px[x, y] = white
                    elif 7.5 <= r <= 10.5:
                        px[x, y] = cream
                    elif 10.5 < r <= 12.2:
                        px[x, y] = coral
            for ang in range(0, 360, 45):
                rad = math.radians(ang)
                for dist in range(11, 16):
                    rx = int(round(cx + math.cos(rad) * dist))
                    ry = int(round(cy + math.sin(rad) * dist))
                    if 0 <= rx < fw and 0 <= ry < fh:
                        px[rx, ry] = white if dist < 14 else cream
        elif fi == 2:
            # Hollow expanding sparkle ring + 8 pixel diamonds
            for y in range(fh):
                for x in range(fw):
                    r = math.hypot(x - cx, y - cy)
                    if 10.2 <= r <= 12.8:
                        px[x, y] = white if ((x + y) % 2 == 0) else cream
                    elif 12.8 < r <= 14.2:
                        px[x, y] = coral
            for ang in range(22, 382, 45):
                rad = math.radians(ang)
                sx = int(round(cx + math.cos(rad) * 14))
                sy = int(round(cy + math.sin(rad) * 14))
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = sx + dx, sy + dy
                    if 0 <= nx < fw and 0 <= ny < fh:
                        px[nx, ny] = white if (dx == 0 and dy == 0) else cyan
        else:
            # Dissipating corner twinkle stars
            for ang in range(0, 360, 45):
                rad = math.radians(ang)
                sx = int(round(cx + math.cos(rad) * 15))
                sy = int(round(cy + math.sin(rad) * 15))
                if 1 <= sx < fw - 1 and 1 <= sy < fh - 1:
                    px[sx, sy] = white
                    px[sx + 1, sy] = cream
                    px[sx - 1, sy] = cream
                    px[sx, sy + 1] = cream
                    px[sx, sy - 1] = cream
        strip.paste(frame, (fi * fw, 0))
    return strip


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    qa = Image.new("RGBA", (480, len(BIOMES) * 56 + 96), (26, 32, 44, 255))
    draw = ImageDraw.Draw(qa)
    for i, biome in enumerate(BIOMES):
        en = make_pad(biome, 96, 20)
        pl = make_pad(biome, 104, 20)
        en.save(OUT_DIR / f"{biome}-enemy.png", optimize=True)
        pl.save(OUT_DIR / f"{biome}-player.png", optimize=True)
        y = 10 + i * 56
        draw.text((8, y + 12), biome, fill=(235, 242, 255, 255))
        qa.alpha_composite(en.resize((192, 40), Image.NEAREST), (70, y + 6))
        qa.alpha_composite(pl.resize((208, 40), Image.NEAREST), (268, y + 6))

    burst = make_sendout_burst()
    burst.save(OUT_DIR / "sendout-burst.png", optimize=True)
    y_b = 14 + len(BIOMES) * 56
    draw.text((8, y_b + 24), "burst", fill=(235, 242, 255, 255))
    qa.alpha_composite(burst.resize((288, 72), Image.NEAREST), (70, y_b))
    qa_p = Path("/tmp/derekyu-clean-slate/battle_pads_qa.png")
    qa_p.parent.mkdir(parents=True, exist_ok=True)
    qa.save(qa_p)
    print(f"Baked {len(BIOMES)*2} pixel terrain pads + sendout-burst.png -> {OUT_DIR}")
    print(f"QA sheet -> {qa_p}")


if __name__ == "__main__":
    main()
