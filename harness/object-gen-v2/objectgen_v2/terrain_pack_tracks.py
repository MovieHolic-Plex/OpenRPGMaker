"""Pack D — 6 Rail, Drain & Conduit 4-Way 16-Mask Autotiles (`object-gen-v2 terrain`).

Generates 6 walkable transparent-background (`alpha 0|255`) 4-way (`N=1, E=2, S=4, W=8`,
`m_00..m_15`) railway tracks, storm drains, cyber conduits, and wooden flumes locked to
`fable-city.json` (`pv=0, av=0, #000000=0px`).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .terrain_packs import (
    MASKS_16,
    T,
    TerrainPackDef,
    fill_px,
    rc,
    set_px,
)

TRACK_PACK_SPECS: list[dict[str, Any]] = [
    {
        "slug": "rail-modern",
        "id": "mc-at-track-rail-modern",
        "groupId": "mc:at-track-rail-modern",
        "name": "현대 기차·트램 선로 (4방 오토타일)",
        "en": "Modern Railway & Tram Track",
        "tags": ["modern-city", "track", "rail", "선로", "철로", "기차길", "트램", "railway", "tram"],
        "keywords": ["선로", "철로", "기차길", "트램선로", "railway", "rail", "tram-track"],
    },
    {
        "slug": "rail-rusted",
        "id": "mc-at-track-rail-rusted",
        "groupId": "mc:at-track-rail-rusted",
        "name": "녹슨 폐선로 (아포칼립스·배드랜드 4방 오토타일)",
        "en": "Rusted Abandoned Railway",
        "tags": ["modern-city", "track", "rail", "폐선로", "녹슨선로", "아포칼립스", "배드랜드", "rusted-rail"],
        "keywords": ["폐선로", "녹슨선로", "폐철로", "rusted-rail", "abandoned-track"],
    },
    {
        "slug": "rail-mine",
        "id": "mc-at-track-rail-mine",
        "groupId": "mc:at-track-rail-mine",
        "name": "광산 탄차 레일 (4방 오토타일)",
        "en": "Minecart Timber Rail",
        "tags": ["modern-city", "track", "rail", "광산레일", "탄차길", "던전레일", "minecart", "mine-rail"],
        "keywords": ["광산레일", "탄차레일", "탄차길", "mine-rail", "minecart-track"],
    },
    {
        "slug": "drain-grate",
        "id": "mc-at-track-drain",
        "groupId": "mc:at-track-drain",
        "name": "도시 우수 배수로 그레이팅 (4방 오토타일)",
        "en": "Urban Storm Drain Grating",
        "tags": ["modern-city", "track", "배수로", "그레이팅", "우수관", "하수구", "drain", "grate"],
        "keywords": ["배수로", "그레이팅", "빗물받이", "drain-grate", "storm-drain"],
    },
    {
        "slug": "cyber-conduit",
        "id": "mc-at-track-conduit",
        "groupId": "mc:at-track-conduit",
        "name": "SF·사이버 바닥 배관·케이블 (4방 오토타일)",
        "en": "Sci-Fi Floor Conduit & Power Cable",
        "tags": ["modern-city", "track", "배관", "케이블", "사이버", "SF", "conduit", "pipe", "cable"],
        "keywords": ["바닥배관", "전력케이블", "사이버배관", "conduit", "power-cable", "tech-pipe"],
    },
    {
        "slug": "wood-flume",
        "id": "mc-at-track-flume",
        "groupId": "mc:at-track-flume",
        "name": "농촌 목재 관개 수로 (4방 오토타일)",
        "en": "Rural Wooden Irrigation Flume",
        "tags": ["modern-city", "track", "수로", "관개수로", "물길", "농촌", "flume", "irrigation"],
        "keywords": ["관개수로", "목재수로", "농수로", "물도랑", "wood-flume", "irrigation"],
    },
]


def _draw_track_tile(slug: str, mask: int) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    if slug in ("rail-modern", "rail-rusted", "rail-mine"):
        if slug == "rail-modern":
            sl_d, sl_m = rc("earth", 1), rc("earth", 2)
            rl_d, rl_h = rc("steel", 2), rc("steel", 4)
        elif slug == "rail-rusted":
            sl_d, sl_m = rc("soil", 1), rc("earth", 1)
            rl_d, rl_h = rc("aka", 2), rc("aka", 3)
        else:  # rail-mine
            sl_d, sl_m = rc("wood", 2), rc("cedar", 2)
            rl_d, rl_h = rc("tarmac", 2), rc("steel", 3)

        horiz = e or w or not (n or s)
        vert = n or s
        is_corner = (e != w) and (n != s)

        if is_corner:
            # Cleanly mitered 90-degree railway bend without + overhang stubs
            hx0 = 0 if w else 4
            hx1 = 16 if e else 12
            vy0 = 0 if n else 4
            vy1 = 16 if s else 12
            for sx in range(hx0, hx1, 4):
                fill_px(arr, sx, 3, min(hx1, sx + 2), 13, sl_d)
                fill_px(arr, sx, 4, min(hx1, sx + 1), 12, sl_m)
            for sy in range(vy0, vy1, 4):
                fill_px(arr, 3, sy, 13, min(vy1, sy + 2), sl_d)
                fill_px(arr, 4, sy, 12, min(vy1, sy + 1), sl_m)
            # Outer rail wraps at 4/10, inner rail stops cleanly at inner corner
            top_x0 = 0 if w else (10 if n else 4)
            top_x1 = 16 if e else (6 if n else 12)
            bot_x0 = 0 if w else (10 if s else 4)
            bot_x1 = 16 if e else (6 if s else 12)
            left_y0 = 0 if n else (10 if w else 4)
            left_y1 = 16 if s else (6 if w else 12)
            right_y0 = 0 if n else (10 if e else 4)
            right_y1 = 16 if s else (6 if e else 12)
            fill_px(arr, top_x0, 4, top_x1, 5, rl_h)
            fill_px(arr, top_x0, 5, top_x1, 6, rl_d)
            fill_px(arr, bot_x0, 10, bot_x1, 11, rl_h)
            fill_px(arr, bot_x0, 11, bot_x1, 12, rl_d)
            fill_px(arr, 4, left_y0, 5, left_y1, rl_h)
            fill_px(arr, 5, left_y0, 6, left_y1, rl_d)
            fill_px(arr, 10, right_y0, 11, right_y1, rl_h)
            fill_px(arr, 11, right_y0, 12, right_y1, rl_d)
        else:
            # Sleepers first
            if horiz:
                x0, x1 = (0 if w else 2), (16 if e else 14)
                for sx in range(x0, x1, 4):
                    fill_px(arr, sx, 3, min(x1, sx + 2), 13, sl_d)
                    fill_px(arr, sx, 4, min(x1, sx + 1), 12, sl_m)
            if vert:
                y0, y1 = (0 if n else 2), (16 if s else 14)
                for sy in range(y0, y1, 4):
                    fill_px(arr, 3, sy, 13, min(y1, sy + 2), sl_d)
                    fill_px(arr, 4, sy, 12, min(y1, sy + 1), sl_m)

            # Twin rails on top
            if horiz:
                x0, x1 = (0 if w else 2), (16 if e else 14)
                fill_px(arr, x0, 4, x1, 5, rl_h)
                fill_px(arr, x0, 5, x1, 6, rl_d)
                fill_px(arr, x0, 10, x1, 11, rl_h)
                fill_px(arr, x0, 11, x1, 12, rl_d)
            if vert:
                y0, y1 = (0 if n else 2), (16 if s else 14)
                fill_px(arr, 4, y0, 5, y1, rl_h)
                fill_px(arr, 5, y0, 6, y1, rl_d)
                fill_px(arr, 10, y0, 11, y1, rl_h)
                fill_px(arr, 11, y0, 12, y1, rl_d)
        if slug == "rail-rusted":
            # Tiny moss tuft on rusted rail
            set_px(arr, 7, 7, rc("moss", 2))
            set_px(arr, 8, 8, rc("foliage", 2))
        return arr

    if slug == "drain-grate":
        rim, bar, hole = rc("steel", 3), rc("tarmac", 3), rc("tarmac", 0)
        x0, x1 = (0 if w else 4), (16 if e else 12)
        y0, y1 = (0 if n else 4), (16 if s else 12)
        if e or w or not (n or s):
            fill_px(arr, x0, 4, x1, 12, rim)
            fill_px(arr, x0, 5, x1, 11, hole)
            for x in range(x0, x1, 2):
                fill_px(arr, x, 5, x + 1, 11, bar)
        if n or s:
            fill_px(arr, 4, y0, 12, y1, rim)
            fill_px(arr, 5, y0, 11, y1, hole)
            for y in range(y0, y1, 2):
                fill_px(arr, 5, y, 11, y + 1, bar)
        return arr

    if slug == "cyber-conduit":
        c_o, c_m, c_h, led = rc("tarmac", 0), rc("steel", 2), rc("steel", 3), rc("teal", 3)
        x0, x1 = (0 if w else 5), (16 if e else 11)
        y0, y1 = (0 if n else 5), (16 if s else 11)
        if e or w or not (n or s):
            fill_px(arr, x0, 5, x1, 11, c_o)
            fill_px(arr, x0, 6, x1, 10, c_m)
            fill_px(arr, x0, 6, x1, 7, c_h)
            for x in range(x0 + 1, x1 - 1, 4):
                fill_px(arr, x, 8, min(x1, x + 2), 9, led)
        if n or s:
            fill_px(arr, 5, y0, 11, y1, c_o)
            fill_px(arr, 6, y0, 10, y1, c_m)
            fill_px(arr, 6, y0, 7, y1, c_h)
            for y in range(y0 + 1, y1 - 1, 4):
                fill_px(arr, 8, y, 9, min(y1, y + 2), led)
        return arr

    # wood-flume: Wooden irrigation trough with clear water inside
    wd_o, wd_m, wat, gl = rc("wood", 2), rc("cedar", 3), rc("glass", 3), rc("glass", 4)
    x0, x1 = (0 if w else 4), (16 if e else 12)
    y0, y1 = (0 if n else 4), (16 if s else 12)
    if e or w or not (n or s):
        fill_px(arr, x0, 4, x1, 12, wd_o)
        fill_px(arr, x0, 5, x1, 11, wd_m)
        fill_px(arr, x0, 6, x1, 10, wat)
        for x in range(x0 + 1, x1 - 1, 4):
            fill_px(arr, x, 7, min(x1, x + 2), 8, gl)
    if n or s:
        fill_px(arr, 4, y0, 12, y1, wd_o)
        fill_px(arr, 5, y0, 11, y1, wd_m)
        fill_px(arr, 6, y0, 10, y1, wat)
        for y in range(y0 + 1, y1 - 1, 4):
            fill_px(arr, 7, y, 8, min(y1, y + 2), gl)
    return arr


def write_track_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    rdir = out_root / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    for m in MASKS_16:
        arr = _draw_track_tile(spec["slug"], m)
        Image.fromarray(arr, "RGBA").save(rdir / f"m_{m:02d}.png")
    return rdir


PACK_D_TRACKS = TerrainPackDef(
    pack_id="pack-d-tracks",
    title="Pack D — 6 Rail, Drain & Conduit 4-Way 16-Mask Autotiles",
    kind="track",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_d_tracks",
    specs=lambda: TRACK_PACK_SPECS,
    builder=write_track_autotile_folder,
)
