#!/usr/bin/env python3
"""modern_city 지면 8방 47-블롭 오토타일 2종(잔디 위 흙길 · 잔디 위 읍내 판석)을 번들 시트 끝에 덧붙여 굽는다.

  python3 scripts/content/modern-city-street/bake_ground_autotiles.py [--dry]

- 덧붙이기 전용(앞 번호 불변). 번호는 이름 핀(ground-at:<id>:<canon_mask>)으로 고정한다 — 다시 구워도 같은 칸.
- 기존 시트 높이 8160px(24456칸, 48열) + 94칸 = 24550칸 ≤ 24576칸(512줄 × 16px = 8192px WebGL 안전 상한 이내).
- 생성형 이미지 없음. 기존 modern_city 시트의 mc:lawn(10743), tile:22(모래/흙길), mc-prop-kr-pave-eupnae(20047)
  원본 화소·팔레트만 조합해 16주기 유기적 풀 가장자리 + 3/4 연석 가장자리 47-블롭 오토타일을 결정론적으로 합성한다.
- 순서: bake_tileset.py → bake_interior → bake_green → bake_anim → bake_kr → bake_story → 이것.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))

PNG = os.path.join(ROOT, 'public/assets/modern-city/modern-city-chipset.png')
DEF = os.path.join(ROOT, 'src/assets/modernCityTileset.json')
SHEET = os.path.join(ROOT, 'src/assets/modernCitySheet.json')
PINS = os.path.join(ROOT, 'tiledata/modern-city/pins.json')
OWN_DIR = os.path.join(ROOT, 'tiledata/modern-city/ground-autotiles')
OWN = os.path.join(OWN_DIR, 'baked.json')
REPORT = os.path.join(OWN_DIR, 'bake-report.json')

T = 16
# OPRN 표준 8방 비트마스크 (src/project/defaults/autotileEngine.ts AUTOTILE_DIR 와 동일)
DIRS = dict(N=1, E=2, S=4, W=8, NE=16, SE=32, SW=64, NW=128)


def canon(m: int) -> int:
    n, e, s, w = m & 1, m & 2, m & 4, m & 8
    out = m & 15
    if n and e:
        out |= m & 16
    if s and e:
        out |= m & 32
    if s and w:
        out |= m & 64
    if n and w:
        out |= m & 128
    return out


CANON = sorted({canon(m) for m in range(256)})
assert len(CANON) == 47


def h01(x: int, y: int, s: int) -> float:
    n = (x * 374761393 + y * 668265263 + s * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF


def read_tile(sheet_arr: np.ndarray, tid: int, tpr: int) -> np.ndarray:
    x, y = (tid % tpr) * T, (tid // tpr) * T
    return sheet_arr[y:y + T, x:x + T].copy()


# 16주기 완만한 풀 침투 깊이 프로필 (직선 도로가 들쭉날쭉 톱니처럼 보이지 않게 진폭 1~2px로 절제, 끝-처음 연속)
DIRT_GRASS_PROFILE = {
    'N': [2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 1, 2, 2, 3, 2],
    'S': [2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 2, 2],
    'W': [2, 2, 2, 3, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2],
    'E': [2, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 2, 2],
}


def build_dirt_on_grass_tiles(dirt_tex: np.ndarray, lawn_tex: np.ndarray) -> dict[int, np.ndarray]:
    """시골 흙길(tile:22 계열)이 mc:lawn 잔디와 유기적 풀끝·흙그늘로 자연스럽게 이어지는 47-블롭 타일."""
    # 원본 modern_city 잔디/모래 팔레트에서 뽑은 자연스러운 경계 램프
    GRASS_DARK = (0x3D, 0x7B, 0x37, 255)   # mc:lawn 최저 명도(풀뿌리 그늘)
    GRASS_MID = (0x4A, 0x8D, 0x42, 255)    # mc:lawn 중암 녹색
    GRASS_LIGHT = (0x64, 0xAC, 0x59, 255)  # mc:lawn 밝은 풀끝
    DIRT_EDGE = (0xC6, 0xA9, 0x7C, 255)    # tile:22 #ddbf91 보다 1단 짙은 흙 가장자리
    DIRT_DARK = (0xA8, 0x8F, 0x67, 255)    # 풀밑 흙 그림자

    # 몸통(dirt_tex)에 아주 미세한 16주기 자갈·발자국 질감만 더해 평면감 완화
    body = dirt_tex.copy()
    for y in range(T):
        for x in range(T):
            k = h01(x, y, 73)
            if k < 0.045:
                body[y, x] = DIRT_EDGE

    tiles: dict[int, np.ndarray] = {}
    for m in CANON:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
        cell = body.copy()

        for y in range(T):
            for x in range(T):
                # 각 열린 방향(바깥=잔디)까지의 유기적 침투 여유 계산
                outside = False
                rim_kind = None  # 'shadow' | 'tuft' | 'dirt_edge'
                best_margin = 99

                # 4변(직선 가장자리): 유기적 16주기 풀 프로필
                checks = []
                if not n:
                    checks.append(('N', y - DIRT_GRASS_PROFILE['N'][x]))
                if not s:
                    checks.append(('S', (15 - y) - DIRT_GRASS_PROFILE['S'][x]))
                if not w:
                    checks.append(('W', x - DIRT_GRASS_PROFILE['W'][y]))
                if not e:
                    checks.append(('E', (15 - x) - DIRT_GRASS_PROFILE['E'][y]))

                # 바깥 둥근 모서리(인접 2변이 모두 잔디): 부드러운 원호(radius ~5.4px)로 직각 깎기
                if not n and not w:
                    d = math.hypot(max(0.0, 5.5 - x), max(0.0, 5.5 - y))
                    checks.append(('NW_OUT', round(3.0 - d)))
                if not n and not e:
                    d = math.hypot(max(0.0, x - 9.5), max(0.0, 5.5 - y))
                    checks.append(('NE_OUT', round(3.0 - d)))
                if not s and not w:
                    d = math.hypot(max(0.0, 5.5 - x), max(0.0, y - 9.5))
                    checks.append(('SW_OUT', round(3.0 - d)))
                if not s and not e:
                    d = math.hypot(max(0.0, x - 9.5), max(0.0, y - 9.5))
                    checks.append(('SE_OUT', round(3.0 - d)))

                # 안쪽 오목 모서리(양쪽 직교 이웃은 흙길인데 대각만 잔디): 둥근 풀포기 파고듦
                if n and w and not nw:
                    d = math.hypot(x + 0.5, y + 0.5)
                    checks.append(('NW_IN', int(math.floor(d - 3.6))))
                if n and e and not ne:
                    d = math.hypot(15.5 - x, y + 0.5)
                    checks.append(('NE_IN', int(math.floor(d - 3.6))))
                if s and w and not sw:
                    d = math.hypot(x + 0.5, 15.5 - y)
                    checks.append(('SW_IN', int(math.floor(d - 3.6))))
                if s and e and not se:
                    d = math.hypot(15.5 - x, 15.5 - y)
                    checks.append(('SE_IN', int(math.floor(d - 3.6))))

                for side, margin in checks:
                    if margin < best_margin:
                        best_margin = margin
                        rim_kind = side

                if best_margin < 0:
                    outside = True
                if outside:
                    # 바깥쪽은 원본 mc:lawn 픽셀 그대로 복사 → 잔디와 100% 무봉합 연결
                    cell[y, x] = lawn_tex[y, x]
                    # 흙길 바로 앞(margin == -1) 풀뿌리 경계에 짙은 풀끝/밝은 풀잎 1px 포인트
                    if best_margin == -1:
                        k = h01(x, y, 19)
                        if rim_kind in ('N', 'W', 'NW_OUT', 'NW_IN'):
                            cell[y, x] = GRASS_DARK if k < 0.55 else GRASS_MID
                        else:
                            cell[y, x] = GRASS_LIGHT if k < 0.35 else GRASS_MID
                elif best_margin == 0:
                    # 흙길 최외곽 1px: 북/서쪽엔 풀에 살짝 가린 그늘, 남/동쪽엔 따뜻한 흙 경계
                    k = h01(x, y, 37)
                    if rim_kind in ('N', 'W', 'NW_OUT', 'NW_IN'):
                        cell[y, x] = DIRT_DARK if k < 0.65 else DIRT_EDGE
                    else:
                        cell[y, x] = DIRT_EDGE if k < 0.75 else body[y, x]
                elif best_margin == 1:
                    if h01(x, y, 59) < 0.35:
                        cell[y, x] = DIRT_EDGE

        tiles[m] = cell
    return tiles


def build_pave_on_grass_tiles(pave_tex: np.ndarray, lawn_tex: np.ndarray) -> dict[int, np.ndarray]:
    """읍내 판석 보도(mc-prop-kr-pave-eupnae)가 mc:lawn 잔디 위 3/4 돌연석과 풀그늘로 올라앉는 47-블롭 타일."""
    # pave-eupnae 원본 팔레트(#6f6a7c..#a09ba1) + 잔디 그림자(#3d7b37)
    GRASS_SHADOW = (0x3D, 0x7B, 0x37, 255)
    STONE_LINE = (0x54, 0x50, 0x62, 255)    # 판석 외곽선(원본 최저명도보다 1단 깊게)
    STONE_DARK = (0x6F, 0x6A, 0x7C, 255)    # 원본 pave 최암부(3/4 앞면 하단)
    STONE_MID = (0x85, 0x80, 0x8D, 255)     # 원본 pave 중명도(3/4 앞면 상단)
    STONE_HI = (0xA6, 0xA2, 0xAC, 255)      # 윗면 햇빛 베벨 하이라이트

    tiles: dict[int, np.ndarray] = {}
    for m in CANON:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
        cell = pave_tex.copy()

        # 각 화소가 판석 안쪽인지 판별 (바깥 여백: N/W/E=2px, S=3px(앞면+그림자 공간), 둥근 모서리)
        def in_slab(px: int, py: int) -> bool:
            if not n and py < 2:
                return False
            if not w and px < 2:
                return False
            if not e and px > 13:
                return False
            if not s and py > 11:
                return False
            # 바깥 모서리 1px 둥글리기
            if not n and not w and (px + py < 5):
                return False
            if not n and not e and ((15 - px) + py < 5):
                return False
            if not s and not w and (px + (11 - py) < 3):
                return False
            if not s and not e and ((15 - px) + (11 - py) < 3):
                return False
            # 안쪽 오목 모서리
            if n and w and not nw and px < 2 and py < 2:
                return False
            if n and e and not ne and px > 13 and py < 2:
                return False
            if s and w and not sw and px < 2 and py > 11:
                return False
            if s and e and not se and px > 13 and py > 11:
                return False
            return True

        mask_in = np.zeros((T, T), dtype=bool)
        for y in range(T):
            for x in range(T):
                mask_in[y, x] = in_slab(x, y)

        for y in range(T):
            for x in range(T):
                if mask_in[y, x]:
                    # 윗면 가장자리 베벨
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    if up_out or lt_out:
                        cell[y, x] = STONE_HI
                    elif dn_out:
                        cell[y, x] = STONE_HI if (x % 8 != 0) else STONE_DARK
                    elif rt_out:
                        cell[y, x] = STONE_MID
                else:
                    # 바깥: 남쪽 3/4 연석 앞면(2px) + 풀밭 드리운 그림자(1px) + 잔디
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    above3 = y >= 3 and mask_in[y - 3, x]
                    adj_card = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        # 3/4 앞면 상단 (8px 마디 줄눈)
                        cell[y, x] = STONE_LINE if (x % 8 == 0) else STONE_MID
                    elif above2:
                        # 3/4 앞면 하단
                        cell[y, x] = STONE_LINE if (x % 8 == 0) else STONE_DARK
                    elif above3:
                        # 풀밭에 지는 1px 그림자
                        cell[y, x] = GRASS_SHADOW
                    elif adj_card:
                        # 북·동·서 1px 석재 테두리
                        cell[y, x] = STONE_LINE
                    else:
                        cell[y, x] = lawn_tex[y, x]

        tiles[m] = cell
    return tiles


def apply(root: str = ROOT, dry: bool = False) -> dict:
    png_path = os.path.join(root, 'public/assets/modern-city/modern-city-chipset.png')
    def_path = os.path.join(root, 'src/assets/modernCityTileset.json')
    sheet_path = os.path.join(root, 'src/assets/modernCitySheet.json')
    pins_path = os.path.join(root, 'tiledata/modern-city/pins.json')
    own_path = os.path.join(root, 'tiledata/modern-city/ground-autotiles/baked.json')
    rep_path = os.path.join(root, 'tiledata/modern-city/ground-autotiles/bake-report.json')

    data = json.load(open(def_path, encoding='utf-8'))
    pins = json.load(open(pins_path, encoding='utf-8'))
    own = json.load(open(own_path, encoding='utf-8')) if os.path.exists(own_path) else {'version': 1, 'cells': {}}

    old_img = Image.open(png_path).convert('RGBA')
    old_arr = np.asarray(old_img)
    count0, tpr = data['count'], data['tilesPerRow']

    # 기준 질감 추출 (기존 시트의 원본 타일)
    lawn_group = next(g for g in data['tileGroups'] if g['id'] == 'mc:lawn')
    lawn_tid = lawn_group['tileIds'][0]
    pave_kit = next(k for k in data['structureKits'] if k['id'] == 'mc-prop-kr-pave-eupnae')
    pave_tid = pave_kit['rows'][0]['tiles'][0]
    dirt_tid = 22

    lawn_tex = read_tile(old_arr, lawn_tid, tpr)
    dirt_tex = read_tile(old_arr, dirt_tid, tpr)
    pave_tex = read_tile(old_arr, pave_tid, tpr)

    specs = [
        (
            'mc-at-dirt-on-grass',
            '시골 흙길·마당 (잔디 위 8방 오토타일)',
            '시골 비포장 흙길과 마당(mc:lawn 잔디와 풀끝이 유기적으로 이어지는 47-블롭 오토타일). organic:true 와 함께 쓰면 사각 계단 없이 굽은 흙길·마당을 그린다.',
            ['modern-city', '오토타일', '흙길', '시골', '마당', 'dirt', 'country:kr'],
            build_dirt_on_grass_tiles(dirt_tex, lawn_tex),
        ),
        (
            'mc-at-pave-on-grass',
            '읍내 판석 보도 (잔디 위 8방 오토타일)',
            '한국 읍내·공원 판석 포장(mc:lawn 잔디 위 3/4 돌연석으로 올라앉는 47-블롭 오토타일). 건물 앞마당·정류장·작은 쉼터가 잔디 위에 자연스럽게 앉는다.',
            ['modern-city', '오토타일', '판석', '보도', '광장', 'pave', 'country:kr'],
            build_pave_on_grass_tiles(pave_tex, lawn_tex),
        ),
    ]

    count = max([count0] + [v + 1 for v in own['cells'].values()])
    mine: dict[int, tuple[np.ndarray, str, str, list[str]]] = {}
    new_autotiles = []
    new_groups = []
    added = 0

    def slot(name: str) -> int:
        nonlocal count, added
        if name in own['cells']:
            return own['cells'][name]
        tid = count
        count += 1
        added += 1
        own['cells'][name] = tid
        pins['cells'][name] = tid
        return tid

    for at_id, at_name, at_desc, at_tags, tile_map in specs:
        canon_to_tid: dict[int, int] = {}
        for m in CANON:
            tid = slot(f'ground-at:{at_id}:{m}')
            canon_to_tid[m] = tid
            mine[tid] = (
                tile_map[m],
                f'{at_name} (mask {m})',
                at_desc,
                at_tags,
            )
        members = sorted(canon_to_tid.values())
        vm = {str(m): canon_to_tid[canon(m)] for m in range(256)}
        new_autotiles.append({
            'id': at_id,
            'name': at_name,
            'neighborhood': 8,
            'memberTileIds': members,
            'connectTileIds': members,
            'variantMap': vm,
            'layer': 'lower',
            'edgeConnects': True,
        })
        new_groups.append({
            'id': f'mc:at-{at_id.removeprefix("mc-at-")}',
            'name': at_name,
            'role': 'terrain',
            'defaultLayer': 'lower',
            'layerHome': 'lower',
            'tileIds': members,
            'description': at_desc,
            'placementRules': '덩이·길로 칠하면 8방 47-블롭 가장자리가 mc:lawn 잔디와 자동으로 이어진다.',
            'source': 'bundled-default',
            'confidence': 'high',
        })

    rows_n = math.ceil(count / tpr)
    assert rows_n * T <= 8192, f'sheet height {rows_n * T} exceeds 8192px cap (count={count})'

    sheet = Image.new('RGBA', (tpr * T, max(rows_n * T, old_img.height)), (0, 0, 0, 0))
    sheet.paste(old_img, (0, 0))
    for tid, (arr_cell, *_rest) in mine.items():
        x, y = (tid % tpr) * T, (tid // tpr) * T
        sheet.paste(Image.fromarray(arr_cell, 'RGBA'), (x, y))

    # 앞 번호 화소 불변 검증
    a1 = np.asarray(sheet)[:old_img.height]
    changed = [
        t for t in range(min(count0, (old_img.height // T) * tpr))
        if t not in mine and not np.array_equal(
            old_arr[(t // tpr) * T:(t // tpr) * T + T, (t % tpr) * T:(t % tpr) * T + T],
            a1[(t // tpr) * T:(t // tpr) * T + T, (t % tpr) * T:(t % tpr) * T + T],
        )
    ]
    assert not changed, ('앞 번호 그림이 바뀌었다', changed[:10])

    PASS = {'up': True, 'down': True, 'left': True, 'right': True}
    SOLID = {'up': False, 'down': False, 'left': False, 'right': False}
    for key in ('passability', 'priority', 'terrain', 'tileMeta'):
        while len(data[key]) < count:
            if key == 'passability':
                data[key].append(dict(SOLID))
            elif key == 'priority':
                data[key].append('lower')
            elif key == 'terrain':
                data[key].append(0)
            else:
                data[key].append({'label': '', 'description': '사용하지 않는 칸.', 'source': 'unknown'})

    for tid, (_arr_cell, label, desc, tags) in mine.items():
        data['passability'][tid] = dict(PASS)
        data['priority'][tid] = 'lower'
        data['terrain'][tid] = 0
        data['tileMeta'][tid] = {
            'label': label,
            'description': desc,
            'role': 'terrain',
            'passage': 'passable',
            'defaultLayer': 'lower',
            'tags': tags,
            'source': 'bundled-default',
            'confidence': 'high',
            'repeatability': 'auto',
        }

    data['count'] = count
    if data.get('libraryEnd') is not None:
        data['libraryEnd'] = count

    new_at_ids = {a['id'] for a in new_autotiles}
    data['autotileGroups'] = [a for a in data.get('autotileGroups', []) if a['id'] not in new_at_ids] + new_autotiles
    new_tg_ids = {g['id'] for g in new_groups}
    data['tileGroups'] = [g for g in data.get('tileGroups', []) if g['id'] not in new_tg_ids] + new_groups

    report = {
        'count_before': count0,
        'count_after': count,
        'added_cells': added,
        'owned_cells': len(mine),
        'sheet': [sheet.width, sheet.height],
        'free_slots_under_8192': (8192 // T) * tpr - count,
        'autotiles': [a['id'] for a in new_autotiles],
        'sources': {'lawn': lawn_tid, 'dirt': dirt_tid, 'pave': pave_tid},
    }
    if dry:
        return report

    sheet.save(png_path, optimize=True)
    with open(def_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
    with open(sheet_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps({'count': count, 'tilesPerRow': tpr}, ensure_ascii=False, separators=(',', ': ')) + '\n')
    pins['count'] = count
    with open(pins_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(pins, ensure_ascii=False, separators=(',', ':')) + '\n')
    os.makedirs(os.path.dirname(own_path), exist_ok=True)
    with open(own_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(own, ensure_ascii=False, indent=2) + '\n')
    with open(rep_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description='modern_city 47-블롭 지면 오토타일 덧붙이기')
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()
    rep = apply(dry=args.dry)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
