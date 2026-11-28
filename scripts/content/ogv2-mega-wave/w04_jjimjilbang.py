#!/usr/bin/env python3
"""Agent 4 of 10 — Korean Jjimjilbang (한국식 찜질방·불가마 사우나) 6 interior sprites.

Pure 1-pass Pillow generator locked strictly to `fable-city.json` (`pv=0, av=0, pure_black=0`).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata" / "modern-city" / "ogv2-wave-all" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


RAMPS = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(arr):
        idx = len(arr) - 1
    return arr[idx]


def put(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def fill_rect(
    im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(im, x, y, col)


# ---------------------------------------------------------------------------
# 1. kr-jjimjil-kiln-dome.png (64x48, 4x3 tiles, wall)
#    Landmark Red-Clay Bulgama Kiln Dome (황토 불가마 돔 화구)
# ---------------------------------------------------------------------------
def build_kiln_dome() -> Image.Image:
    im = Image.new("RGBA", (64, 48), (0, 0, 0, 0))
    cx = 31.5

    # --- 1) Coarse woven hemp floor mat (삼베/멍석 매트) in front (y=40..46) ---
    for y in range(40, 47):
        dy = y - 40
        hw = 13 + dy // 2
        x_left = int(round(cx - hw))
        x_right = int(round(cx + hw))
        for x in range(x_left, x_right + 1):
            if y == 46:
                put(im, x, y, C("straw", 0))
            elif y == 45:
                put(im, x, y, C("straw", 1) if (x + y) % 2 == 0 else C("soil", 1))
            elif x in (x_left, x_right) or y == 40:
                put(im, x, y, C("straw", 1) if x > cx else C("straw", 2))
            else:
                pat = (x + y * 2) % 4
                if pat == 0:
                    col = C("straw", 4)
                elif pat == 1:
                    col = C("cream", 3)
                elif pat == 2:
                    col = C("straw", 3)
                else:
                    col = C("straw", 2)
                # Warm firelight glow in center of mat near doorway
                if abs(x - cx) < 6 and y <= 43:
                    col = C("rooftile", 5) if pat in (0, 1) else C("straw", 4)
                put(im, x, y, col)
        # Woven side fringes on mat
        if y in (41, 43, 45):
            put(im, x_left - 1, y, C("straw", 3))
            put(im, x_right + 1, y, C("straw", 2))

    # --- 2) Curved Beehive / Igloo Red-Clay Bulgama Dome (y=4..39, x=5..58) ---
    def dome_half_w(y: int) -> float:
        if y < 4:
            return 0.0
        if y <= 33:
            prog = min(1.0, (y - 3.5) / 29.5)
            return 6.5 + 20.0 * math.sin(prog * (math.pi / 2.0))
        return 26.5

    def dome_y_bot(x: int) -> int:
        nx = (x - cx) / 26.5
        if abs(nx) > 1.0:
            return 34
        return int(round(34.5 + 4.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    dome_mask: set[tuple[int, int]] = set()
    for y in range(4, 40):
        hw = dome_half_w(y)
        for x in range(int(math.ceil(cx - hw)), int(math.floor(cx + hw)) + 1):
            if y <= dome_y_bot(x):
                dome_mask.add((x, y))

    for (x, y) in dome_mask:
        is_edge = (
            (x - 1, y) not in dome_mask
            or (x + 1, y) not in dome_mask
            or (x, y - 1) not in dome_mask
            or (x, y + 1) not in dome_mask
        )
        nx = (x - cx) / 26.5
        ny = (y - 22.0) / 18.0
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.35)))
        # Top-left warm directional light
        lum = -0.55 * nx - 0.58 * ny + 0.60 * nz

        yb = dome_y_bot(x)
        # Lower stone foundation skirt (3px high along curved base)
        if y >= yb - 2:
            if is_edge:
                put(im, x, y, C("stone", 0) if x > cx else C("stone", 1))
            else:
                joint = (x + (y % 2) * 3) % 5 == 0 or y == yb - 2
                if joint:
                    put(im, x, y, C("stone", 1))
                else:
                    s_idx = max(2, min(5, int(round(3.3 + lum * 2.2))))
                    put(im, x, y, C("stone", s_idx) if (x + y) % 3 else C("flagstone", min(4, s_idx)))
            continue

        if is_edge:
            if y < 12 and x < cx:
                put(im, x, y, C("brick", 1))
            elif x < cx - 8:
                put(im, x, y, C("brick", 1))
            else:
                put(im, x, y, C("brick", 0) if (x + y) % 2 == 0 else C("cha", 0))
            continue

        # 3/4 curved horizontal clay-brick courses
        curve_drop = int(round(2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        yc = y - curve_drop
        course = yc // 4
        in_course = yc % 4
        brick_id = (x + (course % 2) * 3) // 6
        is_vjoint = (x + (course % 2) * 3) % 6 == 0
        is_hjoint = in_course == 0

        # Subtle brick-to-brick terracotta/ochre variation
        b_hash = (course * 37 + brick_id * 23) % 6
        ramp_choice = "rooftile" if b_hash in (0, 3) else ("cha" if b_hash in (1, 4) else "brick")

        shade = int(round(3.6 + lum * 2.6))
        if in_course == 1:
            shade += 1  # upper brick lip catches top light
        elif in_course == 3:
            shade -= 1

        if is_hjoint or is_vjoint:
            m_idx = max(1, min(4, shade - 2))
            put(im, x, y, C("cha", m_idx) if b_hash % 2 == 0 else C("brick", m_idx))
        else:
            s_clamped = max(2, min(6, shade))
            # Avoid pale yellow peak of rooftile[6] except strongest specular spots
            if ramp_choice == "rooftile" and s_clamped == 6 and lum < 0.72:
                s_clamped = 5
            put(im, x, y, C(ramp_choice, s_clamped))

    # --- 3) Apex Clay/Stone Smoke Vent Cap (x=27..36, y=1..6) ---
    for y in range(1, 7):
        for x in range(27, 37):
            dx = abs(x - cx)
            if y == 1 and dx > 3.5:
                continue
            if y == 6 and dx > 4.5:
                continue
            if dx > 4.8:
                continue
            if y in (1, 6) or dx > 3.8:
                put(im, x, y, C("stone", 0) if x > cx else C("stone", 1))
            elif y == 2 and dx <= 2.2:
                # Warm glowing vent throat
                put(im, x, y, C("red", 2) if dx > 1.0 else C("orange", 3))
            elif y == 3:
                put(im, x, y, C("stone", 5 if x < cx else 4))
            else:
                put(im, x, y, C("stone", 4 if x < cx else 2))

    # --- 4) Carved Wooden Calligraphy Plaque ("불가마", x=22..41, y=11..18) ---
    for y in range(11, 19):
        for x in range(22, 42):
            if x in (22, 41) or y in (11, 18):
                put(im, x, y, C("darkwood", 0 if (x == 41 or y == 18) else 1))
            elif x in (23, 40) or y in (12, 17):
                put(im, x, y, C("cedar", 4 if (x == 23 or y == 12) else 2))
            else:
                put(im, x, y, C("darkwood", 2 if (x + y) % 3 == 0 else 3))
    # Brass corner studs
    for sx, sy in ((23, 12), (40, 12), (23, 17), (40, 17)):
        put(im, sx, sy, C("yellow", 4))
    # Plaque drop shadow on dome
    for x in range(23, 43):
        put(im, x, 19, C("brick", 0))
    # 3 Korean calligraphy character glyphs in bright cream (불 · 가 · 마)
    glyph_pixels = [
        # 불 (x=25..28, y=13..16)
        (25, 13), (27, 13), (25, 14), (26, 14), (27, 14), (26, 15), (25, 16), (26, 16), (27, 16),
        # 가 (x=30..33, y=13..16)
        (30, 13), (31, 13), (31, 14), (30, 15), (33, 13), (33, 14), (33, 15), (33, 16),
        # 마 (x=35..38, y=13..16)
        (35, 13), (36, 13), (37, 13), (35, 14), (37, 14), (35, 15), (36, 15), (37, 15), (38, 14),
    ]
    for gx, gy in glyph_pixels:
        put(im, gx, gy, C("cream", 6 if gy <= 14 else 5))

    # --- 5) Low Stone-Lined Arched Crawl-In Doorway & Glowing Fire Chamber ---
    arch_cy = 31.0
    for y in range(21, 41):
        for x in range(20, 44):
            dx = x - cx
            dy = min(0.0, y - arch_cy)
            dist = math.sqrt((dx / 11.2) ** 2 + (dy / 10.2) ** 2)
            in_dist = math.sqrt((dx / 7.2) ** 2 + (dy / 6.8) ** 2)

            if y == 40 and abs(dx) <= 10.8:
                # Stone threshold sill with warm firelight reflection
                if abs(dx) > 9.8:
                    put(im, x, y, C("stone", 0))
                elif abs(dx) < 4.5:
                    put(im, x, y, C("orange", 4) if abs(dx) < 2.2 else C("rooftile", 5))
                else:
                    put(im, x, y, C("stone", 4 if dx < 0 else 3))
                continue

            if dist <= 1.0 and in_dist > 1.0 and y <= 39:
                # Stone arch ring (voussoirs)
                if dist > 0.90:
                    put(im, x, y, C("stone", 0) if dx > 0 else C("stone", 1))
                elif in_dist < 1.14:
                    # Inner arch rim catching warm orange firelight
                    put(im, x, y, C("orange", 3) if y >= 28 else C("brick", 4))
                else:
                    ang = math.atan2(y - arch_cy, dx)
                    wedge = int((ang + math.pi) / 0.46)
                    mortar = abs(((ang + math.pi) % 0.46) - 0.23) > 0.19 or (y > 31 and y % 4 == 0)
                    if mortar:
                        put(im, x, y, C("stone", 1))
                    else:
                        st_s = 5 if (dx < -1 and y < 32) else (4 if dx < 3 else 2)
                        put(im, x, y, C("stone", st_s) if wedge % 2 == 0 else C("concrete", st_s))
            elif in_dist <= 1.0 and y <= 39:
                # Glowing Bulgama interior fire chamber!
                r_fire = math.sqrt((dx / 6.8) ** 2 + ((y - 35.5) / 8.5) ** 2)
                # Silhouetted burning oak logs at bottom (y=36..38)
                if y in (37, 38) and abs(dx) < 5.2 and (x + y) % 3 != 0:
                    put(im, x, y, C("darkwood", 2) if y == 38 else C("red", 2))
                elif r_fire < 0.36:
                    put(im, x, y, C("yellow", 5))
                elif r_fire < 0.56:
                    put(im, x, y, C("yellow", 4) if (x + y) % 2 == 0 else C("orange", 5))
                elif r_fire < 0.78:
                    put(im, x, y, C("orange", 4) if y > 30 else C("orange", 3))
                elif r_fire < 0.95:
                    put(im, x, y, C("red", 4) if y > 29 else C("red", 3))
                else:
                    put(im, x, y, C("red", 2))

    # --- 6) Left Flank: Stacked Split Oak Firewood Rack (참나무 장작, x=2..16, y=30..44) ---
    def draw_oak_log(lx: int, ly: int, length: int) -> None:
        # Receding dark oak bark cylinder going up-right in 3/4
        for i in range(length, -1, -1):
            bx = lx + (i // 2)
            by = ly - (i // 4)
            put(im, bx, by - 1, C("wood", 4 if i % 2 == 0 else 3))
            put(im, bx, by, C("wood", 2))
            put(im, bx, by + 1, C("darkwood", 1))
            put(im, bx + 1, by + 1, C("darkwood", 0))
        # Round cut end-grain face (3x3) on front-left
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) == 1 and abs(dy) == 1:
                    put(im, lx + dx, ly + dy, C("wood", 0))
                elif dx == 0 and dy == 0:
                    put(im, lx, ly, C("cedar", 5))
                elif dy == -1 or dx == -1:
                    put(im, lx + dx, ly + dy, C("cream", 5))
                else:
                    put(im, lx + dx, ly + dy, C("cream", 4))

    # Bottom shadow under woodpile
    fill_rect(im, 2, 43, 16, 44, C("darkwood", 0))
    log_positions = [
        (4, 41, 7), (8, 41, 7), (12, 41, 6),
        (5, 38, 7), (9, 38, 7), (13, 38, 5),
        (7, 35, 6), (11, 35, 6),
        (9, 32, 5),
    ]
    for lx, ly, llen in log_positions:
        draw_oak_log(lx, ly, llen)
    # Side rack post holding firewood
    fill_rect(im, 2, 34, 2, 43, C("darkwood", 1))
    put(im, 2, 33, C("cedar", 4))

    # --- 7) Right Flank: Glazed Onggi Herb Jar + Extra Logs (x=48..61, y=31..44) ---
    fill_rect(im, 48, 42, 61, 43, C("darkwood", 0))
    # Extra oak logs on far right (x=55..61, y=38..42)
    draw_oak_log(56, 41, 5)
    draw_oak_log(59, 41, 4)
    draw_oak_log(57, 38, 4)
    # Traditional glazed brown Onggi jar (x=48..55, y=31..42)
    onggi_widths = {
        31: (50, 53),
        32: (49, 54),
        33: (50, 53),
        34: (48, 55),
        35: (48, 55),
        36: (48, 55),
        37: (48, 55),
        38: (48, 55),
        39: (49, 54),
        40: (49, 54),
        41: (50, 53),
    }
    for oy, (ox0, ox1) in onggi_widths.items():
        for ox in range(ox0, ox1 + 1):
            if oy == 31:
                put(im, ox, oy, C("cedar", 5 if ox <= 51 else 3))
            elif oy == 32:
                put(im, ox, oy, C("wood", 0) if ox in (ox0, ox1) else C("cedar", 4 if ox <= 51 else 2))
            elif ox in (ox0, ox1) or oy == 41:
                put(im, ox, oy, C("cha", 0))
            else:
                if ox == ox0 + 1 and oy in (34, 35, 36):
                    put(im, ox, oy, C("cream", 5) if oy == 34 else C("cha", 5))
                elif ox <= 51:
                    put(im, ox, oy, C("cha", 3 if oy < 39 else 2))
                else:
                    put(im, ox, oy, C("cha", 2 if oy < 38 else 1))

    return im


# ---------------------------------------------------------------------------
# 2. kr-jjimjil-ice-room.png (48x48, 3x3 tiles, wall)
#    Jjimjilbang Frosted Ice Room Facade (얼음방·냉방 부스 입구)
# ---------------------------------------------------------------------------
def build_ice_room() -> Image.Image:
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0))

    # --- 1) 3/4 Chilled Slate & Frost Roof Deck (x=2..45, y=3..12) ---
    for y in range(3, 13):
        inset = max(0, (9 - y) // 2)
        x0, x1 = 2 + inset, 45 - inset
        for x in range(x0, x1 + 1):
            if y == 3 or x in (x0, x1):
                put(im, x, y, C("tile", 1 if x < 24 else 0))
            elif y in (11, 12):
                # Front eaves fascia with frost rim
                put(im, x, y, C("coolwhite", 5) if y == 11 else C("tile", 3))
            else:
                # 3/4 slate roof plane + snow/frost drift patches
                drift = ((x * 7 + y * 13) % 11 < 4) or (y >= 9 and (x + y) % 3 != 0)
                if drift:
                    put(im, x, y, C("white", 6) if y >= 9 and x % 4 == 0 else C("coolwhite", 4))
                else:
                    t_idx = 5 if (x < 24 and y < 7) else (4 if x % 6 != 0 else 3)
                    put(im, x, y, C("tile", t_idx))

    # Rooftop Refrigeration Chiller Unit (x=6..17, y=1..8) breaking top silhouette
    for y in range(1, 9):
        for x in range(6, 18):
            if x in (6, 17) or y in (1, 8):
                put(im, x, y, C("steel", 1 if x == 17 or y == 8 else 2))
            elif y <= 5:
                # Top plane of chiller with dark circular fan grille (x=8..13, y=2..4)
                if 8 <= x <= 13 and 2 <= y <= 4:
                    put(im, x, y, C("glass", 5) if (x + y) % 2 == 0 else C("tile", 1))
                else:
                    put(im, x, y, C("steel", 5 if x < 14 else 4))
            else:
                # Front louver face of chiller
                put(im, x, y, C("steel", 2 if y == 7 and x % 2 == 0 else 4))
    # Insulated frost coolant pipe entering roof (x=18..20, y=5..7)
    fill_rect(im, 18, 5, 20, 6, C("coolwhite", 5))
    fill_rect(im, 19, 6, 20, 7, C("steel", 3))

    # --- 2) Icy Stone-and-Timber Facade Body (x=3..44, y=13..43) ---
    for y in range(13, 44):
        for x in range(3, 45):
            # Left & Right heavy timber posts (x=3..5 and x=42..44)
            if x <= 5 or x >= 42:
                lx = x - 3 if x <= 5 else x - 42
                if x in (3, 44) or y == 43:
                    put(im, x, y, C("wood", 0))
                elif y <= 16 or (y >= 40 and (x + y) % 2 == 0):
                    # Frost rime crusted on upper & lower timber joints
                    put(im, x, y, C("coolwhite", 4 if lx == 1 else 3))
                else:
                    w_shade = 4 if lx == 0 else (3 if lx == 1 else 2)
                    put(im, x, y, C("cedar", w_shade) if y % 6 != 0 else C("wood", 1))
                continue

            # Ashlar icy blue-grey stone blocks (x=6..41)
            row = (y - 13) // 5
            in_row = (y - 13) % 5
            col_joint = (x + (row % 2) * 4) % 8 == 0
            if in_row == 0 or col_joint:
                put(im, x, y, C("tile", 1))
            else:
                frosty = ((row * 19 + (x // 8) * 11) % 5 == 0)
                if in_row == 1:
                    put(im, x, y, C("coolwhite", 4) if frosty else C("tile", 5))
                elif in_row == 4:
                    put(im, x, y, C("tile", 2))
                else:
                    put(im, x, y, C("coolwhite", 3) if frosty else C("tile", 4 if x < 24 else 3))

    # --- 3) Sparkling Icicles & Frost Crystal Trim Along Eaves (y=12..18, x=3..44) ---
    icicle_lengths = [
        4, 2, 5, 1, 3, 6, 2, 4, 1, 5, 3, 2, 6, 3,
        1, 4, 2, 5, 3, 1, 6, 2, 4, 2, 5, 1, 3, 6,
        2, 4, 1, 5, 2, 3, 6, 2, 4, 1, 5, 3, 2, 4,
    ]
    for idx, x in enumerate(range(3, 45)):
        ilen = icicle_lengths[idx % len(icicle_lengths)]
        for dy in range(ilen):
            yy = 13 + dy
            if dy == 0:
                put(im, x, yy, C("white", 6))
            elif dy == ilen - 1:
                put(im, x, yy, C("glass", 5))
                # Soft crisp shadow pixel right below icicle tip
                if yy + 1 < 22:
                    put(im, x, yy + 1, C("tile", 1))
            elif dy == 1:
                put(im, x, yy, C("coolwhite", 5) if x % 2 == 0 else C("glass", 6))
            else:
                put(im, x, yy, C("glass", 6 if dy == 2 else 4))

    # --- 4) Header Signboard (Left x=7..23, y=16..20) & Digital Temp Gauge ("-08°", Right x=26..40, y=15..21) ---
    # Left icy signboard ("얼음방")
    for y in range(16, 21):
        for x in range(7, 24):
            if x in (7, 23) or y in (16, 20):
                put(im, x, y, C("tile", 0) if (x == 23 or y == 20) else C("coolwhite", 4))
            else:
                put(im, x, y, C("glass", 2))
    for gx, gy in (
        # 얼 (x=9..12)
        (9, 17), (10, 17), (9, 18), (11, 17), (11, 18), (9, 19), (10, 19), (11, 19),
        # 음 (x=14..16)
        (14, 17), (15, 17), (16, 17), (14, 19), (15, 19), (16, 19),
        # 방 (x=18..21)
        (18, 17), (20, 17), (18, 18), (19, 18), (20, 18), (21, 18), (19, 19), (20, 19),
    ):
        put(im, gx, gy, C("white", 6) if gy == 17 else C("glass", 6))

    # Right digital LED temperature gauge ("-08°" inside x=26..40, y=15..21)
    for y in range(15, 22):
        for x in range(26, 41):
            if x in (26, 40) or y in (15, 21):
                put(im, x, y, C("steel", 1 if (x == 40 or y == 21) else 5))
            else:
                put(im, x, y, C("navy", 0))
    # "-" at x=28..29, y=18
    put(im, 28, 18, C("glass", 6))
    put(im, 29, 18, C("glass", 6))
    # "0" at x=31..33, y=16..20
    digit_0 = [
        (31, 16), (32, 16), (33, 16),
        (31, 17),           (33, 17),
        (31, 18),           (33, 18),
        (31, 19),           (33, 19),
        (31, 20), (32, 20), (33, 20),
    ]
    # "8" at x=35..37, y=16..20
    digit_8 = [
        (35, 16), (36, 16), (37, 16),
        (35, 17),           (37, 17),
        (35, 18), (36, 18), (37, 18),
        (35, 19),           (37, 19),
        (35, 20), (36, 20), (37, 20),
    ]
    for dx, dy in digit_0 + digit_8:
        put(im, dx, dy, C("white", 6) if dy <= 17 else (C("glass", 6) if dy == 18 else C("blue", 5)))
    # "°" degree dot at x=39, y=16
    put(im, 39, 16, C("white", 6))

    # --- 5) Insulated Heavy Frosted-Glass Door (x=14..33, y=22..43) ---
    for y in range(22, 44):
        for x in range(14, 34):
            # Chamfer top outer corners (14,22) and (33,22)
            if y == 22 and x in (14, 33):
                continue
            if x in (14, 33) or y == 22 or y == 43:
                put(im, x, y, C("steel", 0 if (x == 33 or y == 43) else 2))
            elif x in (15, 16, 31, 32) or y in (23, 24, 41, 42):
                # Brushed stainless cold-room insulated frame
                is_hi = x == 15 or y == 23
                put(im, x, y, C("coolwhite", 4) if is_hi else C("steel", 4 if x < 28 else 3))
            else:
                # Frosted window pane (x=17..30, y=25..40) showing stacked glowing ice blocks!
                ib_row = (y - 25) // 4
                ib_in = (y - 25) % 4
                ib_joint = ((x - 17 + (ib_row % 2) * 3) % 6 == 0) or ib_in == 0
                # Corner frost rime
                corner_dist = min(
                    (x - 17) + (y - 25),
                    (30 - x) + (y - 25),
                    (x - 17) + (40 - y),
                    (30 - x) + (40 - y),
                )
                if corner_dist <= 2:
                    put(im, x, y, C("white", 6) if corner_dist == 0 else C("coolwhite", 5))
                elif ib_joint:
                    put(im, x, y, C("glass", 3 if y < 34 else 2))
                else:
                    # Glowing pale-blue translucent ice bricks inside
                    if ib_in == 1 and (x + ib_row) % 2 == 0:
                        put(im, x, y, C("white", 6) if y < 33 else C("glass", 6))
                    elif y < 33:
                        put(im, x, y, C("glass", 6 if (x + y) % 3 != 0 else 5))
                    else:
                        put(im, x, y, C("glass", 5 if (x + y) % 2 == 0 else 4))

    # Cold-room heavy side strap hinges (left) & vertical freezer latch handle (right)
    for hy in (26, 37):
        fill_rect(im, 13, hy, 16, hy + 1, C("steel", 1))
        fill_rect(im, 14, hy, 16, hy, C("steel", 5))
    fill_rect(im, 31, 31, 32, 36, C("steel", 1))
    fill_rect(im, 31, 31, 31, 35, C("white", 6))
    put(im, 32, 33, C("blue", 4))
    put(im, 32, 34, C("blue", 3))

    # --- 6) Flanking Ice Crystal Cluster (Left x=2..11) & Ice Block Crate (Right x=36..45) + Threshold ---
    # Frosted stone threshold step (x=11..36, y=44..46)
    for y in range(44, 47):
        for x in range(11, 37):
            if y == 46 or x in (11, 36):
                put(im, x, y, C("tile", 0))
            elif y == 44:
                put(im, x, y, C("coolwhite", 5 if x % 3 != 0 else 4))
            else:
                put(im, x, y, C("tile", 3 if x % 4 != 0 else 2))

    # Left: Sculpted translucent ice crystal spires (x=2..11, y=34..45)
    spires = [
        (3, 38, 45, 3),
        (6, 34, 45, 4),
        (9, 37, 45, 3),
    ]
    for sx, sy0, sy1, sw in spires:
        for y in range(sy0, sy1 + 1):
            t = (y - sy0) / max(1, sy1 - sy0)
            w_cur = max(1, int(round(sw * (0.45 + 0.65 * t))))
            for dx in range(w_cur):
                xx = sx + dx
                if y == sy1 or (dx == w_cur - 1 and y > sy0 + 1):
                    put(im, xx, y, C("tile", 1))
                elif dx == 0 and y < sy1 - 1:
                    put(im, xx, y, C("white", 6) if y <= sy0 + 3 else C("glass", 6))
                else:
                    put(im, xx, y, C("glass", 5 if y < sy0 + 5 else 4))

    # Right: Wooden Duckboard Pallet + Stacked Glowing Ice Cubes (x=36..45, y=36..45)
    fill_rect(im, 36, 43, 45, 45, C("wood", 0))
    fill_rect(im, 37, 43, 44, 44, C("cedar", 4))
    for bx, by in ((37, 39), (41, 39), (39, 36)):
        for dy in range(4):
            for dx in range(4):
                if dx == 3 or dy == 3:
                    put(im, bx + dx, by + dy, C("glass", 2))
                elif dx == 0 or dy == 0:
                    put(im, bx + dx, by + dy, C("white", 6) if (dx == 0 and dy == 0) else C("glass", 6))
                else:
                    put(im, bx + dx, by + dy, C("glass", 5))

    return im


# ---------------------------------------------------------------------------
# 3. kr-jjimjil-mats.png (48x32, 3x2 tiles, flat/decal)
#    Jjimjilbang Sleeping Floor Mats & Wooden Neck Pillows + Yangmeori Towel
# ---------------------------------------------------------------------------
def build_mats() -> Image.Image:
    im = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    def draw_sleeping_mat(x0: int, y0: int, w: int, h: int, ramp: str) -> None:
        x1, y1 = x0 + w - 1, y0 + h - 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Rounded 1px corners
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                is_border = (
                    x in (x0, x1)
                    or y in (y0, y1)
                    or ((x in (x0 + 1, x1 - 1)) and (y in (y0 + 1, y1 - 1)))
                )
                if y == y1:
                    put(im, x, y, C(ramp, 0))
                elif y == y1 - 1 and x not in (x0, x1):
                    # 2px front 3/4 padded thickness lip
                    put(im, x, y, C(ramp, 2 if x < x0 + w // 2 else 1))
                elif is_border:
                    put(im, x, y, C(ramp, 1 if (x == x0 or y == y0) else 0))
                else:
                    # Stitched inner border & cozy quilted surface
                    inner_stitch = x in (x0 + 2, x1 - 2) or y in (y0 + 2, y1 - 3)
                    # Quilt tuft dimples
                    tuft = ((x - x0) in (5, 8)) and ((y - y0) in (10, 15, 20))
                    lx = (x - x0) / float(w)
                    ly = (y - y0) / float(h)
                    base_s = 5 if (lx + ly < 0.72) else (4 if (lx + ly < 1.28) else 3)
                    if inner_stitch:
                        put(im, x, y, C(ramp, max(2, base_s - 1)))
                    elif tuft:
                        put(im, x, y, C(ramp, 2))
                        put(im, x - 1, y - 1, C(ramp, min(6, base_s + 1)))
                    else:
                        put(im, x, y, C(ramp, base_s))

    def draw_wood_pillow(x0: int, y0: int, mat_ramp: str, style: str = "cedar") -> None:
        # 8x5 3/4 rectangular wooden/leather block neck pillow (목베개)
        w, h = 8, 5
        x1, y1 = x0 + w - 1, y0 + h - 1
        # Cast shadow on mat (1px right & bottom)
        for sx in range(x0 + 1, x1 + 2):
            put(im, sx, y1 + 1, C(mat_ramp, 1))
        for sy in range(y0 + 1, y1 + 1):
            put(im, x1 + 1, sy, C(mat_ramp, 1))

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    put(im, x, y, C("wood", 0))
                elif y == y0 + 1:
                    # Top-back edge highlight
                    put(im, x, y, C(style, 6 if x < x0 + 5 else 5))
                elif y == y0 + 2:
                    # Concave neck cradle dip in center
                    put(im, x, y, C(style, 4 if (x0 + 2 <= x <= x1 - 2) else 5))
                else:
                    # Front 3/4 vertical block face (y == y0 + 3)
                    put(im, x, y, C(style, 3 if x < x0 + 4 else 2))

    # 3 side-by-side mats with slight natural 2px center stagger for organic silhouette
    draw_sleeping_mat(2, 3, 14, 26, "brick")
    draw_sleeping_mat(17, 5, 14, 26, "cha")
    draw_sleeping_mat(32, 3, 14, 26, "midori")

    draw_wood_pillow(5, 5, "brick", "cedar")
    draw_wood_pillow(20, 7, "cha", "floorwood")
    draw_wood_pillow(35, 5, "midori", "cedar")

    # Small coiled blue locker wrist-keyband resting on left mat (x=6..9, y=13..15)
    put(im, 6, 13, C("blue", 5))
    put(im, 7, 13, C("blue", 4))
    put(im, 8, 14, C("blue", 4))
    put(im, 6, 14, C("blue", 3))
    put(im, 7, 15, C("blue", 2))
    put(im, 8, 13, C("steel", 6))  # tiny silver key tag

    # Cute White Rolled Yangmeori (양머리 수건 — sheep-horn towel) on middle mat (x=18..29, y=16..22)
    # Warm cast shadow on middle mat
    fill_rect(im, 19, 22, 28, 22, C("cha", 2))
    put(im, 18, 21, C("cha", 2))
    put(im, 29, 21, C("cha", 2))

    # Center folded towel headband (x=21..26, y=16..21)
    for y in range(16, 22):
        for x in range(21, 27):
            if y == 16 or y == 21:
                put(im, x, y, C("white", 1 if y == 21 else 2))
            elif y == 17:
                put(im, x, y, C("white", 6 if x <= 24 else 5))
            elif y == 18:
                put(im, x, y, C("white", 5 if x <= 23 else 4))
            elif y == 19 and 22 <= x <= 25:
                # Hollow head opening crease
                put(im, x, y, C("cha", 1) if x in (23, 24) else C("white", 1))
            else:
                put(im, x, y, C("white", 4 if x <= 23 else 3))

    # Left & Right rolled "sheep-horn" buns (x=18..21 and x=26..29, y=16..20)
    for bx, spiral_x in ((18, 19), (26, 28)):
        for dy in range(5):
            for dx in range(4):
                xx, yy = bx + dx, 16 + dy
                if (dx in (0, 3)) and (dy in (0, 4)):
                    continue
                is_rim = (
                    (dx == 0 and bx == 18)
                    or (dx == 3 and bx == 26)
                    or dy in (0, 4)
                )
                if is_rim:
                    put(im, xx, yy, C("white", 1 if dy == 4 else 2))
                elif xx == spiral_x and yy == 18:
                    # Cute spiral swirl crease inside each horn!
                    put(im, xx, yy, C("coolwhite", 1))
                elif dy <= 2 and dx <= 2:
                    put(im, xx, yy, C("white", 6))
                else:
                    put(im, xx, yy, C("white", 4))

    return im


# ---------------------------------------------------------------------------
# 4. kr-jjimjil-snack-bar.png (48x32, 3x2 tiles, floor)
#    Jjimjilbang Canteen Counter (식혜·맥반석 계란 매점 카운터)
# ---------------------------------------------------------------------------
def build_snack_bar() -> Image.Image:
    im = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # --- 1) Warm Cedar Counter Body & 3/4 Top Plane (x=2..45, y=15..30) ---
    for y in range(15, 31):
        for x in range(2, 46):
            if y in (29, 30) and (x == 2 or x == 45):
                continue
            if y == 30:
                put(im, x, y, C("darkwood", 0))
            elif y == 29:
                # Recessed toe-kick plinth
                put(im, x, y, C("darkwood", 1 if x % 4 != 0 else 2))
            elif y == 15:
                put(im, x, y, C("cedar", 1) if x in (2, 45) else C("cedar", 3))
            elif y in (16, 17, 18):
                # 3/4 polished cedar countertop surface
                if x in (2, 45):
                    put(im, x, y, C("cedar", 1))
                else:
                    put(im, x, y, C("cedar", 6 if (y == 16 and x < 34) else 5))
            elif y == 19:
                # Overhanging front bullnose lip
                put(im, x, y, C("wood", 0) if x in (2, 45) else C("cedar", 4 if x < 30 else 3))
            elif y == 20:
                # Under-lip shadow
                if x not in (2, 45):
                    put(im, x, y, C("cedar", 1))
                else:
                    put(im, x, y, C("wood", 0))
            else:
                # Front vertical cedar slat paneling (y=21..28, x=2..45)
                if x in (2, 45):
                    continue
                if x in (3, 44) or y == 28:
                    put(im, x, y, C("wood", 0 if (x == 44 or y == 28) else 1))
                elif x in (4, 17, 30, 43) or y == 21:
                    # Stile/rail framing 3 front bays
                    put(im, x, y, C("cedar", 4 if x == 4 else 3))
                else:
                    slat = (x % 3 == 0)
                    put(im, x, y, C("cedar", 2) if slat else C("floorwood", 4 if y < 25 else 3))

    # Cute front-left wooden menu placard (x=6..15, y=22..27: sikhye cup + roasted egg icon)
    for y in range(22, 28):
        for x in range(6, 16):
            if x in (6, 15) or y in (22, 27):
                put(im, x, y, C("wood", 1))
            else:
                put(im, x, y, C("cream", 5 if y <= 24 else 4))
    # Tiny golden cup & brown egg micro-icons on menu sign
    fill_rect(im, 8, 24, 9, 25, C("yellow", 4))
    put(im, 8, 23, C("white", 6))
    fill_rect(im, 12, 24, 13, 25, C("cha", 3))
    put(im, 12, 24, C("cha", 5))

    # --- 2) Left (x=4..17, y=2..16): Double Chilled Clear Sikhye Dispensers (식혜 2구) ---
    # Stainless steel dispenser base & drip tray (y=12..16)
    for y in range(12, 17):
        for x in range(4, 18):
            if x in (4, 17) or y == 16:
                put(im, x, y, C("steel", 1))
            elif y == 15:
                # Drip tray slots
                put(im, x, y, C("kuro", 1) if x % 2 == 0 else C("steel", 4))
            else:
                put(im, x, y, C("steel", 5 if x < 11 else 4))
    # Red & blue push spigots
    put(im, 7, 13, C("red", 4))
    put(im, 7, 14, C("white", 6))
    put(im, 14, 13, C("blue", 4))
    put(im, 14, 14, C("white", 6))

    # Two clear chilled tanks (x=4..10 and x=11..17, y=2..11) swirling with pale-golden Sikhye
    for tx0 in (4, 11):
        tx1 = tx0 + 6
        # Top steel lid (y=2..3) + knob
        put(im, tx0 + 3, 1, C("steel", 2))
        for x in range(tx0, tx1 + 1):
            put(im, x, 2, C("steel", 1) if x in (tx0, tx1) else C("steel", 5))
            put(im, x, 3, C("steel", 2) if x in (tx0, tx1) else C("steel", 3))
        for y in range(4, 12):
            for x in range(tx0, tx1 + 1):
                if x in (tx0, tx1):
                    put(im, x, y, C("glass", 3) if y == 4 else C("yellow", 1))
                elif y == 4:
                    # Chilled glass headspace above liquid
                    put(im, x, y, C("white", 6) if x == tx0 + 1 else C("glass", 5))
                elif y == 5:
                    # Floating white malted rice grains & crushed ice on meniscus!
                    put(im, x, y, C("white", 6) if (x + tx0) % 2 == 0 else C("cream", 6))
                else:
                    # Swirling pale-golden sweet sikhye + vertical glass highlight
                    if x == tx0 + 1:
                        put(im, x, y, C("white", 6) if y <= 7 else C("cream", 6))
                    elif (x + y) % 3 == 0:
                        put(im, x, y, C("yellow", 5 if y <= 8 else 4))
                    elif x <= tx0 + 3:
                        put(im, x, y, C("cream", 5))
                    else:
                        put(im, x, y, C("cream", 4) if y <= 9 else C("yellow", 3))

    # --- 3) Center (x=19..31, y=6..16): Woven Basket of Brown Maekbanseok Eggs + Salt Cup ---
    # Pile of 7 glossy brown roasted maekbanseok eggs (y=6..12)
    eggs = [
        (22, 6), (25, 6),
        (20, 8), (23, 8), (26, 8),
        (19, 10), (22, 10), (25, 10), (27, 10),
    ]
    for ex, ey in eggs:
        for dy in range(3):
            for dx in range(3):
                if dx == 2 and dy == 0:
                    put(im, ex + dx, ey + dy, C("cha", 1))
                elif dx == 0 and dy == 0:
                    put(im, ex + dx, ey + dy, C("cha", 6))
                elif dx == 1 and dy == 0:
                    put(im, ex + dx, ey + dy, C("cha", 5))
                elif dx == 2 or dy == 2:
                    put(im, ex + dx, ey + dy, C("cha", 1 if (dx == 2 and dy == 2) else 2))
                else:
                    put(im, ex + dx, ey + dy, C("cha", 4 if dx == 0 else 3))

    # Woven bamboo/straw basket (x=19..28, y=11..16)
    for y in range(11, 17):
        inset = 1 if y >= 15 else 0
        for x in range(19 + inset, 29 - inset):
            if y == 16 or x in (19 + inset, 28 - inset):
                put(im, x, y, C("wood", 1))
            elif y == 11:
                put(im, x, y, C("straw", 4 if x % 2 == 0 else 2))
            else:
                put(im, x, y, C("straw", 4 if (x + y) % 2 == 0 else 2))

    # Tiny white salt cup heaped with salt beside eggs (x=29..31, y=12..16)
    put(im, 30, 11, C("white", 6))
    for y in range(12, 17):
        for x in range(29, 32):
            if y == 16:
                put(im, x, y, C("white", 1))
            elif y == 12:
                put(im, x, y, C("white", 6))
            elif y == 14 and x in (29, 30):
                put(im, x, y, C("red", 4))
            else:
                put(im, x, y, C("white", 5 if x <= 30 else 3))

    # --- 4) Right (x=33..45, y=3..16): Wrist-Keyband Scanner & Cup Ramen Display Rack ---
    # RFID Wrist-Keyband Scanner Terminal (x=33..37, y=9..16)
    for y in range(9, 17):
        for x in range(33, 38):
            if x in (33, 37) or y in (9, 16):
                put(im, x, y, C("kuro", 0 if (x == 37 or y == 16) else 2))
            elif 10 <= y <= 12:
                # Glowing blue/cyan RFID tap target
                put(im, x, y, C("glass", 6) if (x == 35 and y == 11) else C("blue", 4))
            elif y == 14 and x == 35:
                put(im, x, y, C("green", 4))  # Ready LED
            else:
                put(im, x, y, C("kuro", 3 if x == 34 else 2))

    # 2-Tier Cup Ramen Display Rack (x=38..45, y=3..16)
    for y in range(4, 17):
        put(im, 38, y, C("steel", 3 if y < 12 else 2))
        put(im, 45, y, C("steel", 1))
    fill_rect(im, 38, 9, 45, 9, C("steel", 4))
    fill_rect(im, 38, 16, 45, 16, C("steel", 1))

    def draw_cup_ramen(rx: int, ry: int, ramp: str, accent: str) -> None:
        # 3x5 tapered Korean cup-ramen tub
        for cx_off in range(3):
            put(im, rx + cx_off, ry, C("white", 6 if cx_off < 2 else 4))  # foil lid
            put(im, rx + cx_off, ry + 1, C(ramp, 5 if cx_off == 0 else (4 if cx_off == 1 else 2)))
            put(im, rx + cx_off, ry + 2, C(accent, 4) if cx_off == 1 else C(ramp, 4 if cx_off == 0 else 2))
            put(im, rx + cx_off, ry + 3, C("white", 5 if cx_off < 2 else 3))
        put(im, rx, ry + 4, C(ramp, 3))
        put(im, rx + 1, ry + 4, C(ramp, 2))
        put(im, rx + 2, ry + 4, C(ramp, 1))

    draw_cup_ramen(39, 4, "red", "yellow")     # Spicy Shin-style red cup
    draw_cup_ramen(42, 4, "orange", "yellow")  # Sesame/Jin orange cup
    draw_cup_ramen(39, 11, "blue", "white")    # Seafood blue cup
    draw_cup_ramen(42, 11, "red", "white")     # Kimchi red cup

    return im


# ---------------------------------------------------------------------------
# 5. kr-jjimjil-shoe-lockers.png (48x32, 3x2 tiles, wall)
#    Multi-Cell Wooden Sauna Key Lockers (찜질방 번호키 신발장·옷장)
# ---------------------------------------------------------------------------
def build_shoe_lockers() -> Image.Image:
    im = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # --- 1) 3/4 Wood Crown Top (x=1..46, y=3..6) + Top Props (y=0..4) ---
    for y in range(3, 7):
        inset = 1 if y == 3 else 0
        for x in range(1 + inset, 47 - inset):
            if y == 3 or x in (1 + inset, 46 - inset):
                put(im, x, y, C("wood", 0 if x > 24 else 1))
            elif y in (4, 5):
                put(im, x, y, C("cedar", 6 if (y == 4 and x < 34) else 5))
            else:
                # Overhanging cornice molding
                put(im, x, y, C("cedar", 3 if x < 30 else 2))

    # Left top prop: Key-return basket filled with red/blue wrist-keybands (x=4..12, y=0..4)
    for y in range(1, 5):
        for x in range(4, 13):
            if x in (4, 12) or y == 4:
                put(im, x, y, C("wood", 0 if y == 4 else 1))
            elif y == 1:
                # Mound of colorful returned coiled keybands
                if x in (6, 9):
                    put(im, x, y, C("red", 4))
                elif x in (7, 10):
                    put(im, x, y, C("blue", 4))
                else:
                    put(im, x, y, C("straw", 4))
            else:
                put(im, x, y, C("straw", 4 if (x + y) % 2 == 0 else 2))
    put(im, 7, 0, C("red", 5))
    put(im, 9, 0, C("blue", 5))

    # Right top prop: Neat stack of 2 folded sauna towels (x=35..43, y=0..4)
    for y in range(0, 5):
        for x in range(35, 44):
            if (x in (35, 43)) and y == 0:
                continue
            if x in (35, 43) or y in (0, 4):
                put(im, x, y, C("white", 1) if y <= 2 else C("cream", 1))
            elif y == 1:
                put(im, x, y, C("white", 6 if x <= 40 else 5))
            elif y == 2:
                put(im, x, y, C("white", 3))
            else:
                put(im, x, y, C("cream", 5 if x <= 40 else 4))

    # --- 2) 6x4 Grid of Warm Timber Cubby Doors (x=2..45, y=7..26) ---
    fill_rect(im, 2, 7, 45, 26, C("wood", 1))
    for y in range(7, 27):
        put(im, 2, y, C("wood", 1))
        put(im, 44, y, C("cedar", 2))
        put(im, 45, y, C("wood", 0))

    # Draw 6 columns x 4 rows of 6x4px timber doors
    for r in range(4):
        y0 = 7 + r * 5
        for c in range(6):
            x0 = 3 + c * 7
            tone = (r * 5 + c * 3) % 3
            ramp = "cedar" if tone != 1 else "floorwood"
            for dy in range(4):
                for dx in range(6):
                    xx, yy = x0 + dx, y0 + dy
                    if dy == 0:
                        put(im, xx, yy, C(ramp, 6 if (ramp == "cedar" and dx < 4) else 5))
                    elif dy == 3 or dx == 5:
                        put(im, xx, yy, C(ramp, 2 if ramp == "floorwood" else 3))
                    else:
                        put(im, xx, yy, C(ramp, 5 if (dx < 3 and dy == 1) else 4))

            # Tiny silver number plate (2x1 at top-left of door)
            put(im, x0 + 1, y0 + 1, C("white", 6))
            put(im, x0 + 2, y0 + 1, C("steel", 5))
            # Silver keyhole cylinder
            put(im, x0 + 4, y0 + 2, C("steel", 2))

    # Dangling red & blue spiral wrist-key bands on 10 cubbies (drawn over rails!)
    key_bands = {
        (0, 0): "red",
        (0, 2): "blue",
        (0, 5): "red",
        (1, 1): "blue",
        (1, 4): "red",
        (2, 0): "blue",
        (2, 3): "red",
        (2, 5): "blue",
        (3, 2): "red",
        (3, 4): "blue",
    }
    for (r, c), kcol in key_bands.items():
        kx = 3 + c * 7 + 4
        ky = 7 + r * 5 + 2
        put(im, kx, ky, C("steel", 6))           # key head in lock
        put(im, kx, ky + 1, C(kcol, 5))          # bright upper spiral coil
        put(im, kx + 1, ky + 2, C(kcol, 4))      # hanging loop right
        put(im, kx, ky + 2, C(kcol, 3))          # hanging loop left
        if r < 3:
            put(im, kx, ky + 3, C("wood", 0))    # tiny cast shadow on door below

    # --- 3) Lower 3/4 Wooden Bench Plinth & Slipper Cubbies (x=1..46, y=27..31) ---
    for x in range(1, 47):
        put(im, x, 27, C("wood", 0) if x in (1, 46) else C("cedar", 6 if x < 34 else 5))
        put(im, x, 28, C("wood", 0) if x in (1, 46) else C("floorwood", 4 if x < 32 else 3))
    for y in range(29, 31):
        for x in range(2, 46):
            if x in (2, 45):
                put(im, x, y, C("darkwood", 0))
            else:
                put(im, x, y, C("darkwood", 2 if y == 29 else 1))
    fill_rect(im, 2, 31, 45, 31, C("darkwood", 0))

    # 3 recessed under-bench shoe slots with tidy sauna slippers
    for sx, s_ramp in ((8, "brick"), (21, "blue"), (34, "cream")):
        fill_rect(im, sx, 29, sx + 5, 30, C("darkwood", 0))
        put(im, sx + 1, 30, C(s_ramp, 4))
        put(im, sx + 2, 30, C(s_ramp, 5))
        put(im, sx + 3, 30, C(s_ramp, 4))
        put(im, sx + 4, 30, C(s_ramp, 3))

    return im


# ---------------------------------------------------------------------------
# 6. kr-jjimjil-massage-chair.png (32x32, 2x2 tiles, floor)
#    Coin/Card Full-Body Capsule Massage Chair (전신 안마의자)
# ---------------------------------------------------------------------------
def build_massage_chair() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # --- 1) Floor Contact Shadow & Heavy Recliner Base Pedestal (x=6..22, y=22..27) ---
    for y in range(23, 28):
        for x in range(6, 23):
            if (x in (6, 22)) and y in (23, 27):
                continue
            if y == 27 or x in (6, 22):
                put(im, x, y, C("kuro", 0))
            else:
                put(im, x, y, C("kuro", 2 if x < 14 else 1))

    # --- 2) Hooded Capsule Headrest & Back Shell (x=6..22, y=2..12) ---
    hood_spans = {
        2: (10, 18),
        3: (8, 20),
        4: (7, 21),
        5: (6, 22),
        6: (6, 22),
        7: (6, 22),
        8: (6, 22),
        9: (6, 22),
        10: (6, 22),
    }
    for y, (hx0, hx1) in hood_spans.items():
        for x in range(hx0, hx1 + 1):
            is_outer = (
                y == 2
                or x in (hx0, hx1)
                or (y == 3 and x in (8, 9, 19, 20))
                or (y == 4 and x in (7, 21))
            )
            if is_outer:
                put(im, x, y, C("cream", 0) if (x < 16 and y < 7) else C("kuro", 0))
            elif x <= hx0 + 2 or x >= hx1 - 2 or y <= 4:
                # Pearlescent cream outer capsule hood
                if y <= 4 and x <= 14:
                    put(im, x, y, C("white", 6) if (y == 3 and x <= 12) else C("cream", 6))
                elif x <= hx0 + 2:
                    put(im, x, y, C("cream", 5))
                else:
                    put(im, x, y, C("cream", 3 if y > 6 else 4))
            else:
                # Recessed plush dark leather headrest & neck airbags (x=9..19, y=5..10)
                if y in (5, 8):
                    put(im, x, y, C("kuro", 1))
                elif x in (9, 10, 18, 19):
                    # Side temple/shoulder air-compression cushions
                    put(im, x, y, C("kuro", 4 if x <= 10 else 3))
                elif x == 14:
                    put(im, x, y, C("kuro", 1))
                else:
                    put(im, x, y, C("kuro", 3 if y == 6 else 2))
    # Tiny warm ambient LED on inner hood
    put(im, 8, 6, C("orange", 4))
    put(im, 20, 6, C("orange", 4))

    # --- 3) Quilted Dark Leather Backrest & Seat Bolster (x=8..20, y=10..21) ---
    for y in range(10, 22):
        for x in range(8, 21):
            if y <= 15:
                # Twin vertical roller pads + spine groove at x=14
                if x == 14 or y in (12, 15):
                    put(im, x, y, C("kuro", 1))
                elif (x in (10, 11, 16) and y in (10, 13)):
                    put(im, x, y, C("kuro", 4))
                else:
                    put(im, x, y, C("kuro", 3 if x < 16 else 2))
            else:
                # 3/4 Seat cushion & thigh bolster (y=16..21)
                if y == 16:
                    put(im, x, y, C("kuro", 4 if x < 16 else 3))
                elif y in (17, 18):
                    put(im, x, y, C("kuro", 5 if (10 <= x <= 13 and y == 17) else (3 if x < 17 else 2)))
                elif y == 19:
                    put(im, x, y, C("kuro", 2))
                else:
                    put(im, x, y, C("kuro", 1))

    # --- 4) Sculpted Two-Tone Capsule Side Armrest Pods (Left x=3..8, Right x=20..25, y=9..23) ---
    for side, px0, px1 in (("L", 3, 8), ("R", 20, 25)):
        for y in range(9, 24):
            # Rounded pod taper at top (y=9..10) and bottom (y=22..23)
            if y == 9 and side == "L":
                rx0, rx1 = 5, 8
            elif y == 9 and side == "R":
                rx0, rx1 = 20, 23
            elif y in (10, 22):
                rx0, rx1 = px0 + (1 if side == "L" else 0), px1 - (0 if side == "L" else 1)
            elif y == 23:
                rx0, rx1 = px0 + 1, px1 - 1
            else:
                rx0, rx1 = px0, px1

            for x in range(rx0, rx1 + 1):
                is_edge = (
                    x in (rx0, rx1)
                    or y in (9, 23)
                    or (y == 10 and ((side == "L" and x == rx0) or (side == "R" and x == rx1)))
                )
                # Inner arm-massage sleeve channel next to seat
                is_arm_trough = (11 <= y <= 18) and (
                    (side == "L" and x in (7, 8)) or (side == "R" and x in (20, 21))
                )
                if is_arm_trough:
                    put(im, x, y, C("kuro", 3 if y <= 13 else 1))
                elif is_edge:
                    put(im, x, y, C("cream", 0) if (side == "L" and y < 18 and x == rx0) else C("kuro", 0))
                elif y == 15:
                    # Sleek metallic silver accent band across capsule pod!
                    put(im, x, y, C("steel", 6 if side == "L" else 5))
                elif y <= 13:
                    put(im, x, y, C("cream", 6 if (side == "L" and x <= 5) else (5 if side == "L" else 4)))
                elif y <= 19:
                    put(im, x, y, C("cream", 4 if side == "L" else 3))
                else:
                    put(im, x, y, C("cream", 3 if side == "L" else 2))

    # --- 5) Protruding Calf-Roller Footrest Ottoman (다리 마사지기, x=8..20, y=20..30) ---
    for y in range(20, 31):
        for x in range(8, 21):
            if y == 30 and x in (8, 20):
                continue
            if y == 30 or x in (8, 20):
                put(im, x, y, C("kuro", 0))
            elif x in (9, 19) or y == 29:
                # Cream/silver outer footrest frame
                put(im, x, y, C("cream", 5 if x == 9 and y < 27 else (3 if x == 19 else 2)))
            elif x == 14:
                # Center divider ridge between left & right calf troughs
                put(im, x, y, C("cream", 4 if y < 27 else 3))
            else:
                # Twin cushioned calf-roller channels (x=10..13 and x=15..18)
                in_edge = x in (10, 15)
                if y in (27, 28):
                    # Foot-sole roller pads at bottom of troughs
                    put(im, x, y, C("kuro", 4 if y == 27 else 2))
                elif in_edge:
                    put(im, x, y, C("kuro", 3))
                else:
                    put(im, x, y, C("kuro", 1 if y % 3 == 0 else 2))

    # --- 6) Side Remote Control Screen + Coin/Card Payment Box (x=25..30, y=8..27) ---
    # Gooseneck bracket (x=25, y=13..14)
    put(im, 25, 13, C("kuro", 1))
    put(im, 25, 14, C("kuro", 0))
    # Tablet Remote Controller (x=25..29, y=8..13)
    for y in range(8, 14):
        for x in range(25, 30):
            if x in (25, 29) or y in (8, 13):
                put(im, x, y, C("kuro", 0 if (x == 29 or y == 13) else 2))
            else:
                put(im, x, y, C("white", 6) if (x == 27 and y == 10) else C("blue", 5 if y <= 10 else 4))

    # Coin / Card Payment Pedestal Box (x=26..30, y=16..27)
    for y in range(16, 28):
        for x in range(26, 31):
            if x in (26, 30) or y in (16, 27):
                put(im, x, y, C("kuro", 0 if (x == 30 or y == 27) else 2))
            elif y == 17:
                put(im, x, y, C("steel", 6 if x <= 28 else 5))
            elif y in (18, 19) and x in (27, 28):
                # Glowing blue card-tap reader
                put(im, x, y, C("glass", 6) if (x == 27 and y == 18) else C("blue", 4))
            elif y == 21 and x == 28:
                put(im, x, y, C("yellow", 4))  # Coin slot accent
            elif y == 21 and x == 27:
                put(im, x, y, C("red", 4))     # Coin return button
            elif y == 24 and x in (27, 28):
                put(im, x, y, C("kuro", 1))    # Coin return recess
            else:
                put(im, x, y, C("steel", 4 if x == 27 else 3))

    return im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("kr-jjimjil-kiln-dome.png", build_kiln_dome),
        ("kr-jjimjil-ice-room.png", build_ice_room),
        ("kr-jjimjil-mats.png", build_mats),
        ("kr-jjimjil-snack-bar.png", build_snack_bar),
        ("kr-jjimjil-shoe-lockers.png", build_shoe_lockers),
        ("kr-jjimjil-massage-chair.png", build_massage_chair),
    ]
    for filename, builder in targets:
        img = builder()
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        print(f"Saved {out_path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
