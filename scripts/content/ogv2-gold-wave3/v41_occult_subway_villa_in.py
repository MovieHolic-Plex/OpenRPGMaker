#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V41) — Occult Zombie Subway Shelter & Villa Safe Room Interiors (13 sprites)."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
OUT_PIECES = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
OUT_META = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v41.json"

Color = tuple[int, int, int, int]
TR: Color = (0, 0, 0, 0)


def _load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {
        k: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hs]
        for k, hs in raw.items()
    }


R = _load_ramps()


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


def rect(px, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = col


def box_outline(px, x0: int, y0: int, x1: int, y1: int, out: Color, fill: Color | None = None) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                px[x, y] = out
            elif fill is not None:
                px[x, y] = fill


def ground_shadow(px, w: int, h: int, x0: int, x1: int, y_base: int) -> None:
    for y in range(max(0, y_base - 1), min(h, y_base + 2)):
        for x in range(max(0, x0), min(w, x1 + 1)):
            if px[x, y][3] == 0:
                px[x, y] = C("pavement", 0) if (x + y) % 2 == 0 else C("kuro", 0)


def draw_1_subway_wallmap() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    box_outline(px, 3, 3, 44, 28, C("kuro", 0), C("steel", 3))
    box_outline(px, 5, 5, 42, 26, C("steel", 1), C("coolwhite", 4))
    # Backlit top glow strip
    rect(px, 6, 6, 41, 7, C("white", 5))
    # Seoul-style circular green line 2 + blue line 1 + orange line 3 + red quarantine Xzone (zero text)
    box_outline(px, 13, 10, 33, 22, C("green", 4), None)
    rect(px, 8, 15, 39, 16, C("blue", 4))
    for i in range(14):
        px[10 + i * 2, 9 + i] = C("orange", 4)
        px[11 + i * 2, 9 + i] = C("orange", 3)
    # Station transfer dots & red quarantine circle
    for sx, sy in ((13, 15), (23, 10), (33, 15), (23, 22), (18, 13)):
        rect(px, sx - 1, sy - 1, sx + 1, sy + 1, C("white", 5))
        px[sx, sy] = C("navy", 1)
    box_outline(px, 26, 12, 32, 18, C("red", 4), C("yellow", 4))
    px[29, 15] = C("red", 5)
    return im


def draw_2_ticket_booth() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    ground_shadow(px, 48, 32, 2, 45, 29)
    # 3/4 Counter top & bulkhead housing
    box_outline(px, 3, 3, 44, 10, C("kuro", 0), C("steel", 4))
    rect(px, 4, 4, 43, 6, C("coolwhite", 4))
    box_outline(px, 3, 10, 44, 28, C("kuro", 0), C("tile", 3))
    # Blue transit stripe
    rect(px, 4, 21, 43, 23, C("blue", 3))
    # Half-lowered corrugated steel shutter over glass window (y=11..20)
    box_outline(px, 7, 11, 32, 20, C("steel", 0), C("glass", 1))
    for sy in range(11, 17):
        rect(px, 8, sy, 31, sy, C("steel", 4 if sy % 2 == 0 else 2))
    # Dim emergency amber lamp inside window + pass-through tray
    rect(px, 14, 17, 19, 19, C("orange", 4))
    rect(px, 6, 20, 33, 21, C("steel", 5))
    # Yellow quarantine tape diagonal + side emergency beacon
    for i in range(10):
        px[9 + i * 2, 12 + (i * 2) // 3] = C("yellow", 4)
    box_outline(px, 35, 12, 41, 19, C("kuro", 0), C("steel", 2))
    rect(px, 37, 14, 39, 16, C("green", 4))
    return im


def draw_3_camp_stove_pot() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TR)
    px = im.load()
    ground_shadow(px, 32, 32, 3, 28, 28)
    # Plastic crate / folding low camp table
    box_outline(px, 4, 14, 27, 28, C("kuro", 0), C("blue", 2))
    rect(px, 5, 15, 26, 18, C("blue", 4))
    for gx in range(7, 25, 4):
        rect(px, gx, 20, gx + 1, 26, C("navy", 0))
    # Portable black/silver butane stove
    box_outline(px, 7, 11, 21, 16, C("kuro", 0), C("asphalt", 2))
    rect(px, 18, 12, 20, 15, C("red", 4))
    # Golden Korean 양은냄비 (dented brass-gold ramyeon pot) + steam
    box_outline(px, 8, 5, 19, 12, C("cha", 0), C("yellow", 4))
    rect(px, 9, 6, 18, 8, C("orange", 4))
    px[11, 7] = C("red", 4)
    px[14, 7] = C("green", 4)
    px[7, 8] = C("yellow", 5)
    px[20, 8] = C("yellow", 5)
    px[12, 3] = C("white", 5)
    px[15, 2] = C("coolwhite", 4)
    # Spare butane canister on right
    box_outline(px, 22, 10, 26, 16, C("kuro", 0), C("yellow", 4))
    rect(px, 23, 11, 25, 12, C("red", 4))
    return im


def draw_4_boarded_window() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    # Aluminum/wood villa window frame
    box_outline(px, 3, 2, 44, 29, C("kuro", 0), C("wood", 2))
    box_outline(px, 5, 4, 42, 27, C("darkwood", 0), C("navy", 0))
    rect(px, 23, 4, 24, 27, C("wood", 3))
    # Cracked night glass reflection + yellow talisman paper inside
    px[10, 8] = C("glass", 3)
    px[11, 9] = C("glass", 4)
    px[33, 9] = C("glass", 3)
    rect(px, 16, 10, 18, 15, C("yellow", 4))
    px[17, 12] = C("red", 4)
    # Three heavy nailed wooden planks across window
    rect(px, 2, 7, 45, 11, C("cedar", 3))
    rect(px, 2, 7, 45, 7, C("wood", 5))
    rect(px, 2, 11, 45, 11, C("kuro", 0))
    rect(px, 2, 19, 45, 23, C("wood", 3))
    rect(px, 2, 19, 45, 19, C("wood", 5))
    rect(px, 2, 23, 45, 23, C("kuro", 0))
    # Diagonal plank
    for x in range(6, 41):
        y = 5 + ((x - 6) * 18) // 35
        rect(px, x, y, x, y + 3, C("cedar", 4 if x % 5 else 2))
        px[x, y - 1] = C("kuro", 0)
        px[x, y + 4] = C("kuro", 0)
    # Nail heads
    for nx, ny in ((6, 9), (41, 9), (6, 21), (41, 21)):
        px[nx, ny] = C("steel", 5)
    return im


def draw_5_kimchi_fridge() -> Image.Image:
    im = Image.new("RGBA", (32, 48), TR)
    px = im.load()
    ground_shadow(px, 32, 48, 2, 29, 44)
    # Left: Tall 2-door Korean stainless fridge (x=3..16, y=4..44)
    box_outline(px, 3, 4, 16, 44, C("kuro", 0), C("coolwhite", 3))
    rect(px, 4, 5, 15, 9, C("white", 5))
    rect(px, 4, 21, 15, 22, C("steel", 1))
    rect(px, 13, 12, 14, 19, C("steel", 4))
    rect(px, 13, 25, 14, 34, C("steel", 4))
    rect(px, 6, 13, 9, 16, C("teal", 4))
    # Yellow sticky notes / quarantine ration memo (tiny pixel squares, zero text)
    rect(px, 6, 26, 8, 28, C("yellow", 4))
    # Right: Burgundy/white Korean Kimchi Refrigerator (x=17..29, y=15..44)
    box_outline(px, 17, 15, 29, 44, C("kuro", 0), C("aka", 2))
    rect(px, 18, 16, 28, 21, C("red", 3))
    rect(px, 19, 17, 27, 18, C("pink", 4))
    rect(px, 18, 29, 28, 30, C("kuro", 0))
    rect(px, 20, 24, 26, 25, C("steel", 5))
    rect(px, 20, 33, 26, 34, C("steel", 5))
    return im


def draw_6_sleeping_mats() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    # Two silver thermal foam pads + olive & navy sleeping bags (walkable ground_deco)
    for mx, bag_r in ((3, "moss"), (25, "navy")):
        box_outline(px, mx, 3, mx + 19, 28, C("kuro", 0), C("steel", 4))
        rect(px, mx + 1, 4, mx + 18, 5, C("white", 5))
        # Pillow
        box_outline(px, mx + 3, 5, mx + 16, 10, C("kuro", 0), C("cream", 4))
        # Quilted sleeping bag
        box_outline(px, mx + 2, 10, mx + 17, 26, C("kuro", 0), C(bag_r, 3))
        for qy in (14, 18, 22):
            rect(px, mx + 3, qy, mx + 16, qy, C(bag_r, 1))
        rect(px, mx + 3, 11, mx + 9, 13, C(bag_r, 4))
    # Small yellow flashlight between mats
    box_outline(px, 22, 18, 25, 24, C("kuro", 0), C("yellow", 4))
    px[23, 17] = C("white", 5)
    return im


def draw_7_weapon_workbench() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    ground_shadow(px, 48, 32, 2, 45, 28)
    # Heavy plywood & steel angle workbench
    box_outline(px, 3, 8, 44, 18, C("kuro", 0), C("wood", 3))
    rect(px, 4, 9, 43, 11, C("wood", 5))
    rect(px, 5, 18, 8, 28, C("steel", 2))
    rect(px, 39, 18, 42, 28, C("steel", 1))
    rect(px, 8, 22, 39, 25, C("cedar", 2))
    # Bench vise on left + red toolbox underneath
    box_outline(px, 5, 6, 11, 12, C("kuro", 0), C("blue", 3))
    box_outline(px, 12, 20, 23, 27, C("kuro", 0), C("red", 3))
    rect(px, 15, 22, 20, 23, C("steel", 5))
    # Taped aluminum/wood baseball bat + red crowbar + glowing camping lantern on top
    rect(px, 14, 11, 28, 13, C("straw", 4))
    rect(px, 14, 11, 18, 13, C("steel", 4))
    rect(px, 25, 11, 27, 13, C("blue", 4))
    rect(px, 29, 13, 36, 14, C("red", 4))
    box_outline(px, 37, 4, 42, 12, C("kuro", 0), C("yellow", 5))
    px[39, 7] = C("white", 5)
    return im


def draw_8_subway_bench() -> Image.Image:
    im = Image.new("RGBA", (48, 16), TR)
    px = im.load()
    ground_shadow(px, 48, 16, 3, 44, 14)
    rect(px, 5, 4, 42, 6, C("steel", 4))
    for i, sx in enumerate((5, 18, 31)):
        box_outline(px, sx, 2, sx + 11, 11, C("kuro", 0), C("steel", 3 if i != 1 else 4))
        rect(px, sx + 1, 3, sx + 10, 5, C("coolwhite", 4))
    rect(px, 9, 11, 11, 14, C("steel", 1))
    rect(px, 36, 11, 38, 14, C("steel", 1))
    # Abandoned orange survivor backpack on right seat
    box_outline(px, 33, 3, 40, 10, C("kuro", 0), C("orange", 3))
    rect(px, 35, 5, 38, 7, C("yellow", 4))
    return im


def draw_9_mask_cabinet() -> Image.Image:
    im = Image.new("RGBA", (32, 48), TR)
    px = im.load()
    ground_shadow(px, 32, 48, 4, 27, 44)
    box_outline(px, 5, 4, 26, 44, C("kuro", 0), C("steel", 3))
    # Emerald green safety header band (zero text, pure respirator icon)
    rect(px, 6, 5, 25, 11, C("green", 3))
    rect(px, 14, 6, 17, 10, C("white", 5))
    rect(px, 13, 7, 18, 9, C("white", 5))
    # Twin glass doors showing gas-mask canisters & yellow flashlights
    for gx in (7, 16):
        box_outline(px, gx, 13, gx + 8, 37, C("steel", 0), C("glass", 2))
        for ry in (16, 24, 31):
            rect(px, gx + 2, ry, gx + 6, ry + 3, C("yellow", 4 if ry != 24 else 3))
            px[gx + 3, ry + 1] = C("asphalt", 1)
    rect(px, 6, 39, 25, 43, C("steel", 2))
    return im


def draw_10_water_purifier() -> Image.Image:
    im = Image.new("RGBA", (32, 32), TR)
    px = im.load()
    ground_shadow(px, 32, 32, 5, 26, 28)
    # Wooden stand
    box_outline(px, 7, 18, 24, 28, C("kuro", 0), C("wood", 2))
    # Lower filtered water jug with blue spigot
    box_outline(px, 9, 12, 22, 21, C("navy", 0), C("teal", 3))
    rect(px, 11, 14, 15, 19, C("white", 5))
    px[15, 19] = C("blue", 4)
    # Upper charcoal/sand filter carboy
    box_outline(px, 10, 3, 21, 13, C("navy", 0), C("glass", 3))
    rect(px, 11, 8, 20, 11, C("asphalt", 2))
    rect(px, 11, 5, 20, 7, C("teal", 4))
    return im


def draw_11_shoe_cabinet() -> Image.Image:
    im = Image.new("RGBA", (32, 48), TR)
    px = im.load()
    ground_shadow(px, 32, 48, 3, 28, 44)
    # Tall wood-grain Korean entryway shoe cabinet
    box_outline(px, 4, 6, 22, 44, C("kuro", 0), C("wood", 3))
    rect(px, 5, 7, 21, 10, C("wood", 5))
    rect(px, 13, 11, 13, 42, C("darkwood", 0))
    px[11, 24] = C("steel", 5)
    px[15, 24] = C("steel", 5)
    # Small potted plant & flashlight on top shelf
    rect(px, 7, 4, 11, 7, C("foliage", 3))
    rect(px, 15, 5, 19, 7, C("yellow", 4))
    # Umbrella stand + yellow/blue umbrellas + red crowbar on right
    box_outline(px, 22, 27, 28, 44, C("kuro", 0), C("steel", 2))
    rect(px, 23, 18, 24, 27, C("blue", 4))
    rect(px, 26, 20, 27, 27, C("red", 4))
    return im


def draw_12_ondol_table() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    ground_shadow(px, 48, 32, 5, 42, 26)
    # Traditional darkwood Korean low dining table (교자상)
    box_outline(px, 6, 7, 41, 20, C("kuro", 0), C("cedar", 3))
    rect(px, 7, 8, 40, 9, C("wood", 4))
    for lx in (8, 37):
        rect(px, lx, 20, lx + 2, 26, C("darkwood", 1))
    # Battery emergency radio + antenna, canned food & burning candle
    box_outline(px, 10, 9, 18, 15, C("kuro", 0), C("asphalt", 2))
    rect(px, 12, 11, 16, 13, C("green", 4))
    for ay in range(4, 9):
        px[17, ay] = C("steel", 5)
    box_outline(px, 22, 11, 27, 16, C("kuro", 0), C("orange", 4))
    box_outline(px, 28, 12, 32, 17, C("kuro", 0), C("yellow", 4))
    rect(px, 35, 9, 37, 15, C("white", 5))
    px[36, 7] = C("orange", 5)
    px[36, 8] = C("yellow", 5)
    return im


def draw_13_chained_iron_door() -> Image.Image:
    im = Image.new("RGBA", (32, 48), TR)
    px = im.load()
    ground_shadow(px, 32, 48, 4, 27, 45)
    # Steel apartment fire door frame
    box_outline(px, 5, 3, 26, 45, C("kuro", 0), C("steel", 2))
    box_outline(px, 7, 5, 24, 44, C("steel", 0), C("steel", 3))
    rect(px, 9, 8, 22, 18, C("steel", 4))
    rect(px, 9, 25, 22, 39, C("steel", 2))
    # Digital keypad lock with glowing red locked LED
    box_outline(px, 19, 20, 23, 26, C("kuro", 0), C("asphalt", 1))
    px[21, 21] = C("red", 5)
    px[21, 23] = C("teal", 4)
    # Heavy diagonal iron chains + brass padlock + yellow talisman
    for x in range(6, 25):
        y1 = 14 + (x - 6) // 2
        y2 = 30 - (x - 6) // 2
        px[x, y1] = C("steel", 5 if x % 2 == 0 else 1)
        px[x, y1 + 1] = C("kuro", 0)
        px[x, y2] = C("steel", 4 if x % 2 == 0 else 1)
    box_outline(px, 14, 21, 18, 26, C("kuro", 0), C("yellow", 4))
    rect(px, 12, 10, 15, 16, C("yellow", 4))
    px[13, 12] = C("red", 4)
    return im


SPECS = [
    ("oz-f18-in-subway-route-wallmap", "지하철 노선도·비상대피 안내판", "wall_mounted", 3, 2, {"hang": True}, ["occult-zombie", "indoor", "subway", "wallmap"], "백라이트가 켜진 지하철 환승 노선도와 적색 격리 표시 벽걸이 안내판", draw_1_subway_wallmap),
    ("oz-f18-in-ticket-booth-shutter", "셔터 내린 역무실 매표 창구", "tall_furniture", 3, 2, {}, ["occult-zombie", "indoor", "subway", "booth"], "철제 방범 셔터가 반쯤 내려진 지하철 역무실 매표 창구", draw_2_ticket_booth),
    ("oz-f18-in-camp-stove-pot-set", "휴대용 부탄버너·양은냄비", "low_furniture", 2, 2, {}, ["occult-zombie", "indoor", "shelter", "stove"], "플라스틱 상자 위에서 김이 모락모락 피어오르는 부탄가스 버너와 양은냄비", draw_3_camp_stove_pot),
    ("oz-f18-in-boarded-window-wall", "판자 못박힌 빌라 거실 창문", "wall_mounted", 3, 2, {"hang": True}, ["occult-zombie", "indoor", "villa", "window"], "나무 판자를 덧대 못 박고 부적을 붙인 생존자 은신처 빌라 창문", draw_4_boarded_window),
    ("oz-f18-in-kimchi-fridge-pair", "빌라 주방 냉장고·김치냉장고", "tall_furniture", 2, 3, {}, ["occult-zombie", "indoor", "villa", "fridge"], "식량 배급 메모가 붙은 양문형 냉장고와 자주색 김치냉장고 세트", draw_5_kimchi_fridge),
    ("oz-f18-in-survivor-sleeping-mats", "생존자 침낭·은박 매트 자리", "ground_deco", 3, 2, {"place": "ground"}, ["occult-zombie", "indoor", "shelter", "sleeping-bag"], "은박 단열 매트 위에 나란히 편 침낭 2채와 손전등", draw_6_sleeping_mats),
    ("oz-f18-in-craft-weapon-workbench", "생존자 개조 무기 제작대", "low_furniture", 3, 2, {}, ["occult-zombie", "indoor", "workbench", "weapon"], "테이프 감은 야구방망이·쇠지레·랜턴이 놓인 생존자 무기 개조 작업대", draw_7_weapon_workbench),
    ("oz-f18-in-subway-bench-trio", "지하철 승강장 스테인리스 의자", "low_furniture", 3, 1, {}, ["occult-zombie", "indoor", "subway", "bench"], "주황색 배낭이 놓인 3인용 지하철 스테인리스 대기 의자", draw_8_subway_bench),
    ("oz-f18-in-emergency-mask-cabinet", "지하철 방독면·비상구호함", "tall_furniture", 2, 3, {}, ["occult-zombie", "indoor", "subway", "cabinet"], "화재·생화학 방독면과 비상 손전등이 진열된 지하철 안전 보관함", draw_9_mask_cabinet),
    ("oz-f18-in-portable-water-purifier", "중력식 간이 정수 물통대", "low_furniture", 2, 2, {}, ["occult-zombie", "indoor", "shelter", "water"], "숯·모래 여과 통으로 식수를 거르는 생존자 간이 정수기", draw_10_water_purifier),
    ("oz-f18-in-villa-shoe-cabinet", "현관 신발장·우산꽂이", "tall_furniture", 2, 3, {}, ["occult-zombie", "indoor", "villa", "cabinet"], "우산꽂이와 비상용 빠루가 세워진 한국식 다세대 빌라 현관 신발장", draw_11_shoe_cabinet),
    ("oz-f18-in-ondol-low-table", "빌라 접이식 밥상·비상라디오", "low_furniture", 3, 2, {}, ["occult-zombie", "indoor", "villa", "table"], "비상 주파수 라디오·통조림·촛불이 놓인 한국식 접이식 교자상", draw_12_ondol_table),
    ("oz-f18-in-apartment-iron-door", "쇠사슬 잠긴 방화 철문", "structure", 2, 3, {}, ["occult-zombie", "indoor", "door", "chained"], "무거운 쇠사슬·자물쇠·부적으로 이중 봉쇄한 아파트 방화 철문", draw_13_chained_iron_door),
]


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    OUT_PIECES.mkdir(parents=True, exist_ok=True)
    meta_out = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        staged: list[tuple[Path, Path]] = []
        for sid, ko, stype, w, h, extra, tags, desc, fn in SPECS:
            im = fn()
            assert im.size == (w * 16, h * 16), f"{sid}: {im.size}"
            sp = tmp_dir / f"{sid}.png"
            im.save(sp)
            rep = verify_sprite(sp, pal, forbid_pure_black=True)
            assert rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0, f"{sid}: {rep}"
            staged.append((sp, OUT_PIECES / f"{sid}.png"))
            entry = {
                "id": sid,
                "name": ko,
                "type": stype,
                "w": w,
                "h": h,
                **extra,
                "tags": tags,
                "description": desc,
            }
            meta_out.append(entry)
            print(f"[PASS] {sid} ({w*16}x{h*16}) colors={rep.unique_colors} pv=0 av=0 pb=0")
        for src, dst in staged:
            os.replace(src, dst)
        mp_tmp = tmp_dir / "meta_v41.json"
        mp_tmp.write_text(json.dumps(meta_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(mp_tmp, OUT_META)
    print(f"Installed {len(meta_out)} sprites -> {OUT_META}")


if __name__ == "__main__":
    main()
