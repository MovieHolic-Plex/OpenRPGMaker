#!/usr/bin/env python3
"""야외 칩셋 7종(desert_east, murim_wuxia, sengoku_edo, sky_island, prehistoric, modern_campus, wasteland_ruins)의
지면 8방 47-블롭 오토타일 21종을 각 번들 시트 끝에 덧붙여 굽는다.

  python3 scripts/content/bake_outdoor_ground_autotiles.py [--dry] [--only desert_east,murim_wuxia]

- 덧붙이기 전용(앞 번호 불변). 번호는 `tiledata/<slug>/ground-autotiles/baked.json` 이름 핀으로 고정한다(멱등).
- 생성형 이미지 없음. 각 칩셋의 원본 시트에서 내부/외부 지면 타일 화소와 팔레트를 직접 추출해
  3가지 결정론 스타일(organic 풀끝/모래 전이 · slab34 3/4 돌연석 · water 3/4 오목 호안)로 47-블롭을 합성한다.
- 모든 시트는 WebGL 안전 상한(8192px) 이내를 보장하고 앞 번호 화소 불변을 자동 검증한다.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
T = 16


def canon(m: int) -> int:
    """OPRN 표준 8방 비트마스크(N=1, E=2, S=4, W=8, NE=16, SE=32, SW=64, NW=128) → 47-블롭 정규 마스크."""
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


def _luma(rgb) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def _scale_rgba(rgb, factor: float) -> tuple[int, int, int, int]:
    return (
        max(8, min(248, int(round(rgb[0] * factor)))),
        max(8, min(248, int(round(rgb[1] * factor)))),
        max(8, min(248, int(round(rgb[2] * factor)))),
        255,
    )


def _blend_rgba(a, b, t: float) -> tuple[int, int, int, int]:
    return (
        int(round(a[0] * (1 - t) + b[0] * t)),
        int(round(a[1] * (1 - t) + b[1] * t)),
        int(round(a[2] * (1 - t) + b[2] * t)),
        255,
    )


def tile_ramp(tex: np.ndarray) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int]]:
    """원본 타일의 픽셀들에서 어두운·중간·밝은 대표색을 뽑는다."""
    flat = tex.reshape(-1, 4)
    opaque = flat[flat[:, 3] > 200]
    if len(opaque) == 0:
        return (60, 60, 60, 255), (120, 120, 120, 255), (180, 180, 180, 255)
    lumas = np.array([_luma(p) for p in opaque])
    order = np.argsort(lumas)
    lo = tuple(int(v) for v in opaque[order[max(0, int(len(order) * 0.08))]])
    mid = tuple(int(v) for v in opaque[order[int(len(order) * 0.50)]])
    hi = tuple(int(v) for v in opaque[order[min(len(order) - 1, int(len(order) * 0.92))]])
    return lo, mid, hi


# 16주기 완만한 자연 전이 프로필 (끝-처음 연속, 직선 길에서 과도한 톱니 방지)
ORGANIC_PROFILE = {
    'N': [2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 1, 2, 2, 3, 2],
    'S': [2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 2, 2],
    'W': [2, 2, 2, 3, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2],
    'E': [2, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 2, 2],
}


def build_organic_tiles(in_tex: np.ndarray, out_tex: np.ndarray) -> dict[int, np.ndarray]:
    """자연 흙길·오솔길·오아시스 풀밭 등이 바깥 지면과 유기적으로 이어지는 47-블롭."""
    out_lo, out_mid, out_hi = tile_ramp(out_tex)
    in_lo, in_mid, _in_hi = tile_ramp(in_tex)
    out_shadow = _scale_rgba(out_lo, 0.88)
    in_edge = _scale_rgba(in_lo, 0.90)
    in_dark = _scale_rgba(in_lo, 0.78)
    # 안쪽·바깥쪽 경계 완화 중간톤
    in_soft = _blend_rgba(in_mid, in_edge, 0.65)

    tiles: dict[int, np.ndarray] = {}
    for m in CANON:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
        cell = in_tex.copy()

        for y in range(T):
            for x in range(T):
                checks = []
                if not n:
                    checks.append(('N', y - ORGANIC_PROFILE['N'][x]))
                if not s:
                    checks.append(('S', (15 - y) - ORGANIC_PROFILE['S'][x]))
                if not w:
                    checks.append(('W', x - ORGANIC_PROFILE['W'][y]))
                if not e:
                    checks.append(('E', (15 - x) - ORGANIC_PROFILE['E'][y]))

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

                if n and w and not nw:
                    checks.append(('NW_IN', int(math.floor(math.hypot(x + 0.5, y + 0.5) - 3.6))))
                if n and e and not ne:
                    checks.append(('NE_IN', int(math.floor(math.hypot(15.5 - x, y + 0.5) - 3.6))))
                if s and w and not sw:
                    checks.append(('SW_IN', int(math.floor(math.hypot(x + 0.5, 15.5 - y) - 3.6))))
                if s and e and not se:
                    checks.append(('SE_IN', int(math.floor(math.hypot(15.5 - x, 15.5 - y) - 3.6))))

                best_margin = 99
                rim_kind = None
                for side, margin in checks:
                    if margin < best_margin:
                        best_margin = margin
                        rim_kind = side

                if best_margin < 0:
                    cell[y, x] = out_tex[y, x]
                    if best_margin == -1:
                        k = h01(x, y, 19)
                        if rim_kind in ('N', 'W', 'NW_OUT', 'NW_IN'):
                            cell[y, x] = out_shadow if k < 0.50 else out_lo
                        else:
                            cell[y, x] = out_hi if k < 0.25 else out_mid
                elif best_margin == 0:
                    k = h01(x, y, 37)
                    if rim_kind in ('N', 'W', 'NW_OUT', 'NW_IN'):
                        cell[y, x] = in_dark if k < 0.55 else in_edge
                    else:
                        cell[y, x] = in_soft if k < 0.70 else in_tex[y, x]
                elif best_margin == 1 and h01(x, y, 59) < 0.28:
                    cell[y, x] = in_soft

        tiles[m] = cell
    return tiles


def build_slab34_tiles(in_tex: np.ndarray, out_tex: np.ndarray) -> dict[int, np.ndarray]:
    """포석·판석·벽돌·콘크리트 보도 등이 바깥 지면 위 3/4 연석 앞면 + 그림자로 올라앉는 47-블롭."""
    out_lo, _out_mid, _out_hi = tile_ramp(out_tex)
    in_lo, in_mid, in_hi = tile_ramp(in_tex)
    cast_shadow = _scale_rgba(out_lo, 0.76)
    stone_line = _scale_rgba(in_lo, 0.70)
    stone_dark = _scale_rgba(in_lo, 0.88)
    stone_mid = _blend_rgba(in_lo, in_mid, 0.55)
    stone_hi = _scale_rgba(in_hi, 1.07)

    tiles: dict[int, np.ndarray] = {}
    for m in CANON:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
        cell = in_tex.copy()

        def in_slab(px: int, py: int) -> bool:
            if not n and py < 2:
                return False
            if not w and px < 2:
                return False
            if not e and px > 13:
                return False
            if not s and py > 11:
                return False
            if not n and not w and (px + py < 5):
                return False
            if not n and not e and ((15 - px) + py < 5):
                return False
            if not s and not w and (px + (11 - py) < 3):
                return False
            if not s and not e and ((15 - px) + (11 - py) < 3):
                return False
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
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    if up_out or lt_out:
                        cell[y, x] = stone_hi
                    elif dn_out:
                        cell[y, x] = stone_hi if (x % 8 != 0) else stone_dark
                    elif rt_out:
                        cell[y, x] = stone_mid
                else:
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    above3 = y >= 3 and mask_in[y - 3, x]
                    adj_card = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = stone_line if (x % 8 == 0) else stone_mid
                    elif above2:
                        cell[y, x] = stone_line if (x % 8 == 0) else stone_dark
                    elif above3:
                        cell[y, x] = cast_shadow
                    elif adj_card:
                        cell[y, x] = stone_line
                    else:
                        cell[y, x] = out_tex[y, x]

        tiles[m] = cell
    return tiles


def build_water_tiles(water_tex: np.ndarray, land_tex: np.ndarray) -> dict[int, np.ndarray]:
    """물(연못·강·해자·오아시스·웅덩이)이 바깥 땅 아래로 오목하게 내려앉는 3/4 호안 47-블롭."""
    land_lo, land_mid, _land_hi = tile_ramp(land_tex)
    w_lo, w_mid, w_hi = tile_ramp(water_tex)
    # 3/4 북쪽 둑 앞면(흙/돌 둑) + 수면 그림자 + 얕은 물결 테두리
    bank_lip = _scale_rgba(land_lo, 0.82)
    bank_top = _blend_rgba(land_lo, (132, 108, 82, 255), 0.45)
    bank_face = _scale_rgba(bank_top, 0.72)
    water_shadow = _scale_rgba(w_lo, 0.72)
    water_foam = _blend_rgba(w_hi, (220, 240, 248, 255), 0.35)

    tiles: dict[int, np.ndarray] = {}
    for m in CANON:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
        cell = water_tex.copy()

        # 수면 영역 마스크: 북쪽은 둑 앞면 공간 확보(4px), 서·동·남은 2px
        def in_water(px: int, py: int) -> bool:
            if not n and py < 4:
                return False
            if not w and px < 2:
                return False
            if not e and px > 13:
                return False
            if not s and py > 13:
                return False
            # 둥근 바깥 모서리
            if not n and not w and (px + (py - 2) < 4):
                return False
            if not n and not e and ((15 - px) + (py - 2) < 4):
                return False
            if not s and not w and (px + (15 - py) < 5):
                return False
            if not s and not e and ((15 - px) + (15 - py) < 5):
                return False
            # 오목 안쪽 모서리
            if n and w and not nw and px < 3 and py < 4:
                return False
            if n and e and not ne and px > 12 and py < 4:
                return False
            if s and w and not sw and px < 2 and py > 13:
                return False
            if s and e and not se and px > 13 and py > 13:
                return False
            return True

        wmask = np.zeros((T, T), dtype=bool)
        for y in range(T):
            for x in range(T):
                wmask[y, x] = in_water(x, y)

        for y in range(T):
            for x in range(T):
                if wmask[y, x]:
                    # 물 안쪽: 바로 위가 땅(북쪽 둑)이면 1px 수면 그림자 + 1px 잔물결
                    above_land = (y == 0 and not n) or (y > 0 and not wmask[y - 1, x])
                    above2_land = (y == 1 and not n) or (y > 1 and not wmask[y - 2, x])
                    side_land = (
                        (x > 0 and not wmask[y, x - 1])
                        or (x + 1 < T and not wmask[y, x + 1])
                        or (y + 1 < T and not wmask[y + 1, x])
                    )
                    if above_land:
                        cell[y, x] = water_shadow
                    elif above2_land and h01(x, y, 23) < 0.45:
                        cell[y, x] = water_foam
                    elif side_land and h01(x, y, 31) < 0.40:
                        cell[y, x] = water_shadow
                else:
                    # 바깥쪽: 바로 아래가 물이면 3/4 북쪽 둑 수직 앞면(2px) + 1px 풀 테두리
                    below1 = y + 1 < T and wmask[y + 1, x]
                    below2 = y + 2 < T and wmask[y + 2, x]
                    below3 = y + 3 < T and wmask[y + 3, x]
                    adj_water = (
                        (y > 0 and wmask[y - 1, x])
                        or (x > 0 and wmask[y, x - 1])
                        or (x + 1 < T and wmask[y, x + 1])
                    )
                    if below1:
                        cell[y, x] = bank_face
                    elif below2:
                        cell[y, x] = bank_top if h01(x, y, 11) < 0.7 else bank_face
                    elif below3:
                        cell[y, x] = bank_lip
                    elif adj_water:
                        cell[y, x] = bank_lip
                    else:
                        cell[y, x] = land_tex[y, x]

        tiles[m] = cell
    return tiles


def _pure_sky_water_tex(stream_tex: np.ndarray) -> np.ndarray:
    """sky_island 시내 타일(83)의 좌우 잔디 둑을 걷어내고 중앙 맑은 물 팔레트만으로 16×16 심리스 수면을 합성한다."""
    center = stream_tex[:, 5:11, :]
    lo, mid, hi = tile_ramp(center)
    ripple = _blend_rgba(mid, hi, 0.55)
    deep = _blend_rgba(lo, mid, 0.45)
    out = np.zeros((T, T, 4), dtype=np.uint8)
    for y in range(T):
        for x in range(T):
            out[y, x] = mid
            k = h01(x, y, 61)
            if k < 0.14:
                out[y, x] = deep
            elif k > 0.90:
                out[y, x] = ripple
    # 16주기 수평 잔물결 하이라이트
    for (rx, ry, ln) in ((2, 3, 4), (10, 7, 3), (5, 11, 4), (12, 14, 3)):
        for dx in range(ln):
            out[ry, (rx + dx) % T] = hi if dx in (1, 2) else ripple
    return out


def _even_dirt_tex(src_tex: np.ndarray) -> np.ndarray:
    """원본 흙 타일에서 반복 눈에 띄는 얼룩을 걷어내고 같은 팔레트의 고운 16주기 모래 결로 정돈한다."""
    lo, mid, hi = tile_ramp(src_tex)
    soft_hi = _blend_rgba(mid, hi, 0.45)
    soft_lo = _blend_rgba(mid, lo, 0.55)
    out = np.zeros((T, T, 4), dtype=np.uint8)
    for y in range(T):
        for x in range(T):
            k = h01(x, y, 83)
            if k < 0.12:
                out[y, x] = soft_lo
            elif k < 0.22:
                out[y, x] = soft_hi
            elif k < 0.25:
                out[y, x] = lo
            else:
                out[y, x] = mid
    return out


def _calmest_tile(sheet_arr: np.ndarray, tids: list[int], tpr: int) -> np.ndarray:
    """4×4 심리스 지형 타일 묶음 중 대비가 가장 잔잔한 타일을 골라 가장자리 합성에 쓴다."""
    best = None
    best_var = 1e18
    for tid in tids:
        arr = read_tile(sheet_arr, tid, tpr)
        v = float(np.var(arr[..., :3]))
        if v < best_var:
            best_var = v
            best = arr
    assert best is not None
    return best


BUILDERS = {
    'organic': build_organic_tiles,
    'slab34': build_slab34_tiles,
    'water': build_water_tiles,
}


# 7개 야외 칩셋별 47-블롭 오토타일 정의 (원본 시트 타일 ID 기반)
TILESET_SPECS = [
    {
        'id': 'desert_east',
        'slug': 'desert-east',
        'prefix': 'de',
        'png': 'public/assets/desert-east/desert-east-chipset.png',
        'def': 'src/assets/desertEastTileset.json',
        'sheet': 'src/assets/desertEastSheet.json',
        'autotiles': [
            ('de-at-road-on-sand', '사막 다진 흙길 (모래 위 8방 오토타일)', 'organic', 7, 1, False, ['desert-east', '오토타일', '흙길', '길', 'dirt', 'road']),
            ('de-at-flag-on-sand', '사암 포석 마당 (모래 위 8방 오토타일)', 'slab34', 9, 1, False, ['desert-east', '오토타일', '포석', '광장', 'pave', 'flagstone']),
            ('de-at-grass-on-sand', '오아시스 풀밭 (모래 위 8방 오토타일)', 'organic', 11, 1, False, ['desert-east', '오토타일', '오아시스', '풀밭', 'grass', 'oasis']),
            ('de-at-water-on-grass', '오아시스 연못물 (풀밭 위 8방 오토타일)', 'water', 58, 11, True, ['desert-east', '오토타일', '오아시스', '물', '연못', 'water', 'pond']),
        ],
    },
    {
        'id': 'murim_wuxia',
        'slug': 'murim-wuxia',
        'prefix': 'mu',
        'png': 'public/assets/murim-wuxia/murim-wuxia-chipset.png',
        'def': 'src/assets/murimWuxiaTileset.json',
        'sheet': 'src/assets/murimWuxiaSheet.json',
        'autotiles': [
            ('mu-at-dirt-on-grass', '강호 황토 산길 (풀밭 위 8방 오토타일)', 'organic', 5, 1, False, ['murim-wuxia', '오토타일', '흙길', '산길', 'dirt', 'road']),
            ('mu-at-stone-on-grass', '연무장 청석 박석 (풀밭 위 8방 오토타일)', 'slab34', 9, 1, False, ['murim-wuxia', '오토타일', '돌길', '청석', '연무장', 'pave', 'stone']),
            ('mu-at-water-on-grass', '강호 비취 청류 (풀밭 위 8방 오토타일)', 'water', 1011, 1, True, ['murim-wuxia', '오토타일', '물', '연못', '강', 'water', 'pond']),
        ],
    },
    {
        'id': 'sengoku_edo',
        'slug': 'sengoku-edo',
        'prefix': 'se',
        'png': 'public/assets/sengoku-edo/sengoku-edo-chipset.png',
        'def': 'src/assets/sengokuEdoTileset.json',
        'sheet': 'src/assets/sengokuEdoSheet.json',
        'autotiles': [
            ('se-at-dirt-on-grass', '에도 다진 흙길 (풀밭 위 8방 오토타일)', 'organic', 4, 1, False, ['sengoku-edo', '오토타일', '흙길', '길', 'dirt', 'road']),
            ('se-at-stone-on-grass', '이시다타미 돌길 (풀밭 위 8방 오토타일)', 'slab34', 15, 1, False, ['sengoku-edo', '오토타일', '돌길', '포석', 'pave', 'stone']),
            ('se-at-water-on-grass', '해자·강물 (풀밭 위 8방 오토타일)', 'water', 32, 1, True, ['sengoku-edo', '오토타일', '물', '강', '해자', 'water', 'river']),
        ],
    },
    {
        'id': 'sky_island',
        'slug': 'sky-island',
        'prefix': 'si',
        'png': 'public/assets/sky-island/sky-island-chipset.png',
        'def': 'src/assets/skyIslandTileset.json',
        'sheet': 'src/assets/skyIslandSheet.json',
        'autotiles': [
            ('si-at-plaza-on-grass', '하늘섬 자갈 포석 (풀밭 위 8방 오토타일)', 'slab34', 65, 3, False, ['sky-island', '오토타일', '광장', '길', '포석', 'pave']),
            ('si-at-stepstone-on-grass', '하늘섬 디딤돌 길 (풀밭 위 8방 오토타일)', 'organic', 62, 3, False, ['sky-island', '오토타일', '길', '디딤돌', 'path', 'road']),
            ('si-at-water-on-grass', '하늘섬 시내·연못 (풀밭 위 8방 오토타일)', 'water', 83, 3, True, ['sky-island', '오토타일', '물', '시내', '연못', 'water', 'pond'], {'tex_mode': 'sky_water'}),
        ],
    },
    {
        'id': 'prehistoric',
        'slug': 'prehistoric',
        'prefix': 'ph',
        'png': 'public/assets/prehistoric/prehistoric-chipset.png',
        'def': 'src/assets/prehistoricTileset.json',
        'sheet': 'src/assets/prehistoricSheet.json',
        'autotiles': [
            ('ph-at-dirt-on-grass', '원시 밟힌 흙길 (풀밭 위 8방 오토타일)', 'organic', 3, 4, False, ['prehistoric', '오토타일', '흙길', '길', 'dirt', 'road']),
            ('ph-at-water-on-grass', '원시 맑은 물 (풀밭 위 8방 오토타일)', 'water', 15, 4, True, ['prehistoric', '오토타일', '물', '강', '웅덩이', 'water', 'river']),
        ],
    },
    {
        'id': 'modern_campus',
        'slug': 'modern-campus',
        'prefix': 'mcmp',
        'png': 'public/assets/modern-campus/modern-campus-chipset.png',
        'def': 'src/assets/modernCampusTileset.json',
        'sheet': 'src/assets/modernCampusSheet.json',
        'autotiles': [
            ('mcmp-at-brick-on-grass', '캠퍼스 붉은 벽돌 보도 (잔디 위 8방 오토타일)', 'slab34', 5, 1, False, ['modern-campus', '오토타일', '보도', '길', '벽돌', 'pave', 'road']),
            ('mcmp-at-pave-on-grass', '캠퍼스 화강암 판석 광장 (잔디 위 8방 오토타일)', 'slab34', 6, 1, False, ['modern-campus', '오토타일', '판석', '광장', '보도', 'pave']),
            ('mcmp-at-dirt-on-grass', '학교 흙 운동장 (잔디 위 8방 오토타일)', 'organic', 23, 1, False, ['modern-campus', '오토타일', '흙길', '운동장', 'dirt'], {'tex_mode': 'even_dirt'}),
        ],
    },
    {
        'id': 'wasteland_ruins',
        'slug': 'wasteland-ruins',
        'prefix': 'wl',
        'png': 'public/assets/wasteland-ruins/wasteland-ruins-chipset.png',
        'def': 'src/assets/wastelandRuinsTileset.json',
        'sheet': 'src/assets/wastelandRuinsSheet.json',
        'autotiles': [
            ('wl-at-slab-on-dirt', '금 간 콘크리트 판 (황무지 흙 위 8방 오토타일)', 'slab34', 22, 2, False, ['wasteland-ruins', '오토타일', '콘크리트', '포석', '길', 'pave']),
            ('wl-at-tarmac-on-dirt', '갈라진 황무지 아스팔트 (황무지 흙 위 8방 오토타일)', 'organic', 3098, 2, False, ['wasteland-ruins', '오토타일', '아스팔트', '도로', '길', 'road'], {'interior_variants': list(range(3098, 3114))}),
            ('wl-at-sludge-on-dirt', '방사능 오염 웅덩이 (황무지 흙 위 8방 오토타일)', 'water', 3146, 2, True, ['wasteland-ruins', '오토타일', '오염수', '물', '웅덩이', 'water', 'pond'], {'interior_variants': list(range(3146, 3162))}),
        ],
    },
]


def bake_one(spec: dict, root: str = ROOT, dry: bool = False) -> dict:
    png_path = os.path.join(root, spec['png'])
    def_path = os.path.join(root, spec['def'])
    sheet_path = os.path.join(root, spec['sheet'])
    own_dir = os.path.join(root, 'tiledata', spec['slug'], 'ground-autotiles')
    own_path = os.path.join(own_dir, 'baked.json')
    rep_path = os.path.join(own_dir, 'bake-report.json')

    data = json.load(open(def_path, encoding='utf-8'))
    own = json.load(open(own_path, encoding='utf-8')) if os.path.exists(own_path) else {'version': 1, 'cells': {}}

    old_img = Image.open(png_path).convert('RGBA')
    old_arr = np.asarray(old_img)
    count0, tpr = data['count'], data['tilesPerRow']
    count = max([count0] + [v + 1 for v in own['cells'].values()])

    mine: dict[int, tuple[np.ndarray, str, str, list[str], bool]] = {}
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
        return tid

    for entry in spec['autotiles']:
        at_id, at_name, style_name, in_tid, out_tid, is_water, at_tags = entry[:7]
        extra = entry[7] if len(entry) > 7 else {}
        if extra.get('tex_mode') == 'sky_water':
            in_tex = _pure_sky_water_tex(read_tile(old_arr, in_tid, tpr))
        elif extra.get('tex_mode') == 'even_dirt':
            in_tex = _even_dirt_tex(read_tile(old_arr, in_tid, tpr))
        elif extra.get('interior_variants'):
            in_tex = _calmest_tile(old_arr, extra['interior_variants'], tpr)
        else:
            in_tex = read_tile(old_arr, in_tid, tpr)
        out_tex = read_tile(old_arr, out_tid, tpr)
        tile_map = BUILDERS[style_name](in_tex, out_tex)
        desc = (
            f'{at_name} — 원본 타일({in_tid}↔{out_tid}) 기반 47-블롭 오토타일. '
            'organic:true / 덩이·길로 칠하면 8방 경계가 매끄럽게 자동 연결된다.'
        )

        canon_to_tid: dict[int, int] = {}
        for m in CANON:
            tid = slot(f'ground-at:{at_id}:{m}')
            canon_to_tid[m] = tid
            mine[tid] = (tile_map[m], f'{at_name} (mask {m})', desc, at_tags, is_water)

        iv = extra.get('interior_variants')
        members = sorted(set(canon_to_tid.values()) | (set(iv) if iv else set()))
        vm = {str(m): canon_to_tid[canon(m)] for m in range(256)}
        at_obj = {
            'id': at_id,
            'name': at_name,
            'neighborhood': 8,
            'memberTileIds': members,
            'connectTileIds': members,
            'variantMap': vm,
            'layer': 'lower',
            'edgeConnects': True,
        }
        if iv:
            at_obj['interiorVariants'] = [list(iv)]
        new_autotiles.append(at_obj)
        new_groups.append({
            'id': f"{spec['prefix']}:{at_id}",
            'name': at_name,
            'role': 'water' if is_water else 'terrain',
            'defaultLayer': 'lower',
            'layerHome': 'lower',
            'tileIds': members,
            'description': desc,
            'placementRules': '덩이·길로 칠하면 8방 47-블롭 가장자리가 바탕 지면과 자동으로 이어진다.',
            'source': 'bundled-default',
            'confidence': 'high',
        })

    rows_n = math.ceil(count / tpr)
    assert rows_n * T <= 8192, f"{spec['id']} sheet height {rows_n * T} exceeds 8192px"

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
    assert not changed, (spec['id'], '앞 번호 그림이 바뀌었다', changed[:10])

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

    for tid, (_arr_cell, label, desc, tags, is_water) in mine.items():
        data['passability'][tid] = dict(SOLID) if is_water else dict(PASS)
        data['priority'][tid] = 'lower'
        data['terrain'][tid] = 0
        data['tileMeta'][tid] = {
            'label': label,
            'description': desc,
            'role': 'water' if is_water else 'terrain',
            'passage': 'solid' if is_water else 'passable',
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
    data['autotileGroups'] = [a for a in (data.get('autotileGroups') or []) if a['id'] not in new_at_ids] + new_autotiles
    new_tg_ids = {g['id'] for g in new_groups}
    data['tileGroups'] = [g for g in (data.get('tileGroups') or []) if g['id'] not in new_tg_ids] + new_groups

    report = {
        'id': spec['id'],
        'count_before': count0,
        'count_after': count,
        'added_cells': added,
        'sheet': [sheet.width, sheet.height],
        'autotiles': [a['id'] for a in new_autotiles],
        'total_autotiles': len(data['autotileGroups']),
    }
    if dry:
        return report

    sheet.save(png_path, optimize=True)
    with open(def_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
    if os.path.exists(sheet_path):
        sh_doc = json.load(open(sheet_path, encoding='utf-8'))
        sh_doc['count'] = count
        sh_doc['tilesPerRow'] = tpr
        with open(sheet_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(sh_doc, ensure_ascii=False, separators=(',', ': ')) + '\n')
    os.makedirs(own_dir, exist_ok=True)
    with open(own_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(own, ensure_ascii=False, indent=2) + '\n')
    with open(rep_path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description='7개 야외 칩셋 47-블롭 지면 오토타일 일괄 굽기')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--only', default='', help='쉼표로 구분한 칩셋 id 목록')
    args = ap.parse_args()
    only = {s.strip() for s in args.only.split(',') if s.strip()}
    results = []
    for spec in TILESET_SPECS:
        if only and spec['id'] not in only:
            continue
        results.append(bake_one(spec, dry=args.dry))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
