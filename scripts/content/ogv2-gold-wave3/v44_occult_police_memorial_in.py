#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V44) — Occult Zombie Police Outpost, Holding Cell, Fire Rescue & Memorial Interiors (12 sprites)."""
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
OUT_META = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v44.json"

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


def draw_1_gun_riot_cage() -> Image.Image:
    im = Image.new("RGBA", (48, 48), TR)
    px = im.load()
    ground_shadow(px, 48, 48, 3, 44, 44)
    box_outline(px, 4, 4, 43, 44, C("kuro", 0), C("steel", 1))
    rect(px, 5, 5, 42, 9, C("steel", 4))
    rect(px, 5, 9, 42, 10, C("navy", 2))
    # Left bay: Riot shields & ballistic vests
    for sx in (7, 15):
        box_outline(px, sx, 13, sx + 6, 28, C("navy", 0), C("glass", 3))
        rect(px, sx + 1, 18, sx + 5, 20, C("yellow", 4))
    rect(px, 8, 30, 20, 40, C("navy", 2))
    # Right bay: Vertical locked shotgun/rifle barrels + ammo boxes
    rect(px, 24, 11, 25, 43, C("steel", 3))
    for gx in (28, 32, 36, 39):
        rect(px, gx, 14, gx + 1, 31, C("asphalt", 2))
        rect(px, gx, 27, gx + 1, 32, C("wood", 2))
    box_outline(px, 27, 34, 40, 41, C("kuro", 0), C("moss", 2))
    # Wire mesh overlay hatch lines
    for y in range(12, 42, 5):
        for x in range(6, 42, 5):
            px[x, y] = C("steel", 4)
    return im


def draw_2_quarantine_whiteboard() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    box_outline(px, 3, 3, 44, 28, C("kuro", 0), C("steel", 4))
    box_outline(px, 5, 5, 42, 25, C("steel", 1), C("white", 4))
    # Pinned district map sheet + photos + red yarn investigation lines (zero text)
    box_outline(px, 8, 7, 25, 21, C("stone", 2), C("kinari", 4))
    rect(px, 10, 13, 23, 14, C("blue", 3))
    box_outline(px, 13, 10, 19, 17, C("red", 4), C("yellow", 4))
    for px_x, px_y in ((29, 8), (36, 9), (30, 16), (37, 17)):
        box_outline(px, px_x, px_y, px_x + 4, px_y + 5, C("stone", 1), C("coolwhite", 3))
        px[px_x + 2, px_y] = C("red", 5)
    for i in range(12):
        px[18 + i, 12 + (i % 3)] = C("red", 4)
    # Marker tray at bottom
    rect(px, 10, 26, 37, 27, C("steel", 3))
    rect(px, 14, 25, 18, 26, C("red", 4))
    rect(px, 21, 25, 25, 26, C("blue", 4))
    return im


def draw_3_cctv_rack() -> Image.Image:
    im = Image.new("RGBA", (48, 48), TR)
    px = im.load()
    ground_shadow(px, 48, 48, 3, 44, 44)
    box_outline(px, 4, 4, 43, 44, C("kuro", 0), C("asphalt", 1))
    rect(px, 5, 5, 42, 8, C("steel", 3))
    # 3x2 bank of CRT/LCD CCTV screens
    for row_i, sy in enumerate((10, 22)):
        for col_i, sx in enumerate((6, 18, 30)):
            box_outline(px, sx, sy, sx + 10, sy + 9, C("kuro", 0), C("teal", 1 if (row_i + col_i) != 2 else 3))
            if (row_i, col_i) == (0, 2):
                # Static snow + red alert LED
                for y in range(sy + 1, sy + 8, 2):
                    for x in range(sx + 1, sx + 9, 2):
                        px[x, y] = C("coolwhite", 4)
                px[sx + 8, sy + 7] = C("red", 5)
            else:
                rect(px, sx + 2, sy + 2, sx + 8, sy + 4, C("teal", 3))
                rect(px, sx + 4, sy + 4, sx + 6, sy + 7, C("kuro", 0))
    # DVR recorder deck at bottom
    box_outline(px, 7, 34, 40, 42, C("kuro", 0), C("steel", 2))
    for lx in (10, 13, 16):
        px[lx, 37] = C("green", 4)
    px[36, 37] = C("red", 5)
    return im


def draw_4_police_dispatch_desk() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    ground_shadow(px, 48, 32, 3, 44, 28)
    box_outline(px, 4, 9, 43, 18, C("kuro", 0), C("tile", 3))
    rect(px, 5, 10, 42, 12, C("coolwhite", 4))
    box_outline(px, 5, 18, 42, 28, C("kuro", 0), C("navy", 2))
    rect(px, 6, 20, 41, 21, C("yellow", 4))
    # Dual monitors + VHF base radio mic + case binders
    box_outline(px, 8, 4, 18, 12, C("kuro", 0), C("blue", 3))
    box_outline(px, 19, 4, 28, 12, C("kuro", 0), C("teal", 3))
    box_outline(px, 31, 7, 38, 13, C("kuro", 0), C("asphalt", 2))
    px[33, 9] = C("green", 4)
    px[36, 5] = C("steel", 4)
    px[36, 6] = C("steel", 4)
    rect(px, 39, 8, 41, 13, C("blue", 4))
    return im


def draw_5_evidence_cabinet() -> Image.Image:
    im = Image.new("RGBA", (32, 48), TR)
    px = im.load()
    ground_shadow(px, 32, 48, 4, 27, 44)
    box_outline(px, 6, 8, 25, 44, C("kuro", 0), C("steel", 3))
    rect(px, 7, 9, 24, 12, C("steel", 5))
    for dy in (14, 22, 30, 37):
        box_outline(px, 8, dy, 23, dy + 6, C("steel", 1), C("steel", 2))
        rect(px, 13, dy + 2, 18, dy + 3, C("coolwhite", 4))
    # Yellow quarantine seal tape + cursed crimson wooden box on top
    for i in range(12):
        px[9 + i, 16 + i] = C("yellow", 4)
    box_outline(px, 10, 3, 21, 9, C("kuro", 0), C("aka", 2))
    rect(px, 14, 4, 17, 8, C("yellow", 4))
    return im


def draw_6_holding_cell_bars() -> Image.Image:
    im = Image.new("RGBA", (64, 48), TR)
    px = im.load()
    ground_shadow(px, 64, 48, 2, 61, 45)
    # Interior cell wooden bench behind bars
    box_outline(px, 10, 22, 42, 30, C("kuro", 0), C("wood", 2))
    rect(px, 11, 23, 41, 25, C("wood", 4))
    # Heavy steel top header rail & bottom floor sill
    box_outline(px, 3, 4, 60, 10, C("kuro", 0), C("steel", 3))
    rect(px, 4, 5, 59, 6, C("steel", 5))
    box_outline(px, 3, 41, 60, 45, C("kuro", 0), C("steel", 2))
    rect(px, 3, 24, 60, 26, C("steel", 3))
    # Vertical steel jail bars + sliding door lockbox
    for bx in range(5, 59, 5):
        rect(px, bx, 10, bx + 1, 41, C("steel", 4))
        px[bx + 2, 12] = C("kuro", 0)
    box_outline(px, 43, 21, 50, 29, C("kuro", 0), C("steel", 4))
    px[46, 25] = C("yellow", 4)
    return im


def draw_7_fire_turnout_rack() -> Image.Image:
    im = Image.new("RGBA", (48, 48), TR)
    px = im.load()
    ground_shadow(px, 48, 48, 3, 44, 44)
    box_outline(px, 4, 4, 43, 44, C("kuro", 0), C("steel", 2))
    rect(px, 5, 5, 42, 9, C("red", 3))
    for bx in (7, 19, 31):
        # Yellow firefighter helmet on top shelf
        box_outline(px, bx + 2, 11, bx + 8, 16, C("kuro", 0), C("yellow", 4))
        # Tan/orange turnout coat with reflective yellow-lime bands
        box_outline(px, bx + 1, 17, bx + 9, 33, C("kuro", 0), C("orange", 3 if bx != 19 else 2))
        rect(px, bx + 2, 24, bx + 8, 25, C("yellow", 5))
        rect(px, bx + 2, 29, bx + 8, 30, C("coolwhite", 5))
        # Boots / yellow SCBA tank
        rect(px, bx + 2, 35, bx + 4, 42, C("asphalt", 1))
        rect(px, bx + 6, 35, bx + 8, 42, C("yellow", 4))
    return im


def draw_8_interrogation_table() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    ground_shadow(px, 48, 32, 6, 41, 28)
    # Two steel chairs + stark steel interrogation table
    box_outline(px, 18, 3, 29, 11, C("kuro", 0), C("steel", 2))
    box_outline(px, 9, 10, 38, 21, C("kuro", 0), C("steel", 3))
    rect(px, 10, 11, 37, 13, C("coolwhite", 3))
    rect(px, 11, 21, 13, 28, C("steel", 1))
    rect(px, 34, 21, 36, 28, C("steel", 1))
    # Gooseneck desk lamp + cassette recorder + handcuffs
    rect(px, 13, 6, 16, 12, C("yellow", 5))
    px[15, 13] = C("white", 5)
    box_outline(px, 21, 13, 27, 17, C("kuro", 0), C("asphalt", 1))
    px[23, 15] = C("red", 4)
    rect(px, 30, 14, 34, 16, C("steel", 5))
    return im


def draw_9_funeral_altar() -> Image.Image:
    im = Image.new("RGBA", (64, 48), TR)
    px = im.load()
    ground_shadow(px, 64, 48, 3, 60, 44)
    # 3-tier white chrysanthemum memorial flower bank (빈소 국화 제단)
    box_outline(px, 5, 28, 58, 44, C("kuro", 0), C("darkwood", 1))
    rect(px, 6, 30, 57, 42, C("white", 4))
    box_outline(px, 8, 12, 55, 30, C("foliage", 0), C("foliage", 2))
    for y in range(13, 29, 3):
        for x in range(10, 54, 4):
            rect(px, x, y, x + 2, y + 2, C("white", 5 if (x + y) % 2 == 0 else 3))
            px[x + 1, y + 1] = C("yellow", 4)
    # Blank silver/grey memorial frame wrapped in black mourning ribbons (zero face/text)
    box_outline(px, 26, 4, 37, 18, C("kuro", 0), C("steel", 3))
    px[27, 5] = C("kuro", 0)
    px[36, 5] = C("kuro", 0)
    # Twin burning candles + brass incense burner in front
    for cx in (18, 45):
        rect(px, cx, 24, cx + 1, 30, C("white", 5))
        px[cx, 22] = C("orange", 5)
        px[cx, 23] = C("yellow", 5)
    box_outline(px, 29, 27, 34, 32, C("cha", 0), C("yellow", 4))
    return im


def draw_10_sealed_coffin() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    ground_shadow(px, 48, 32, 3, 44, 27)
    # Wooden trestles + 3/4 paulownia wooden coffin
    rect(px, 9, 22, 13, 27, C("darkwood", 1))
    rect(px, 34, 22, 38, 27, C("darkwood", 1))
    box_outline(px, 5, 8, 42, 23, C("kuro", 0), C("wood", 3))
    rect(px, 6, 9, 41, 14, C("wood", 5))
    rect(px, 6, 15, 41, 15, C("darkwood", 0))
    # Straw geumjul binding ropes + yellow talisman seals
    for rx in (13, 24, 34):
        rect(px, rx, 8, rx + 2, 23, C("straw", 4))
        px[rx + 1, 12] = C("red", 4)
    rect(px, 18, 10, 21, 17, C("yellow", 4))
    px[19, 13] = C("red", 4)
    return im


def draw_11_occult_book_stacks() -> Image.Image:
    im = Image.new("RGBA", (48, 48), TR)
    px = im.load()
    ground_shadow(px, 48, 48, 3, 44, 44)
    box_outline(px, 5, 4, 42, 44, C("kuro", 0), C("darkwood", 1))
    rect(px, 6, 5, 41, 8, C("cedar", 3))
    for sy in (10, 21, 32):
        rect(px, 7, sy + 8, 40, sy + 9, C("cedar", 3))
        for bx in range(8, 39, 3):
            r_col = ("red", "navy", "straw", "moss", "cha")[(bx + sy) % 5]
            rect(px, bx, sy + 1, bx + 1, sy + 7, C(r_col, 3))
    # Skull paperweight & brass candle on top cornice
    box_outline(px, 12, 1, 16, 5, C("kuro", 0), C("kinari", 4))
    rect(px, 31, 1, 34, 5, C("yellow", 4))
    return im


def draw_12_battery_inverter() -> Image.Image:
    im = Image.new("RGBA", (48, 32), TR)
    px = im.load()
    ground_shadow(px, 48, 32, 3, 44, 28)
    box_outline(px, 4, 6, 43, 28, C("kuro", 0), C("steel", 2))
    rect(px, 5, 7, 42, 9, C("steel", 4))
    # Yellow sine-wave inverter unit on top shelf + 4 lead-acid batteries below
    box_outline(px, 7, 9, 24, 16, C("kuro", 0), C("yellow", 4))
    px[10, 12] = C("green", 5)
    px[13, 12] = C("green", 4)
    box_outline(px, 27, 9, 40, 16, C("kuro", 0), C("asphalt", 2))
    rect(px, 30, 11, 37, 14, C("teal", 4))
    for bx in (7, 16, 25, 34):
        box_outline(px, bx, 18, bx + 7, 26, C("kuro", 0), C("navy", 2))
        px[bx + 1, 18] = C("red", 4)
        px[bx + 5, 18] = C("blue", 4)
    return im


SPECS = [
    ("oz-f18-in-gun-riot-gear-cage", "파출소 총기·진압방패 무기고", "tall_furniture", 3, 3, {}, ["occult-zombie", "indoor", "police", "armory"], "진압방패·방탄조끼·산탄총이 철망 안에 잠긴 파출소 무기고", draw_1_gun_riot_cage),
    ("oz-f18-in-quarantine-map-whiteboard", "감염 확산 구역 상황 화이트보드", "wall_mounted", 3, 2, {"hang": True}, ["occult-zombie", "indoor", "police", "whiteboard"], "격리 구역 지도와 붉은 실 동선이 핀으로 고정된 수사 상황 화이트보드", draw_2_quarantine_whiteboard),
    ("oz-f18-in-cctv-monitor-rack", "방역 상황실 감시카메라 모니터 랙", "tall_furniture", 3, 3, {}, ["occult-zombie", "indoor", "police", "cctv"], "어두운 복도와 노이즈 화면이 비치는 6분할 보안 CCTV 모니터 랙", draw_3_cctv_rack),
    ("oz-f18-in-police-dispatch-desk", "파출소 당직 무전 데스크", "low_furniture", 3, 2, {}, ["occult-zombie", "indoor", "police", "desk"], "기지국 무전기와 듀얼 모니터가 놓인 파출소 당직 상황 데스크", draw_4_police_dispatch_desk),
    ("oz-f18-in-evidence-steel-cabinet", "기괴 사건 증거물 철제 캐비닛", "tall_furniture", 2, 3, {}, ["occult-zombie", "indoor", "police", "cabinet"], "노란 폴리스 테이프와 봉인된 붉은 함이 얹힌 4단 증거물 캐비닛", draw_5_evidence_cabinet),
    ("oz-f18-in-holding-cell-bars", "파출소 유치장 쇠창살 격벽", "structure", 4, 3, {}, ["occult-zombie", "indoor", "police", "cell"], "나무 벤치가 놓인 파출소 유치장 강철 쇠창살 격벽과 미닫이 창살문", draw_6_holding_cell_bars),
    ("oz-f18-in-fire-turnout-gear-rack", "소방대 방화복·산소통 거치장", "tall_furniture", 3, 3, {}, ["occult-zombie", "indoor", "fire", "locker"], "형광 반사띠 방화복·헬멧·공기호흡기가 걸린 소방안전센터 장비장", draw_7_fire_turnout_rack),
    ("oz-f18-in-interrogation-table", "조사실 철제 책상·스탠드", "low_furniture", 3, 2, {}, ["occult-zombie", "indoor", "police", "table"], "밝은 관절 스탠드와 녹음기·수갑이 놓인 취조실 철제 테이블", draw_8_interrogation_table),
    ("oz-f18-in-funeral-altar-chrysanthemum", "장례식장 백국화 분향 빈소 제단", "tall_furniture", 4, 3, {}, ["occult-zombie", "indoor", "funeral", "altar"], "하얀 국화꽃 단과 촛불·향로가 차려진 장례식장 분향 빈소 제단", draw_9_funeral_altar),
    ("oz-f18-in-closed-wooden-coffin", "삼베·금줄 감긴 오동나무 관", "low_furniture", 3, 2, {}, ["occult-zombie", "indoor", "funeral", "coffin"], "금줄과 노란 부적으로 단단히 봉인된 오동나무 목관", draw_10_sealed_coffin),
    ("oz-f18-in-occult-book-stacks", "고서점 민속학·기담 책장", "tall_furniture", 3, 3, {}, ["occult-zombie", "indoor", "bookshop", "bookshelf"], "고서와 민속학 문헌이 빽빽하게 꽂힌 기담 고서점 고목 책장", draw_11_occult_book_stacks),
    ("oz-f18-in-emergency-generator-in", "실내 비상 배터리 인버터 뱅크", "low_furniture", 3, 2, {}, ["occult-zombie", "indoor", "power", "battery"], "정전 시 대피소 전력을 공급하는 납축전지와 인버터 뱅크", draw_12_battery_inverter),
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
            meta_out.append({
                "id": sid,
                "name": ko,
                "type": stype,
                "w": w,
                "h": h,
                **extra,
                "tags": tags,
                "description": desc,
            })
            print(f"[PASS] {sid} ({w*16}x{h*16}) colors={rep.unique_colors} pv=0 av=0 pb=0")
        for src, dst in staged:
            os.replace(src, dst)
        mp_tmp = tmp_dir / "meta_v44.json"
        mp_tmp.write_text(json.dumps(meta_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(mp_tmp, OUT_META)
    print(f"Installed {len(meta_out)} sprites -> {OUT_META}")


if __name__ == "__main__":
    main()
