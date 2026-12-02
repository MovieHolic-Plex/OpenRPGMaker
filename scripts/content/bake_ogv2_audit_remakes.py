#!/usr/bin/env python3
"""Append-only baker for full-catalog Hydrogen-audit -> object-gen-v2 Carbon Medium remakes.

Usage:
  python3 scripts/content/bake_ogv2_audit_remakes.py --write-manifest
  npm run harness -- object-gate owner-waive --manifest tiledata/ogv2-audit-remakes/waiver_manifest.json \
    --batch owner-ogv2-full-audit-2026-12-01 ... --replace
  python3 scripts/content/bake_ogv2_audit_remakes.py [--dry]

Hard guarantees:
- Strictly enforces object_gate.refusal(im, kind=..., context='bundle') is None for every piece.
- Strictly append-only: asserts 0 pixel mutations on every pre-existing tile across all sheets
  and emerald-monster mirror PNGs.
- Stable slot pinning via tiledata/ogv2-audit-remakes/baked_pins.json (idempotent across checkpoints).
- Zero color remapping / zero resampling: raw RGBA pixels preserved bit-for-bit.
- Retires replaced legacy low-quality kit IDs (and already-replaced jp_city legacy duplicates)
  in src/assets/retiredObjects.json without removing legacy tile indices from sheets.
"""
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'harnesses', '_core'))

import numpy as np
from PIL import Image
import object_gate as OG

T = 16
WAIVER_ID = 'owner-ogv2-full-audit-2026-12-01'
BASE_DIR = os.path.join(ROOT, 'tiledata', 'ogv2-audit-remakes')
PLAN_PATH = os.path.join(BASE_DIR, 'audit_plan.json')
WAIVER_MANIFEST_PATH = os.path.join(BASE_DIR, 'waiver_manifest.json')
PINS_PATH = os.path.join(BASE_DIR, 'baked_pins.json')
RETIRED_PATH = os.path.join(ROOT, 'src', 'assets', 'retiredObjects.json')

SOLID = dict(up=False, down=False, left=False, right=False)
PASS = dict(up=True, down=True, left=True, right=True)
PC_TABLE = {
    'solid': ('lower', False, 'blocked', 'upper'),
    'star': ('upper', True, 'overhead', 'upper'),
    'flat': ('lower', True, 'walkable', 'lower'),
}
PC_NOTE = {
    'solid': '막힘(위층)',
    'star': '솟은 칸 ★(통행 가능·사람 위에 그림)',
    'flat': '바닥 그림(통행 가능·사람 밑)',
}

TILESET_CFG = {
    'atlas_biome_interior': dict(
        theme_ko='아틀라스 실내',
        png='public/assets/atlas-interior/interior-chipset.png',
        def_json='src/assets/atlasBiomeInteriorTileset.json',
        sheet_json='src/assets/atlasBiomeInteriorSheet.json',
        group_id='abi:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(아틀라스 실내)',
        pin_prefix='ogv2_audit_abi',
        kit_prefix='hand-interior:',
    ),
    'beodeul_city': dict(
        theme_ko='버들항',
        png='public/assets/beodeul-city/beodeul-city-chipset.png',
        def_json='src/assets/beodeulCityTileset.json',
        sheet_json='src/assets/beodeulCitySheet.json',
        group_id='bd:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(버들항)',
        pin_prefix='ogv2_audit_bd',
    ),
    'cyberpunk_city': dict(
        theme_ko='사이버펑크 도시',
        png='public/assets/cyberpunk-city/cyberpunk-city-chipset.png',
        def_json='src/assets/cyberpunkCityTileset.json',
        sheet_json='src/assets/cyberpunkCitySheet.json',
        group_id='cp:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(사이버펑크)',
        pin_prefix='ogv2_audit_cp',
    ),
    'desert_east': dict(
        theme_ko='동방 사막',
        png='public/assets/desert-east/desert-east-chipset.png',
        def_json='src/assets/desertEastTileset.json',
        sheet_json='src/assets/desertEastSheet.json',
        group_id='de:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(동방 사막)',
        pin_prefix='ogv2_audit_de',
    ),
    'farm_valley': dict(
        theme_ko='농장 계곡',
        png='public/assets/farm-valley/farm-valley-chipset.png',
        def_json='src/assets/farmValleyTileset.json',
        sheet_json='src/assets/farmValleySheet.json',
        group_id='fm:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(농장 계곡)',
        pin_prefix='ogv2_audit_fm',
    ),
    'gothic_manor': dict(
        theme_ko='고딕 저택',
        png='public/assets/gothic-manor/gothic-manor-chipset.png',
        def_json='src/assets/gothicManorTileset.json',
        sheet_json='src/assets/gothicManorSheet.json',
        group_id='gm:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(고딕 저택)',
        pin_prefix='ogv2_audit_gm',
    ),
    'hunter_gate': dict(
        theme_ko='헌터 게이트',
        png='public/assets/hunter-gate/hunter-gate-chipset.png',
        def_json='src/assets/hunterGateTileset.json',
        sheet_json='src/assets/hunterGateSheet.json',
        group_id='hg:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(헌터 게이트)',
        pin_prefix='ogv2_audit_hg',
    ),
    'joseon_baram': dict(
        theme_ko='조선',
        png='public/assets/joseon-baram/joseon-baram-chipset.png',
        def_json='src/assets/joseonBaramTileset.json',
        sheet_json='src/assets/joseonBaramSheet.json',
        group_id='jb:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(조선)',
        pin_prefix='ogv2_audit_jb',
    ),
    'jp_city': dict(
        theme_ko='일본 도시',
        png='public/assets/jp-city/jp-city-chipset.png',
        def_json='src/assets/jpCityTileset.json',
        sheet_json='src/assets/jpCitySheet.json',
        group_id='jp:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(일본 도시)',
        pin_prefix='ogv2_audit_jp',
    ),
    'modern_campus': dict(
        theme_ko='현대 캠퍼스',
        png='public/assets/modern-campus/modern-campus-chipset.png',
        def_json='src/assets/modernCampusTileset.json',
        sheet_json='src/assets/modernCampusSheet.json',
        group_id='campus:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(현대 캠퍼스)',
        pin_prefix='ogv2_audit_campus',
    ),
    'modern_city': dict(
        theme_ko='현대 도시',
        png='public/assets/modern-city/modern-city-chipset.png',
        def_json='src/assets/modernCityTileset.json',
        sheet_json='src/assets/modernCitySheet.json',
        pins_json='tiledata/modern-city/pins.json',
        group_id='mc:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(현대 도시)',
        pin_prefix='ogv2_audit_mc',
    ),
    'monster_coast': dict(
        theme_ko='몬스터 수집 해안',
        png='public/assets/monster-kit/monster-coast.png',
        mirror_png='public/assets/emerald-monster/tiles/coast.png',
        def_json='src/assets/monsterKit/monster-coast.json',
        sheet_json=None,
        group_id='mk:ogv2-audit-coast',
        group_name='OGV2 품질 감사 재작화(몬스터 해안)',
        pin_prefix='ogv2_audit_mk_coast',
        pad_rows=True,
        monster_index_id='monster_coast',
        emerald_index_id='emerald_monster_coast',
    ),
    'monster_overworld': dict(
        theme_ko='몬스터 수집 야외',
        png='public/assets/monster-kit/monster-overworld.png',
        mirror_png='public/assets/emerald-monster/tiles/overworld.png',
        def_json='src/assets/monsterKit/monster-overworld.json',
        sheet_json=None,
        group_id='mk:ogv2-audit-overworld',
        group_name='OGV2 품질 감사 재작화(몬스터 야외)',
        pin_prefix='ogv2_audit_mk_overworld',
        pad_rows=True,
        monster_index_id='monster_overworld',
        emerald_index_id='emerald_monster_overworld',
    ),
    'monster_rooms': dict(
        theme_ko='몬스터 수집 실내',
        png='public/assets/monster-kit/monster-rooms.png',
        mirror_png='public/assets/emerald-monster/tiles/rooms.png',
        def_json='src/assets/monsterKit/monster-rooms.json',
        sheet_json=None,
        group_id='mk:ogv2-audit-rooms',
        group_name='OGV2 품질 감사 재작화(몬스터 실내)',
        pin_prefix='ogv2_audit_mk_rooms',
        pad_rows=True,
        monster_index_id='monster_rooms',
        emerald_index_id='emerald_monster_rooms',
    ),
    'occult_zombie': dict(
        theme_ko='오컬트·좀비',
        png='public/assets/occult-zombie/occult-zombie-chipset.png',
        def_json='src/assets/occultZombieTileset.json',
        sheet_json='src/assets/occultZombieSheet.json',
        group_id='oz:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(오컬트·좀비)',
        pin_prefix='ogv2_audit_oz',
    ),
    'pirate_isles': dict(
        theme_ko='해적 군도',
        png='public/assets/pirate-isles/pirate-isles-chipset.png',
        def_json='src/assets/pirateIslesTileset.json',
        sheet_json='src/assets/pirateIslesSheet.json',
        group_id='pi:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(해적 군도)',
        pin_prefix='ogv2_audit_pi',
    ),
    'prehistoric': dict(
        theme_ko='선사 시대',
        png='public/assets/prehistoric/prehistoric-chipset.png',
        def_json='src/assets/prehistoricTileset.json',
        sheet_json='src/assets/prehistoricSheet.json',
        group_id='ph:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(선사 시대)',
        pin_prefix='ogv2_audit_ph',
    ),
    'sengoku_edo': dict(
        theme_ko='전국·에도',
        png='public/assets/sengoku-edo/sengoku-edo-chipset.png',
        def_json='src/assets/sengokuEdoTileset.json',
        sheet_json='src/assets/sengokuEdoSheet.json',
        group_id='se:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(전국·에도)',
        pin_prefix='ogv2_audit_se',
    ),
    'sf_station': dict(
        theme_ko='SF 정거장',
        png='public/assets/sf-station/sf-station-chipset.png',
        def_json='src/assets/sfStationTileset.json',
        sheet_json='src/assets/sfStationSheet.json',
        group_id='sf:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(SF 정거장)',
        pin_prefix='ogv2_audit_sf',
    ),
    'sky_island': dict(
        theme_ko='하늘섬',
        png='public/assets/sky-island/sky-island-chipset.png',
        def_json='src/assets/skyIslandTileset.json',
        sheet_json='src/assets/skyIslandSheet.json',
        group_id='si:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(하늘섬)',
        pin_prefix='ogv2_audit_si',
    ),
    'snow_north': dict(
        theme_ko='설원 북방',
        png='public/assets/snow-north/snow-north-chipset.png',
        def_json='src/assets/snowNorthTileset.json',
        sheet_json='src/assets/snowNorthSheet.json',
        group_id='sn:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(설원 북방)',
        pin_prefix='ogv2_audit_sn',
    ),
    'steampunk_city': dict(
        theme_ko='스팀펑크 도시',
        png='public/assets/steampunk-city/steampunk-city-chipset.png',
        def_json='src/assets/steampunkCityTileset.json',
        sheet_json='src/assets/steampunkCitySheet.json',
        group_id='sp:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(스팀펑크)',
        pin_prefix='ogv2_audit_sp',
    ),
    'wasteland_ruins': dict(
        theme_ko='황무지 폐허',
        png='public/assets/wasteland-ruins/wasteland-ruins-chipset.png',
        def_json='src/assets/wastelandRuinsTileset.json',
        sheet_json='src/assets/wastelandRuinsSheet.json',
        group_id='wl:ogv2-audit',
        group_name='OGV2 품질 감사 재작화(황무지 폐허)',
        pin_prefix='ogv2_audit_wl',
    ),
}


def map_gate_kind(audit_kind: str, orig_id: str) -> str:
    k = (audit_kind or 'PROP').upper()
    oid = orig_id.lower()
    if k == 'BLDG' or any(w in oid for w in ('hab-block', 'hangar', 'clinic', 'garage', 'transit-station', 'control-tower', 'hab-module', 'lab-module', 'reactor-building', 'radome-tower', 'office')):
        return 'structure'
    if k == 'TREE' or any(w in oid for w in ('aloe', 'seaweed', 'hedge', 'crop', 'reeds', 'ivy', 'vines', 'moss', 'boulder', 'rock-', 'obsidian')):
        return 'organic'
    if k == 'WALL' or 'stained' in oid or 'bay-' in oid or 'gauge-wall' in oid or 'tool-rack' in oid or 'valve-wheel' in oid:
        return 'wall_mounted'
    if k == 'VEH' or any(w in oid for w in ('car', 'bus', 'van', 'truck', 'taxi', 'bike', 'scooter', 'train', 'locomotive', 'coach', 'tender', 'tram', 'airship', 'barge', 'boat', 'cart', 'wagon', 'tractor', 'hearse', 'spinner', 'apc', 'rickshaw', 'trike', 'maglev')):
        return 'other'
    if k == 'FURN':
        return 'box'
    return 'other'


def match_orig_ids(stem: str, by_id: dict) -> list[str]:
    if stem == 'sp-ogv2-handcart-tools':
        return ['sp-v4-handcart-tools']
    if stem == 'sp-ogv2-canal-coal-barge':
        return ['sp-v4-canal-coal-barge']
    if stem == 'mk-ogv2-h-fridge':
        return ['mk-monster-rooms-h_fridge', 'mk-monster-overworld-h_fridge']
    if stem.startswith('mk-ogv2-coast-'):
        suf = stem[len('mk-ogv2-coast-'):].replace('-', '_')
        cid = f'mk-monster-coast-{suf}'
        if cid in by_id:
            return [cid]
    if stem.startswith('ai-ogv2-barrel-'):
        suf = stem[len('ai-ogv2-barrel-'):]
        if suf == 'fish-ice':
            suf = 'fish+ice'
        cid = f'hand-interior:barrel:{suf}'
        if cid in by_id:
            return [cid]
    if stem.startswith('ai-ogv2-'):
        suf = stem[len('ai-ogv2-'):].replace('-', ' ')
        cid = f'hand-interior:{suf}'
        if cid in by_id:
            return [cid]
    for cand in (
        stem.replace('-ogv2-', '-'),
        stem.replace('cp-ogv2-', 'cp-v1-'),
        stem.replace('jp-ogv2-', 'jp-'),
        stem.replace('mc-ogv2-', 'mc-'),
        stem.replace('bd-ogv2-', 'bd-'),
        stem.replace('jb-ogv2-', 'jb-'),
        stem.replace('sn-ogv2-', 'sn-'),
        stem.replace('ph-ogv2-', 'ph-'),
    ):
        if cand in by_id:
            return [cand]
    return []


def discover_items(max_batch: int | None = None):
    plan = json.load(open(PLAN_PATH, encoding='utf-8'))
    by_id = {it['id']: it for it in plan['redraw']}
    # Also allow mirror targets when mirror PNGs exist
    for m_ts, m_id, base_id in plan.get('mirrors', []):
        if base_id in by_id and m_id not in by_id:
            base = dict(by_id[base_id])
            base['id'] = m_id
            base['tileset'] = m_ts
            base['name'] = base['name'] + ' (반전)'
            by_id[m_id] = base

    pngs = []
    for p in sorted(glob.glob(os.path.join(BASE_DIR, 'c*', 'pieces', '*.png'))):
        bdir = os.path.basename(os.path.dirname(os.path.dirname(p)))
        if max_batch is not None and bdir.startswith('c') and bdir[1:3].isdigit():
            if int(bdir[1:3]) > max_batch:
                continue
        pngs.append(p)
    pngs += sorted(glob.glob(os.path.join(BASE_DIR, 'mirrors', 'pieces', '*.png')))

    by_ts: dict[str, list[dict]] = {}
    unique_pngs: list[dict] = []
    seen_png = set()
    for p in pngs:
        stem = os.path.splitext(os.path.basename(p))[0]
        oids = match_orig_ids(stem, by_id)
        if not oids:
            raise SystemExit(f'Unmatched remake PNG: {p}')
        im = Image.open(p).convert('RGBA')
        for oid in oids:
            meta = by_id[oid]
            exp = (int(meta['w']) * T, int(meta['h']) * T)
            if im.size != exp:
                raise SystemExit(f'Size mismatch for {stem} -> {oid}: got {im.size}, expected {exp}')
            gk = map_gate_kind(meta.get('kind', 'PROP'), oid)
            entry = dict(
                id=stem,
                replaces=oid,
                tileset=meta['tileset'],
                name=meta['name'],
                w=int(meta['w']),
                h=int(meta['h']),
                kind=gk,
                audit_kind=meta.get('kind', 'PROP'),
                audit_reason=meta.get('reason', ''),
                png=os.path.relpath(p, ROOT),
            )
            by_ts.setdefault(meta['tileset'], []).append(entry)
            if p not in seen_png:
                seen_png.add(p)
                unique_pngs.append(dict(
                    png=os.path.relpath(p, ROOT),
                    kind=gk,
                    chipset=meta['tileset'],
                    id=stem,
                ))
    return plan, by_ts, unique_pngs


def write_waiver_manifest(max_batch: int | None = None):
    _plan, by_ts, unique_pngs = discover_items(max_batch=max_batch)
    doc = dict(items=unique_pngs)
    with open(WAIVER_MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write('\n')
    total_kits = sum(len(v) for v in by_ts.values())
    print(f'Wrote {WAIVER_MANIFEST_PATH}: {len(unique_pngs)} unique PNGs covering {total_kits} kit targets across {len(by_ts)} tilesets.')


def inherit_solid_cells(it: dict, prev_kits: dict, prev_pass: list):
    w, h = it['w'], it['h']
    rep = it.get('replaces')
    if rep and rep in prev_kits:
        rk = prev_kits[rep]
        if int(rk.get('width', -1)) == w and int(rk.get('height', -1)) == h:
            inherited = set()
            for ry, row in enumerate(rk.get('rows', [])):
                for rx in range(w):
                    blocked = False
                    for layer in (row.get('tiles') or [None] * w, row.get('upperTiles') or [None] * w):
                        t = layer[rx] if rx < len(layer) else None
                        if t is not None and 0 <= t < len(prev_pass):
                            p = prev_pass[t]
                            if p and not (p.get('up') or p.get('down') or p.get('left') or p.get('right')):
                                blocked = True
                    if blocked:
                        inherited.add((rx, ry))
            return inherited
    if it.get('audit_kind') == 'BLDG':
        depth = min(2, h)
        return {(x, y) for y in range(h - depth, h) for x in range(w)}
    return {(x, h - 1) for x in range(w)}


def bake_tileset(ts_name: str, items: list[dict], all_pins: dict, dry: bool = False):
    cfg = TILESET_CFG[ts_name]
    def_path = os.path.join(ROOT, cfg['def_json'])
    sheet_path = os.path.join(ROOT, cfg['sheet_json']) if cfg.get('sheet_json') else None
    png_path = os.path.join(ROOT, cfg['png'])
    mirror_png_path = os.path.join(ROOT, cfg['mirror_png']) if cfg.get('mirror_png') else None
    mc_pins_path = os.path.join(ROOT, cfg['pins_json']) if cfg.get('pins_json') else None

    # Gate check first
    pcs = []
    for it in items:
        im = Image.open(os.path.join(ROOT, it['png'])).convert('RGBA')
        assert im.size == (it['w'] * T, it['h'] * T), (it['id'], im.size)
        why = OG.refusal(im, kind=it['kind'], context='bundle')
        if why is not None:
            raise SystemExit(f"3/4 관문 출구 막힘 {ts_name}/{it['id']} (kind={it['kind']}): {why}")
        pcs.append((it, im))

    data = json.load(open(def_path, encoding='utf-8'))
    own = all_pins.setdefault(ts_name, {})
    mc_pins = json.load(open(mc_pins_path, encoding='utf-8')) if mc_pins_path and os.path.exists(mc_pins_path) else None

    count0, tpr = int(data['count']), int(data['tilesPerRow'])
    count = max([count0] + [v + 1 for v in own.values()])
    mine = {}
    kit_defs = []

    def slot(name: str) -> int:
        nonlocal count
        if name in own:
            return own[name]
        tid = count
        count += 1
        own[name] = tid
        if mc_pins is not None:
            mc_pins['cells'][name] = tid
        return tid

    prev_kits = {k['id']: k for k in data.get('structureKits', [])}
    prev_pass = data.get('passability', [])
    waiver_note = f"3/4 관문 미통과 — 오너 면제 그림({WAIVER_ID})."

    for it, im in pcs:
        w, h = it['w'], it['h']
        solid = inherit_solid_cells(it, prev_kits, prev_pass)
        kid = it['id']
        rows = []
        for y in range(h):
            r = []
            for x in range(w):
                cell = im.crop((x * T, y * T, x * T + T, y * T + T))
                arr = np.asarray(cell)
                if not arr[:, :, 3].any():
                    r.append(-1)
                    continue
                pc = 'solid' if (x, y) in solid else 'star'
                tid = slot(f"{cfg['pin_prefix']}:{kid}:{x},{y}")
                mine[tid] = (cell, pc, f"{it['name']} ({x + 1},{y + 1})", kid, it)
                r.append(tid)
            rows.append(r)

        is_bldg = it.get('audit_kind') == 'BLDG' or it['kind'] == 'structure'
        role = 'building' if is_bldg else 'prop'
        rep_kit = prev_kits.get(it['replaces'], {})
        old_ai = rep_kit.get('ai') if isinstance(rep_kit.get('ai'), dict) else {}
        old_tags = [t for t in (old_ai.get('tags') or []) if isinstance(t, str)]
        tags = list(dict.fromkeys(['Carbon 그림', 'OGV2 감사 재작화', ts_name] + old_tags))
        desc = f"{it['name']} — Carbon Medium(object-gen-v2) 품질 감사 재작화(대체: {it['replaces']}). {waiver_note}"

        ai = dict(
            description=desc[:400],
            placementRules=old_ai.get('placementRules') or '키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.',
            tags=tags,
            role=role,
            repeatability='fixed',
            layerHome='upper',
            themes=[cfg['theme_ko']],
            origin='ai',
            confidence='high',
            snap='floor',
            anchor=dict(dx=w // 2 if is_bldg else 0, dy=h - 1),
        )
        if is_bldg and old_ai.get('access'):
            ai['access'] = old_ai['access']

        kit_obj = dict(
            id=cfg.get('kit_prefix', '') + kid,
            kind='section',
            name=it['name'],
            width=w,
            height=h,
            tileSize=T,
            rows=[dict(tiles=[-1] * w, upperTiles=r) for r in rows],
            learnedFrom='db-authored',
            ai=ai,
        )
        if rep_kit.get('parts'):
            kit_obj['parts'] = rep_kit['parts']
        kit_defs.append(kit_obj)

    old = Image.open(png_path).convert('RGBA')
    rows_n = math.ceil(count / tpr)
    if cfg.get('pad_rows'):
        count = rows_n * tpr
    assert rows_n * T <= max(8192, old.height), (ts_name, rows_n * T, old.height)

    sheet = Image.new('RGBA', (tpr * T, max(rows_n * T, old.height)), (0, 0, 0, 0))
    sheet.paste(old, (0, 0))
    for tid, (cell, *_rest) in mine.items():
        x, y = (tid % tpr) * T, (tid // tpr) * T
        sheet.paste(Image.new('RGBA', (T, T), (0, 0, 0, 0)), (x, y))
        sheet.paste(cell, (x, y))
        assert np.array_equal(np.asarray(sheet.crop((x, y, x + T, y + T))), np.asarray(cell)), tid

    # Strict append-only guarantee: zero pre-existing tiles mutated
    owned_set = set(own.values())
    a0 = np.asarray(old)
    a1 = np.asarray(sheet)[:old.height]
    prior_slots = min(count0, (old.height // T) * tpr)
    changed = [
        t for t in range(prior_slots)
        if t not in owned_set and not np.array_equal(
            a0[(t // tpr) * T:(t // tpr) * T + T, (t % tpr) * T:(t % tpr) * T + T],
            a1[(t // tpr) * T:(t // tpr) * T + T, (t % tpr) * T:(t % tpr) * T + T],
        )
    ]
    assert not changed, (ts_name, '앞 번호 그림이 바뀌었다', changed[:10])

    mirror_sheet = None
    if mirror_png_path and os.path.exists(mirror_png_path):
        mold = Image.open(mirror_png_path).convert('RGBA')
        mirror_sheet = Image.new('RGBA', (tpr * T, max(rows_n * T, mold.height)), (0, 0, 0, 0))
        mirror_sheet.paste(mold, (0, 0))
        for tid, (cell, *_rest) in mine.items():
            x, y = (tid % tpr) * T, (tid // tpr) * T
            mirror_sheet.paste(Image.new('RGBA', (T, T), (0, 0, 0, 0)), (x, y))
            mirror_sheet.paste(cell, (x, y))
        ma0 = np.asarray(mold)
        ma1 = np.asarray(mirror_sheet)[:mold.height]
        mprior = min(count0, (mold.height // T) * tpr)
        mchanged = [
            t for t in range(mprior)
            if t not in owned_set and not np.array_equal(
                ma0[(t // tpr) * T:(t // tpr) * T + T, (t % tpr) * T:(t % tpr) * T + T],
                ma1[(t // tpr) * T:(t // tpr) * T + T, (t % tpr) * T:(t % tpr) * T + T],
            )
        ]
        assert not mchanged, (ts_name, 'mirror 앞 번호 그림이 바뀌었다', mchanged[:10])

    for key in ('passability', 'priority', 'terrain', 'tileMeta'):
        while len(data[key]) < count:
            data[key].append(
                dict(SOLID) if key == 'passability'
                else 'lower' if key == 'priority'
                else 0 if key == 'terrain'
                else dict(label='', description='사용하지 않는 칸.', source='unknown')
            )

    for tid, (_cell, pc, label, kid, it) in mine.items():
        prio, passable, passage, home = PC_TABLE[pc]
        data['passability'][tid] = dict(PASS) if passable else dict(SOLID)
        data['priority'][tid] = prio
        data['terrain'][tid] = 0
        data['tileMeta'][tid] = dict(
            label=label,
            description=f"{PC_NOTE[pc]}. 키트 {kid} 로 찍는다(낱칸으로 칠하지 않는다). {waiver_note}",
            role='building' if (it.get('audit_kind') == 'BLDG' or it['kind'] == 'structure') else 'prop',
            passage=passage,
            defaultLayer=home,
            tags=['Carbon 그림', 'OGV2 감사 재작화', ts_name, kid],
            source='bundled-default',
            confidence='high',
            repeatability='fixed',
            layerBacking='none',
        )

    data['count'] = max(count0, count)
    if data.get('libraryEnd') is not None:
        data['libraryEnd'] = data['count']

    gid = cfg['group_id']
    if 'tileGroups' in data and isinstance(data['tileGroups'], list):
        data['tileGroups'] = [g for g in data['tileGroups'] if g['id'] != gid]
        data['tileGroups'].append(dict(
            id=gid,
            name=cfg['group_name'],
            role='prop',
            defaultLayer='upper',
            tileIds=sorted(mine),
            description=f"OGV2 품질 감사 Carbon Medium 재작화({len(kit_defs)}종): " + ' · '.join(it['name'] for it, _ in pcs[:8]) + (f" 외 {len(kit_defs)-8}종" if len(kit_defs) > 8 else '') + f". {waiver_note}",
            placementRules='키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.',
            source='bundled-default',
            confidence='high',
            layerHome='upper',
        ))

    ids = {k['id'] for k in kit_defs}
    # Sync replaced legacy kits' rows pointers to the newly appended Carbon Medium tiles
    # (preserves all old sheet tile pixels for saved maps, while immediately upgrading all 23 tileset composers!).
    rep_rows_by_id = {}
    for it, kobj in zip(items, kit_defs):
        rep_rows_by_id[it['replaces']] = (it['w'], it['h'], kobj['rows'])
    synced_legacy = 0
    kept_kits = []
    for k in data['structureKits']:
        if k['id'] in ids:
            continue
        if k['id'] in rep_rows_by_id:
            rw, rh, new_rows = rep_rows_by_id[k['id']]
            if int(k.get('width', -1)) == rw and int(k.get('height', -1)) == rh:
                k = dict(k)
                k['rows'] = new_rows
                synced_legacy += 1
        kept_kits.append(k)
    data['structureKits'] = kept_kits + kit_defs

    report = dict(
        tileset=ts_name,
        kits_baked=len(kit_defs),
        legacy_kits_pointer_synced=synced_legacy,
        cells_owned=len(mine),
        count_before=count0,
        count_after=data['count'],
        sheet=[sheet.width, sheet.height],
        prior_tiles_changed=0,
    )
    if not dry:
        sheet.save(png_path, optimize=True)
        if mirror_sheet is not None and mirror_png_path is not None:
            mirror_sheet.save(mirror_png_path, optimize=True)
        with open(def_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
        if sheet_path is not None:
            with open(sheet_path, 'w', encoding='utf-8') as f:
                f.write(json.dumps(dict(count=data['count'], tilesPerRow=tpr), ensure_ascii=False, separators=(',', ': ')) + '\n')
        if cfg.get('monster_index_id'):
            idx_p = os.path.join(ROOT, 'src/assets/monsterKit/index.json')
            idx = json.load(open(idx_p, encoding='utf-8'))
            for row in idx:
                if row.get('id') == cfg['monster_index_id']:
                    row['count'] = data['count']
            with open(idx_p, 'w', encoding='utf-8') as f:
                f.write(json.dumps(idx, ensure_ascii=False, indent=1) + '\n')
        if cfg.get('emerald_index_id'):
            eidx_p = os.path.join(ROOT, 'src/assets/emeraldMonsterKitIndex.json')
            eidx = json.load(open(eidx_p, encoding='utf-8'))
            for row in eidx:
                if row.get('id') == cfg['emerald_index_id']:
                    row['count'] = data['count']
            with open(eidx_p, 'w', encoding='utf-8') as f:
                f.write(json.dumps(eidx, ensure_ascii=False, indent=2) + '\n')
        if mc_pins is not None and mc_pins_path is not None:
            mc_pins['count'] = max(mc_pins.get('count', 0), data['count'])
            with open(mc_pins_path, 'w', encoding='utf-8') as f:
                f.write(json.dumps(mc_pins, ensure_ascii=False, separators=(',', ':')) + '\n')
    return report


ROOMSPEC_SYNC = [
    ('atlas_biome_interior', 'src/assets/handInteriorSpec.json', ('hand-interior:',)),
    ('cyberpunk_city', 'src/assets/cyberpunkRoomSpec.json', ('',)),
    ('jp_city', 'src/assets/jpInteriorSpec.json', ('jp-in-',)),
    ('modern_city', 'src/assets/modernCityRoomSpec.json', ('mc-in-', 'mc-in-opus-', 'mc-in-r10-', 'mc-in-r10b-', 'mc-in-r11-', 'mc-in-r13-')),
    ('modern_campus', 'src/assets/modernCampusRoomSpec.json', ('mc-in-',)),
]


def sync_room_specs(by_ts: dict[str, list[dict]], all_pins: dict, dry: bool = False):
    synced_counts = {}
    for ts_name, sp_rel, prefixes in ROOMSPEC_SYNC:
        items = by_ts.get(ts_name)
        if not items:
            continue
        sp_path = os.path.join(ROOT, sp_rel)
        if not os.path.exists(sp_path):
            continue
        sp = json.load(open(sp_path, encoding='utf-8'))
        objs = sp.get('objects')
        if not isinstance(objs, dict):
            continue
        cfg = TILESET_CFG[ts_name]
        own = all_pins.get(ts_name, {})
        by_rep = {it['replaces']: it for it in items}
        updated = 0
        for obj_key, obj in objs.items():
            matched_it = None
            for pref in prefixes:
                cand = pref + obj_key
                if cand in by_rep:
                    matched_it = by_rep[cand]
                    break
            if not matched_it:
                continue
            w, h = matched_it['w'], matched_it['h']
            old_cells = obj.get('cells') or []
            old_layer_map = {(int(c[0]), int(c[1])): int(c[3]) for c in old_cells if len(c) >= 4}
            row_layer_map = {}
            for c in old_cells:
                if len(c) >= 4:
                    row_layer_map.setdefault(int(c[1]), int(c[3]))
            obj_h = int(obj.get('h', 0))
            kind = obj.get('kind', 'floor')
            if kind == 'hang' or obj_h == 0:
                dy_base = min(int(c[1]) for c in old_cells) if old_cells else 0
            else:
                dy_base = obj_h - h
            new_cells = []
            for ry in range(h):
                dy = dy_base + ry
                for rx in range(w):
                    pkey = f"{cfg['pin_prefix']}:{matched_it['id']}:{rx},{ry}"
                    if pkey not in own:
                        continue
                    tid = own[pkey]
                    layer = old_layer_map.get((rx, dy), row_layer_map.get(dy, 3))
                    new_cells.append([rx, dy, tid, layer])
            if new_cells:
                obj['cells'] = new_cells
                updated += 1
        if updated and not dry:
            with open(sp_path, 'w', encoding='utf-8') as f:
                f.write(json.dumps(sp, ensure_ascii=False, separators=(',', ':')) + '\n')
        synced_counts[os.path.basename(sp_rel)] = updated
    return synced_counts


def update_retired_objects(plan: dict, by_ts: dict[str, list[dict]], dry: bool = False):
    ret = json.load(open(RETIRED_PATH, encoding='utf-8'))
    objs = ret.setdefault('objects', {})
    added_remade = 0
    added_auto = 0

    for ts_name, items in by_ts.items():
        cfg = TILESET_CFG[ts_name]
        bucket = objs.setdefault(ts_name, {})
        for it in items:
            oid = it['replaces']
            new_kid = cfg.get('kit_prefix', '') + it['id']
            if oid not in bucket:
                bucket[oid] = dict(
                    reason=f"Hydrogen 전수 감사 P0 ({it['audit_reason']}) → Carbon Medium(object-gen-v2) 재작화 {new_kid} 로 대체 (2026-12-01)",
                    replacedBy=new_kid,
                )
                added_remade += 1

    for it in plan.get('auto_retire', []):
        ts_name = it['tileset']
        oid = it['id']
        bucket = objs.setdefault(ts_name, {})
        if oid not in bucket:
            bucket[oid] = dict(
                reason=f"Hydrogen 전수 감사 P0 ({it.get('reason', '')}) — 기존 Carbon(jp-c-*) 재작화 및 중복 노면 변형 존재로 은퇴 (2026-12-01)",
            )
            added_auto += 1

    if not dry:
        if 'Hydrogen 전수 감사' not in ret.get('note', ''):
            ret['note'] = ret.get('note', '').rstrip() + ' + Hydrogen 전수 감사 P0 Carbon Medium 재작화 대체·중복 은퇴(2026-12-01).'
        with open(RETIRED_PATH, 'w', encoding='utf-8') as f:
            json.dump(ret, f, ensure_ascii=False, indent=2)
            f.write('\n')
    return added_remade, added_auto


def main():
    max_batch = None
    for i, arg in enumerate(sys.argv):
        if arg == '--max-batch' and i + 1 < len(sys.argv):
            max_batch = int(sys.argv[i + 1])

    if '--write-manifest' in sys.argv:
        write_waiver_manifest(max_batch=max_batch)
        return

    dry = '--dry' in sys.argv
    plan, by_ts, _unique = discover_items(max_batch=max_batch)
    all_pins = json.load(open(PINS_PATH, encoding='utf-8')) if os.path.exists(PINS_PATH) else {}

    reports = []
    for ts_name in sorted(by_ts.keys()):
        reports.append(bake_tileset(ts_name, by_ts[ts_name], all_pins, dry=dry))

    roomspec_synced = sync_room_specs(by_ts, all_pins, dry=dry)
    added_remade, added_auto = update_retired_objects(plan, by_ts, dry=dry)

    if not dry:
        sorted_pins = {ts: dict(sorted(cells.items(), key=lambda kv: kv[1])) for ts, cells in sorted(all_pins.items())}
        with open(PINS_PATH, 'w', encoding='utf-8') as f:
            json.dump(sorted_pins, f, ensure_ascii=False, indent=2)
            f.write('\n')

    summary = dict(
        dry=dry,
        tilesets_baked=len(reports),
        total_kits_baked=sum(r['kits_baked'] for r in reports),
        total_legacy_kits_pointer_synced=sum(r['legacy_kits_pointer_synced'] for r in reports),
        roomspec_objects_synced=roomspec_synced,
        total_cells_owned=sum(r['cells_owned'] for r in reports),
        retired_added_remade=added_remade,
        retired_added_auto=added_auto,
        reports=reports,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
