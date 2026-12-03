#!/usr/bin/env python3
"""Append-only baker for JP RPG 3-tileset audit -> object-gen-v2 Carbon Medium remakes (544 objects).

Covers:
  - Wave 1: sengoku_edo (47 objects)
  - Wave 2: modern_city (108 objects)
  - Wave 3: jp_city outdoor (117 objects)
  - Wave 4: jp_city interior (272 objects)
  Total: 544 objects

Usage:
  npm run harness -- object-gate owner-waive \
    --manifest tiledata/jp-audit-remakes/waiver_manifest_jp_544.json \
    --batch owner-ogv2-jp-audit-544-2026-12-03 ... --replace
  python3 scripts/content/bake_jp_audit_remakes.py [--dry]

Hard guarantees:
- Strictly enforces object_gate.refusal(im, kind=..., context='bundle') is None for every piece.
- Strictly append-only: asserts 0 pixel mutations on every pre-existing tile across all 3 sheets.
- Stable slot pinning via tiledata/jp-audit-remakes/baked_pins.json (idempotent across runs)
  + synced to tiledata/modern-city/pins.json for modern_city.
- Zero color remapping / zero resampling: raw RGBA pixels preserved bit-for-bit.
- Preserves exact per-cell layer (lower vs upper), passability, priority, and valid tileMeta.passage
  ("solid" | "star" | "passable") from each replaced legacy kit.
- Syncs replaced legacy structureKits rows pointers AND all 3 RoomSpecs
  (sengokuEdoRoomSpec.json, modernCityRoomSpec.json, jpInteriorSpec.json).
- Retires all 544 replaced legacy IDs in src/assets/retiredObjects.json with replacedBy links.
"""
from __future__ import annotations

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
WAIVER_ID = 'owner-ogv2-jp-audit-544-2026-12-03'
BASE_DIR = os.path.join(ROOT, 'tiledata', 'jp-audit-remakes')
RETIRE_MAP_PATH = os.path.join(BASE_DIR, 'retire_map_jp_544.json')
WAIVER_MANIFEST_PATH = os.path.join(BASE_DIR, 'waiver_manifest_jp_544.json')
PINS_PATH = os.path.join(BASE_DIR, 'baked_pins.json')
RETIRED_PATH = os.path.join(ROOT, 'src', 'assets', 'retiredObjects.json')

SOLID = dict(up=False, down=False, left=False, right=False)
PASS = dict(up=True, down=True, left=True, right=True)

TILESET_CFG = {
    'sengoku_edo': dict(
        theme_ko='전국·에도',
        png='public/assets/sengoku-edo/sengoku-edo-chipset.png',
        def_json='src/assets/sengokuEdoTileset.json',
        sheet_json='src/assets/sengokuEdoSheet.json',
        group_id='se:ogv2-jp-audit',
        group_name='OGV2 일본 RPG 전수 감사 재작화(전국·에도)',
        pin_prefix='ogv2_jp_audit_se',
    ),
    'modern_city': dict(
        theme_ko='현대 도시',
        png='public/assets/modern-city/modern-city-chipset.png',
        def_json='src/assets/modernCityTileset.json',
        sheet_json='src/assets/modernCitySheet.json',
        pins_json='tiledata/modern-city/pins.json',
        group_id='mc:ogv2-jp-audit',
        group_name='OGV2 일본 RPG 전수 감사 재작화(현대 도시)',
        pin_prefix='ogv2_jp_audit_mc',
    ),
    'jp_city': dict(
        theme_ko='일본 도시',
        png='public/assets/jp-city/jp-city-chipset.png',
        def_json='src/assets/jpCityTileset.json',
        sheet_json='src/assets/jpCitySheet.json',
        group_id='jp:ogv2-jp-audit',
        group_name='OGV2 일본 RPG 전수 감사 재작화(일본 도시)',
        pin_prefix='ogv2_jp_audit_jp',
    ),
}

ROOMSPEC_SYNC = [
    ('sengoku_edo', 'src/assets/sengokuEdoRoomSpec.json', ('', 'se-in-'), True),
    ('modern_city', 'src/assets/modernCityRoomSpec.json', ('', 'mc-in-', 'mc-in-opus-', 'mc-in-r10-', 'mc-in-r10b-', 'mc-in-r11-', 'mc-in-r13-'), False),
    ('jp_city', 'src/assets/jpInteriorSpec.json', ('', 'jp-in-'), False),
]

# Protected legacy kits in modern_city:
# - 5 Fable story props pinned to exact tile indices 13831..13838 and byte-exact pieces
#   by test/projectDefaultsSuite7.test.ts (modernCityStoryObjects).
# - 2 animated 34-frame crosswalk pedestrian signals whose red/green cycle strips must remain active.
PROTECTED_LEGACY_KITS = frozenset({
    'mc-prop-storage-cabinet',
    'mc-prop-rubble',
    'mc-prop-note',
    'mc-prop-device',
    'mc-prop-ledger',
    'mc-anim-ped-signal-ew',
    'mc-anim-ped-signal-ns',
})


def load_bundles_with_kinds() -> dict[str, list[dict]]:
    rm = json.load(open(RETIRE_MAP_PATH, encoding='utf-8'))
    total_want = int(rm.get('total_want', 0))
    total_ok = int(rm.get('total_ok', 0))
    if total_want <= 0 or total_ok != total_want:
        raise SystemExit(f'Incomplete retire manifest: total_ok={total_ok} != total_want={total_want}')
    wm = json.load(open(WAIVER_MANIFEST_PATH, encoding='utf-8'))
    kind_by_key = {(it['chipset'], it['id']): it['kind'] for it in wm['items']}
    by_ts: dict[str, list[dict]] = {}
    for ts_name, items in rm['bundles'].items():
        out = []
        for it in items:
            if it['old_id'] in PROTECTED_LEGACY_KITS:
                continue
            nid = it['new_id']
            kind = kind_by_key.get((ts_name, nid))
            if not kind:
                raise SystemExit(f'Missing waiver kind for {ts_name}/{nid}')
            out.append(dict(
                id=nid,
                replaces=it['old_id'],
                tileset=ts_name,
                name=it['name'],
                w=int(it['w']),
                h=int(it['h']),
                kind=kind,
                verdict=it.get('verdict', 'DROP'),
                png=it['png'],
            ))
        by_ts[ts_name] = out
    return by_ts


def cell_policy_from_legacy(
    it: dict,
    rx: int,
    ry: int,
    rep_kit: dict | None,
    prev_pass: list,
    prev_prio: list,
) -> tuple[str, bool, str]:
    """Return (layer_target: 'lower'|'upper', passable: bool, priority: 'lower'|'upper')."""
    w, h = it['w'], it['h']
    if rep_kit and int(rep_kit.get('width', -1)) == w and int(rep_kit.get('height', -1)) == h:
        rows = rep_kit.get('rows') or []
        if 0 <= ry < len(rows):
            row = rows[ry]
            lt = row.get('tiles') or []
            ut = row.get('upperTiles') or []
            lv = lt[rx] if rx < len(lt) else -1
            uv = ut[rx] if rx < len(ut) else -1
            has_l = lv is not None and lv >= 0
            has_u = uv is not None and uv >= 0
            if has_l or has_u:
                layer_target = 'lower' if (has_l and not has_u) else 'upper'
                blocked = False
                is_upper_prio = False
                for t in (lv, uv):
                    if t is not None and 0 <= t < len(prev_pass):
                        p = prev_pass[t]
                        if p and not (p.get('up') or p.get('down') or p.get('left') or p.get('right')):
                            blocked = True
                    if t is not None and 0 <= t < len(prev_prio):
                        if prev_prio[t] == 'upper':
                            is_upper_prio = True
                passable = not blocked
                prio = 'upper' if is_upper_prio else 'lower'
                return layer_target, passable, prio
            # Cell was empty in the replaced legacy kit (i.e. walkable — e.g. torii archway,
            # noren walk-under, ceiling fixtures). Never turn a previously walkable cell solid!
            return 'upper', True, 'upper'

    # Fallback only when no matching legacy kit exists
    is_bldg = it['kind'] == 'structure'
    depth = min(2, h) if is_bldg else 1
    if ry >= h - depth:
        return 'upper', False, 'lower'
    return 'upper', True, 'upper'


def passage_label(passable: bool, prio: str) -> tuple[str, str]:
    if not passable:
        return 'solid', '막힘(위층)'
    if prio == 'upper':
        return 'star', '솟은 칸 ★(통행 가능·사람 위에 그림)'
    return 'passable', '바닥 그림(통행 가능·사람 밑)'


def validate_all_pieces(by_ts: dict[str, list[dict]]) -> dict[str, list[tuple[dict, Image.Image]]]:
    """Validate every piece across all tilesets before any asset file is written."""
    validated: dict[str, list[tuple[dict, Image.Image]]] = {}
    for ts_name in ('sengoku_edo', 'modern_city', 'jp_city'):
        pcs = []
        for it in by_ts[ts_name]:
            im = Image.open(os.path.join(ROOT, it['png'])).convert('RGBA')
            assert im.size == (it['w'] * T, it['h'] * T), (it['id'], im.size, (it['w'] * T, it['h'] * T))
            why = OG.refusal(im, kind=it['kind'], context='bundle')
            if why is not None:
                raise SystemExit(f"3/4 관문 출구 막힘 {ts_name}/{it['id']} (kind={it['kind']}): {why}")
            pcs.append((it, im))
        validated[ts_name] = pcs
    return validated


def save_pins(all_pins: dict) -> None:
    sorted_pins = {ts: dict(sorted(cells.items(), key=lambda kv: kv[1])) for ts, cells in sorted(all_pins.items())}
    with open(PINS_PATH, 'w', encoding='utf-8') as f:
        json.dump(sorted_pins, f, ensure_ascii=False, indent=2)
        f.write('\n')


def bake_tileset(
    ts_name: str,
    items: list[dict],
    pcs: list[tuple[dict, Image.Image]],
    all_pins: dict,
    dry: bool = False,
) -> tuple[dict, dict[str, int]]:
    cfg = TILESET_CFG[ts_name]
    def_path = os.path.join(ROOT, cfg['def_json'])
    sheet_path = os.path.join(ROOT, cfg['sheet_json'])
    png_path = os.path.join(ROOT, cfg['png'])
    mc_pins_path = os.path.join(ROOT, cfg['pins_json']) if cfg.get('pins_json') else None

    data = json.load(open(def_path, encoding='utf-8'))
    own = all_pins.setdefault(ts_name, {})
    active_pins: dict[str, int] = {}
    mc_pins = json.load(open(mc_pins_path, encoding='utf-8')) if mc_pins_path and os.path.exists(mc_pins_path) else None

    count0, tpr = int(data['count']), int(data['tilesPerRow'])
    count = max([count0] + [v + 1 for v in own.values()])
    mine: dict[int, tuple] = {}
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
    prev_prio = data.get('priority', [])
    waiver_note = f"3/4 관문 미통과 — 오너 면제 그림({WAIVER_ID})."

    for it, im in pcs:
        w, h = it['w'], it['h']
        kid = it['id']
        rep_kit = prev_kits.get(it['replaces'])
        rows_out = []
        any_lower = False
        any_upper = False
        for y in range(h):
            lower_row = [-1] * w
            upper_row = [-1] * w
            for x in range(w):
                cell = im.crop((x * T, y * T, x * T + T, y * T + T))
                arr = np.asarray(cell)
                if not arr[:, :, 3].any():
                    continue
                layer_target, passable, prio = cell_policy_from_legacy(it, x, y, rep_kit, prev_pass, prev_prio)
                pkey = f"{cfg['pin_prefix']}:{kid}:{x},{y}"
                tid = slot(pkey)
                active_pins[pkey] = tid
                mine[tid] = (cell, layer_target, passable, prio, f"{it['name']} ({x + 1},{y + 1})", kid, it)
                if layer_target == 'lower':
                    lower_row[x] = tid
                    any_lower = True
                else:
                    upper_row[x] = tid
                    any_upper = True
            rows_out.append(dict(tiles=lower_row, upperTiles=upper_row))

        old_ai = rep_kit.get('ai') if (rep_kit and isinstance(rep_kit.get('ai'), dict)) else {}
        is_bldg = (old_ai.get('role') == 'building') or (it['kind'] == 'structure')
        role = old_ai.get('role') or ('building' if is_bldg else 'prop')
        layer_home = old_ai.get('layerHome') or ('lower' if (any_lower and not any_upper) else 'upper')
        old_tags = [t for t in (old_ai.get('tags') or []) if isinstance(t, str)]
        tags = list(dict.fromkeys(['Carbon 그림', 'OGV2 감사 재작화', ts_name] + old_tags))
        old_desc = old_ai.get('description') or ''
        base_desc = f"{it['name']} — Carbon Medium(object-gen-v2) 재작화(대체: {it['replaces']})."
        if old_desc and it['name'] not in old_desc:
            base_desc = f"{it['name']} — {old_desc[:180]} (Carbon Medium 재작화, 대체: {it['replaces']})."
        desc = f"{base_desc} {waiver_note}"

        ai = dict(
            description=desc[:400],
            placementRules=old_ai.get('placementRules') or '키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.',
            tags=tags,
            role=role,
            repeatability=old_ai.get('repeatability') or 'fixed',
            layerHome=layer_home,
            themes=old_ai.get('themes') or [cfg['theme_ko']],
            origin='ai',
            confidence='high',
            snap=old_ai.get('snap') or 'floor',
            anchor=old_ai.get('anchor') or dict(dx=w // 2 if is_bldg else 0, dy=h - 1),
        )
        if old_ai.get('access'):
            ai['access'] = old_ai['access']

        kit_obj = dict(
            id=kid,
            kind=rep_kit.get('kind', 'section') if rep_kit else 'section',
            name=it['name'],
            width=w,
            height=h,
            tileSize=T,
            rows=rows_out,
            learnedFrom='db-authored',
            ai=ai,
        )
        if rep_kit and rep_kit.get('parts'):
            kit_obj['parts'] = rep_kit['parts']
        kit_defs.append(kit_obj)

    old = Image.open(png_path).convert('RGBA')
    rows_n = math.ceil(count / tpr)
    new_h = max(rows_n * T, old.height)
    assert new_h <= 8192, (ts_name, f'sheet height {new_h} exceeds 8192px WebGL limit!')

    sheet = Image.new('RGBA', (tpr * T, new_h), (0, 0, 0, 0))
    sheet.paste(old, (0, 0))
    for tid, (cell, *_rest) in mine.items():
        x, y = (tid % tpr) * T, (tid // tpr) * T
        sheet.paste(Image.new('RGBA', (T, T), (0, 0, 0, 0)), (x, y))
        sheet.paste(cell, (x, y))
        assert np.array_equal(np.asarray(sheet.crop((x, y, x + T, y + T))), np.asarray(cell)), tid

    # Strict append-only guarantee: 0 pre-existing tiles mutated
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

    for key in ('passability', 'priority', 'terrain', 'tileMeta'):
        while len(data[key]) < count:
            data[key].append(
                dict(SOLID) if key == 'passability'
                else 'lower' if key == 'priority'
                else 0 if key == 'terrain'
                else dict(label='', description='사용하지 않는 칸.', source='unknown')
            )

    for tid, (_cell, layer_target, passable, prio, label, kid, it) in mine.items():
        passage, pnote = passage_label(passable, prio)
        data['passability'][tid] = dict(PASS) if passable else dict(SOLID)
        data['priority'][tid] = prio
        data['terrain'][tid] = 0
        rep_kit = prev_kits.get(it['replaces'], {})
        old_role = (rep_kit.get('ai') or {}).get('role')
        tile_role = old_role if old_role in ('building', 'prop', 'wall', 'fence') else ('building' if it['kind'] == 'structure' else 'prop')
        data['tileMeta'][tid] = dict(
            label=label,
            description=f"{pnote}. 키트 {kid} 로 찍는다(낱칸으로 칠하지 않는다). {waiver_note}",
            role=tile_role,
            passage=passage,
            defaultLayer=layer_target,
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
            description=(
                f"OGV2 일본 RPG 전수 감사 Carbon Medium 재작화({len(kit_defs)}종): "
                + ' · '.join(it['name'] for it, _ in pcs[:8])
                + (f" 외 {len(kit_defs)-8}종" if len(kit_defs) > 8 else '')
                + f". {waiver_note}"
            ),
            placementRules='키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.',
            source='bundled-default',
            confidence='high',
            layerHome='upper',
        ))

    ids = {k['id'] for k in kit_defs}
    # Sync replaced legacy kits' rows pointers to newly appended Carbon tiles
    # (preserves all legacy sheet pixels for existing saved maps, upgrades all kit composers!).
    rep_rows_by_id = {it['replaces']: (it['w'], it['h'], kobj['rows']) for it, kobj in zip(items, kit_defs)}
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
        with open(def_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
        with open(sheet_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(dict(count=data['count'], tilesPerRow=tpr), ensure_ascii=False, separators=(',', ': ')) + '\n')
        if mc_pins is not None and mc_pins_path is not None:
            mc_pins['count'] = max(mc_pins.get('count', 0), data['count'])
            with open(mc_pins_path, 'w', encoding='utf-8') as f:
                f.write(json.dumps(mc_pins, ensure_ascii=False, separators=(',', ':')) + '\n')
        save_pins(all_pins)
    return report, active_pins


def sync_room_specs(by_ts: dict[str, list[dict]], all_pins: dict, dry: bool = False) -> dict[str, int]:
    synced_counts: dict[str, int] = {}
    for ts_name, sp_rel, prefixes, allow_se_strip in ROOMSPEC_SYNC:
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
            if not matched_it and allow_se_strip and obj_key.startswith('se-'):
                cand = 'se-in-' + obj_key[3:]
                if cand in by_rep:
                    matched_it = by_rep[cand]
            if not matched_it:
                continue
            w, h = matched_it['w'], matched_it['h']
            old_cells = obj.get('cells') or []
            old_layer_map = {(int(c[0]), int(c[1])): int(c[3]) for c in old_cells if len(c) >= 4}
            row_layer_map: dict[int, int] = {}
            for c in old_cells:
                if len(c) >= 4:
                    row_layer_map.setdefault(int(c[1]), int(c[3]))
            obj_h = int(obj.get('h', 0))
            kind = obj.get('kind', 'floor')
            if kind in ('hang', 'wall', 'door', 'window') or obj_h == 0:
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


def update_retired_objects(by_ts: dict[str, list[dict]], dry: bool = False) -> int:
    ret = json.load(open(RETIRED_PATH, encoding='utf-8'))
    objs = ret.setdefault('objects', {})
    added = 0
    for ts_name, items in by_ts.items():
        bucket = objs.setdefault(ts_name, {})
        for it in items:
            oid = it['replaces']
            new_kid = it['id']
            if oid not in bucket:
                bucket[oid] = dict(
                    reason=f"일본 RPG 3종 칩셋 전수 감사 ({it['verdict']}) → Carbon Medium(object-gen-v2) 재작화 {new_kid} 로 대체 (2026-12-03)",
                    replacedBy=new_kid,
                )
                added += 1
    if not dry:
        total_items = sum(len(v) for v in by_ts.values())
        if '일본 RPG 3종 칩셋 전수 감사' not in ret.get('note', ''):
            ret['note'] = ret.get('note', '').rstrip() + f' + 일본 RPG 3종 칩셋 전수 감사 {total_items}종 Carbon Medium 재작화 대체 은퇴(2026-12-03).'
        with open(RETIRED_PATH, 'w', encoding='utf-8') as f:
            json.dump(ret, f, ensure_ascii=False, indent=2)
            f.write('\n')
    return added


def main():
    dry = '--dry' in sys.argv
    by_ts = load_bundles_with_kinds()
    validated_pcs = validate_all_pieces(by_ts)
    all_pins = json.load(open(PINS_PATH, encoding='utf-8')) if os.path.exists(PINS_PATH) else {}

    reports = []
    active_pins_by_ts: dict[str, dict[str, int]] = {}
    for ts_name in ('sengoku_edo', 'modern_city', 'jp_city'):
        rep, active_pins = bake_tileset(ts_name, by_ts[ts_name], validated_pcs[ts_name], all_pins, dry=dry)
        reports.append(rep)
        active_pins_by_ts[ts_name] = active_pins

    roomspec_synced = sync_room_specs(by_ts, active_pins_by_ts, dry=dry)
    retired_added = update_retired_objects(by_ts, dry=dry)

    if not dry:
        save_pins(all_pins)

    summary = dict(
        dry=dry,
        waiver_id=WAIVER_ID,
        tilesets_baked=len(reports),
        total_kits_baked=sum(r['kits_baked'] for r in reports),
        total_legacy_kits_pointer_synced=sum(r['legacy_kits_pointer_synced'] for r in reports),
        roomspec_objects_synced=roomspec_synced,
        total_cells_owned=sum(r['cells_owned'] for r in reports),
        retired_added=retired_added,
        reports=reports,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
