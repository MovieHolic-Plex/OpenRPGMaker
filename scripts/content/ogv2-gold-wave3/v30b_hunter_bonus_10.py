#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V30B) — Hunter Gate Plaza, Broadcast & Defense Bonus 10.

Generates 10 rich 3/4 pixel-art sprites locked strictly to `hunter-gate.json`
(`pv=0, av=0, #000000=0`, >= 16 colors each) + `meta_v30b.json`, bringing
`hunter_gate` from 174 -> 184 Gold structureKits.
"""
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
OUT_PIECES = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
OUT_META = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v30b.json"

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


def draw_1_press_van() -> Image.Image:
    w, h = 64, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 4, 60, 29)
    # 3/4 Van Roof (y=7..14)
    box_outline(px, 8, 8, 56, 15, C("navy", 0), C("coolwhite", 4))
    rect(px, 9, 9, 55, 10, C("white", 5))
    rect(px, 9, 13, 55, 14, C("coolwhite", 2))
    # Rooftop satellite dish & mast
    box_outline(px, 34, 2, 46, 8, C("steel", 0), C("steel", 4))
    rect(px, 36, 3, 44, 5, C("white", 5))
    px[40, 1] = C("teal", 5)
    px[40, 2] = C("steel", 2)
    box_outline(px, 18, 5, 27, 9, C("navy", 0), C("blue", 4))
    rect(px, 20, 6, 25, 7, C("teal", 5))
    # Van side body (y=15..26)
    box_outline(px, 5, 15, 58, 26, C("kuro", 0), C("coolwhite", 3))
    # Sloped cab windshield on left
    for dy in range(6):
        rect(px, 6 + dy // 2, 15 + dy, 16, 15 + dy, C("glass", 3 if dy < 3 else 1))
    px[8, 16] = C("white", 5)
    px[9, 17] = C("teal", 4)
    # Navy & gold broadcast livery stripe
    rect(px, 6, 21, 57, 23, C("navy", 2))
    rect(px, 6, 20, 57, 20, C("yellow", 4))
    rect(px, 22, 16, 34, 19, C("glass", 2))
    rect(px, 38, 16, 52, 19, C("steel", 2))
    # Signal wave pictogram on side
    px[43, 17] = C("yellow", 5)
    px[45, 16] = C("teal", 5)
    px[45, 18] = C("teal", 5)
    px[47, 17] = C("teal", 4)
    # Bumpers, headlights, taillights & wheels
    rect(px, 4, 24, 8, 26, C("steel", 1))
    px[5, 23] = C("yellow", 5)
    px[57, 22] = C("red", 4)
    for wx in (14, 46):
        box_outline(px, wx - 4, 24, wx + 4, 29, C("kuro", 0), C("asphalt", 1))
        rect(px, wx - 2, 25, wx + 2, 28, C("steel", 3))
        px[wx, 26] = C("steel", 5)
    return im


def draw_2_broadcast_tripod() -> Image.Image:
    w, h = 32, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 5, 27, 28)
    # Tripod legs
    for i in range(11):
        px[15 - i // 2, 17 + i] = C("kuro", 0)
        px[16 - i // 2, 17 + i] = C("steel", 2)
        px[15 + i // 2, 17 + i] = C("kuro", 0)
        px[14 + i // 2, 17 + i] = C("steel", 3)
        px[15, 17 + i] = C("steel", 1)
    # Camera body (3/4 box)
    box_outline(px, 9, 7, 23, 16, C("kuro", 0), C("navy", 1))
    rect(px, 10, 8, 22, 10, C("steel", 3))
    # Telephoto lens barrel pointing left-south
    box_outline(px, 4, 10, 10, 15, C("kuro", 0), C("steel", 1))
    rect(px, 5, 11, 7, 14, C("teal", 4))
    px[5, 11] = C("white", 5)
    # Top handle, tally red light & directional mic
    rect(px, 12, 4, 20, 6, C("steel", 2))
    px[11, 5] = C("red", 5)
    rect(px, 7, 5, 11, 6, C("asphalt", 2))
    # Side flip monitor + battery pack + cable drum
    box_outline(px, 21, 9, 27, 14, C("kuro", 0), C("teal", 3))
    px[23, 11] = C("yellow", 5)
    box_outline(px, 21, 22, 28, 28, C("kuro", 0), C("orange", 3))
    rect(px, 23, 24, 26, 26, C("steel", 2))
    return im


def draw_3_mana_pylon() -> Image.Image:
    w, h = 32, 48
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 5, 26, 44)
    # Octagonal heavy base (y=34..44)
    box_outline(px, 6, 35, 25, 44, C("kuro", 0), C("steel", 2))
    rect(px, 7, 36, 24, 38, C("steel", 4))
    rect(px, 8, 41, 23, 43, C("navy", 1))
    px[9, 39] = C("yellow", 4)
    px[22, 39] = C("yellow", 4)
    # Glowing sapphire/cyan crystal core column (y=10..35)
    box_outline(px, 10, 9, 21, 35, C("navy", 0), C("blue", 3))
    rect(px, 12, 11, 16, 33, C("teal", 4))
    rect(px, 13, 12, 14, 31, C("white", 5))
    rect(px, 17, 11, 19, 33, C("blue", 2))
    # Floating metallic containment rings
    for ry in (14, 22, 30):
        box_outline(px, 7, ry, 24, ry + 3, C("kuro", 0), C("steel", 3))
        rect(px, 9, ry + 1, 22, ry + 1, C("teal", 5))
    # Crown emitter cap
    box_outline(px, 11, 4, 20, 9, C("kuro", 0), C("yellow", 4))
    rect(px, 14, 2, 17, 5, C("teal", 5))
    px[15, 3] = C("white", 5)
    return im


def draw_4_hero_statue() -> Image.Image:
    w, h = 32, 64
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 3, 28, 60)
    # Stepped granite plinth (y=40..60)
    box_outline(px, 4, 52, 27, 60, C("stone", 0), C("stone", 3))
    rect(px, 5, 53, 26, 54, C("stone", 5))
    box_outline(px, 7, 39, 24, 52, C("stone", 0), C("stone", 2))
    rect(px, 8, 40, 23, 42, C("stone", 4))
    # Golden shield emblem on plinth front (zero text)
    box_outline(px, 13, 44, 18, 50, C("cha", 1), C("yellow", 4))
    px[15, 46] = C("teal", 5)
    # Bronze/gold heroic armored figure (y=12..39)
    # Cloak
    rect(px, 9, 22, 22, 38, C("cha", 1))
    rect(px, 10, 23, 14, 37, C("cha", 2))
    # Legs & boots
    rect(px, 12, 31, 14, 39, C("yellow", 2))
    rect(px, 17, 31, 19, 39, C("yellow", 1))
    # Torso & pauldrons
    box_outline(px, 10, 20, 21, 31, C("kuro", 0), C("yellow", 3))
    rect(px, 11, 21, 16, 25, C("yellow", 5))
    # Helmeted head
    box_outline(px, 13, 14, 18, 20, C("kuro", 0), C("yellow", 4))
    px[14, 15] = C("white", 5)
    # Raised greatsword pointing skyward
    for sy in range(2, 21):
        px[21, sy] = C("white", 5) if sy < 14 else C("yellow", 4)
        px[22, sy] = C("teal", 4) if sy < 14 else C("cha", 2)
    rect(px, 19, 15, 24, 16, C("yellow", 5))
    return im


def draw_5_guild_flagpoles() -> Image.Image:
    w, h = 48, 64
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 4, 43, 59)
    # Granite curb base
    box_outline(px, 5, 50, 42, 59, C("stone", 0), C("stone", 3))
    rect(px, 6, 51, 41, 53, C("stone", 5))
    banners = [
        (11, "navy", "yellow"),
        (23, "red", "yellow"),
        (35, "teal", "white"),
    ]
    for bx, b_main, b_emb in banners:
        # Steel mast
        for y in range(5, 51):
            px[bx, y] = C("steel", 5 if y % 3 else 3)
            px[bx + 1, y] = C("kuro", 0)
        rect(px, bx - 1, 3, bx + 2, 5, C("yellow", 5))
        # Waving vertical banner
        for y in range(8, 34):
            shift = 1 if (y // 5) % 2 == 0 else 0
            for dx in range(2, 9):
                col = C(b_main, 3 if dx < 6 else 1)
                if dx in (2, 8) or y in (8, 33):
                    col = C("kuro", 0)
                elif 14 <= y <= 20 and 4 <= dx <= 6:
                    col = C(b_emb, 5)
                px[bx + dx + shift, y] = col
    return im


def draw_6_mana_turret() -> Image.Image:
    w, h = 32, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 3, 28, 28)
    # Sandbag & steel tripod base
    box_outline(px, 4, 21, 27, 28, C("kuro", 0), C("earth", 2))
    rect(px, 6, 22, 25, 24, C("straw", 3))
    box_outline(px, 9, 17, 22, 23, C("kuro", 0), C("steel", 2))
    # Armored turret head (3/4)
    box_outline(px, 7, 7, 24, 18, C("kuro", 0), C("navy", 2))
    rect(px, 8, 8, 23, 11, C("steel", 4))
    # Glowing cyan capacitor drum
    box_outline(px, 12, 9, 19, 15, C("navy", 0), C("teal", 4))
    rect(px, 14, 10, 17, 13, C("white", 5))
    # Twin barrels pointing south-west
    for bx in (9, 19):
        box_outline(px, bx, 14, bx + 3, 22, C("kuro", 0), C("steel", 3))
        px[bx + 1, 21] = C("teal", 5)
    return im


def draw_7_monster_cage() -> Image.Image:
    w, h = 48, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 3, 44, 28)
    # Heavy titanium skid base & roof
    box_outline(px, 4, 23, 43, 28, C("kuro", 0), C("steel", 2))
    box_outline(px, 4, 4, 43, 11, C("kuro", 0), C("steel", 3))
    rect(px, 6, 5, 41, 7, C("steel", 5))
    rect(px, 10, 6, 37, 6, C("yellow", 4))
    # Dark interior + glowing shadow monster eyes & chitin claws
    rect(px, 6, 11, 41, 23, C("kuro", 1))
    rect(px, 15, 13, 32, 22, C("navy", 0))
    px[19, 15] = C("pink", 5)
    px[20, 15] = C("yellow", 5)
    px[26, 15] = C("pink", 5)
    px[25, 15] = C("yellow", 5)
    # Reinforced steel & cyan-laser vertical bars
    for bx in range(6, 42, 5):
        rect(px, bx, 11, bx + 1, 23, C("steel", 4))
        if bx + 3 < 41:
            for y in range(12, 23):
                px[bx + 3, y] = C("teal", 4 if y % 2 == 0 else 5)
    return im


def draw_8_archery_targets() -> Image.Image:
    w, h = 48, 32
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 3, 44, 28)
    for tx in (5, 22):
        # A-frame wooden/steel legs
        rect(px, tx + 2, 20, tx + 4, 28, C("wood", 2))
        rect(px, tx + 10, 20, tx + 12, 28, C("wood", 1))
        # Circular 3/4 target boss
        for y in range(5, 22):
            for x in range(tx, tx + 15):
                dist = ((x - (tx + 7)) ** 2 + (y - 13) ** 2) ** 0.5
                if dist <= 7.5:
                    if dist > 6.3:
                        px[x, y] = C("kuro", 0)
                    elif dist > 4.8:
                        px[x, y] = C("white", 4)
                    elif dist > 3.2:
                        px[x, y] = C("blue", 4)
                    elif dist > 1.7:
                        px[x, y] = C("red", 4)
                    else:
                        px[x, y] = C("yellow", 5)
        # Embedded glowing mana arrow
        rect(px, tx + 7, 11, tx + 12, 12, C("teal", 5))
    # Quiver stand on right
    box_outline(px, 38, 13, 44, 27, C("kuro", 0), C("navy", 2))
    for ax in (39, 41, 43):
        rect(px, ax, 8, ax, 13, C("teal", 5))
        px[ax, 7] = C("yellow", 5)
    return im


def draw_9_mana_fountain() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    cx, cy = 32, 38
    # Octagonal/elliptical 3/4 granite fountain basin
    for y in range(20, 60):
        for x in range(4, 60):
            d = (((x - cx) / 26.0) ** 2 + ((y - cy) / 18.0) ** 2) ** 0.5
            if d <= 1.05:
                if d > 0.96:
                    px[x, y] = C("kuro", 0)
                elif d > 0.80:
                    px[x, y] = C("stone", 5 if y < cy else 2)
                elif d > 0.73:
                    px[x, y] = C("stone", 1)
                else:
                    ripple = ((x + y) % 5 == 0) or (abs(d - 0.45) < 0.04)
                    px[x, y] = C("white", 5) if ripple else C("teal", 4 if y < cy else 3)
    # Central pedestal & levitating giant mana crystal (y=5..38)
    box_outline(px, 25, 28, 39, 41, C("kuro", 0), C("stone", 3))
    rect(px, 27, 29, 37, 32, C("yellow", 4))
    for y in range(6, 27):
        half = min(y - 5, 27 - y, 7)
        for x in range(cx - half, cx + half + 1):
            if x in (cx - half, cx + half):
                px[x, y] = C("navy", 0)
            elif x < cx:
                px[x, y] = C("white", 5) if x == cx - half + 1 else C("teal", 5)
            else:
                px[x, y] = C("blue", 4 if y < 16 else 2)
    return im


def draw_10_hazmat_rack() -> Image.Image:
    w, h = 48, 48
    im = Image.new("RGBA", (w, h), TR)
    px = im.load()
    ground_shadow(px, w, h, 3, 44, 44)
    # Steel locker frame (3/4 top canopy + back bar + base platform)
    box_outline(px, 4, 4, 43, 11, C("kuro", 0), C("steel", 4))
    box_outline(px, 4, 38, 43, 44, C("kuro", 0), C("steel", 2))
    rect(px, 5, 11, 7, 38, C("steel", 3))
    rect(px, 40, 11, 42, 38, C("steel", 2))
    rect(px, 7, 14, 40, 15, C("steel", 4))
    # 3 Anti-mana hazmat suits (yellow/orange/teal visors)
    for sx, suit_r in ((9, "yellow"), (20, "yellow"), (31, "teal")):
        # Visored helmet
        box_outline(px, sx + 1, 13, sx + 7, 19, C("kuro", 0), C(suit_r, 4))
        rect(px, sx + 2, 15, sx + 6, 17, C("glass", 4))
        px[sx + 3, 15] = C("white", 5)
        # Suit torso & sleeves
        box_outline(px, sx, 19, sx + 8, 31, C("kuro", 0), C(suit_r, 3))
        rect(px, sx + 2, 21, sx + 6, 24, C("steel", 2))
        # Boots
        rect(px, sx + 1, 31, sx + 3, 38, C("asphalt", 1))
        rect(px, sx + 5, 31, sx + 7, 38, C("asphalt", 1))
    return im


SPECS = [
    ("hg-f18-prop-press-camera-van", "게이트 현장 취재 중계차", "vehicle", 4, 2, ["hunter-gate", "vehicle", "van", "press"], "위성 안테나와 카메라 마스트를 얹은 헌터 게이트 생중계 방송 밴", draw_1_press_van),
    ("hg-f18-prop-broadcast-tripod-rig", "헌터 레이드 생중계 카메라", "prop", 2, 2, ["hunter-gate", "prop", "camera", "broadcast"], "삼각대 위에 거치된 대구경 망원 방송 카메라와 케이블 드럼", draw_2_broadcast_tripod),
    ("hg-f18-prop-mana-barrier-pylon", "이동식 마력 결계 파일런", "tall_furniture", 2, 3, ["hunter-gate", "prop", "pylon", "mana-barrier"], "푸른 마정석 코어와 3중 억제 링으로 마기를 차단하는 이동식 결계 파일런", draw_3_mana_pylon),
    ("hg-f18-prop-awakened-statue-plinth", "초대 S급 헌터 영웅 동상", "landmark", 2, 4, ["hunter-gate", "landmark", "statue", "plaza"], "화강석 좌대 위에서 대검을 치켜든 초대 S급 헌터 황금 청동 기념상", draw_4_hero_statue),
    ("hg-f18-prop-guild-flagpole-trio", "메이저 길드 깃대 열주", "tall_furniture", 3, 4, ["hunter-gate", "prop", "flagpole", "guild"], "화강석 기단 위에 네이비·크림슨·시안 3대 길드 배너가 나부끼는 깃대 열주", draw_5_guild_flagpoles),
    ("hg-f18-prop-mana-turret-empl", "자동 마력포 방어 포탑", "structure", 2, 2, ["hunter-gate", "structure", "turret", "defense"], "모래주머니 진지 위에 설치된 쌍열 마력 캐논 자동 방어 포탑", draw_6_mana_turret),
    ("hg-f18-prop-monster-corpse-cage", "포획 마수 합금 수송 케이지", "container", 3, 2, ["hunter-gate", "container", "cage", "monster"], "마력 레이저 창살 너머 생포된 마수의 안광이 빛나는 티타늄 수송 케이지", draw_7_monster_cage),
    ("hg-f18-prop-academy-archery-target", "아카데미 마력 사격 표적대", "low_furniture", 3, 2, ["hunter-gate", "prop", "target", "academy"], "마력 화살이 꽂힌 2연장 원형 과녁과 화살통 거치대", draw_8_archery_targets),
    ("hg-f18-prop-mana-fountain-plaza", "협회 광장 부유 마정석 분수대", "landmark", 4, 4, ["hunter-gate", "landmark", "fountain", "plaza"], "시안빛 수면 위로 거대 마정석 결정이 부유하는 협회 본부 광장 분수대", draw_9_mana_fountain),
    ("hg-f18-prop-hazmat-suit-rack", "고농도 마기 방호복 거치대", "tall_furniture", 3, 3, ["hunter-gate", "tall_furniture", "hazmat", "gear"], "게이트 진입 전 착용하는 3벌의 항마 방호복·헬멧 철제 거치대", draw_10_hazmat_rack),
]


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    OUT_PIECES.mkdir(parents=True, exist_ok=True)
    meta_out = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        staged: list[tuple[Path, Path]] = []
        for sid, ko, stype, w, h, tags, desc, fn in SPECS:
            im = fn()
            assert im.size == (w * 16, h * 16), f"{sid}: {im.size}"
            sp = tmp_dir / f"{sid}.png"
            im.save(sp)
            rep = verify_sprite(sp, pal, forbid_pure_black=True)
            assert rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0, f"{sid}: {rep}"
            staged.append((sp, OUT_PIECES / f"{sid}.png"))
            meta_out.append({
                "id": sid,
                "name": ko,
                "type": stype,
                "w": w,
                "h": h,
                "tags": tags,
                "description": desc,
            })
            print(f"[PASS] {sid} ({w*16}x{h*16}) colors={rep.unique_colors} pv=0 av=0 pb=0")
        for src, dst in staged:
            os.replace(src, dst)
        mp_tmp = tmp_dir / "meta_v30b.json"
        mp_tmp.write_text(json.dumps(meta_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(mp_tmp, OUT_META)
    print(f"Installed {len(meta_out)} sprites -> {OUT_META}")


if __name__ == "__main__":
    main()
