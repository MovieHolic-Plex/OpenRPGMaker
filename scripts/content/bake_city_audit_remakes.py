#!/usr/bin/env python3
"""Append-only baker for City Audit (2026-12-07) -> object-gen-v2 Carbon Medium 36 remakes.

Usage:
  python3 scripts/content/bake_city_audit_remakes.py --write-manifest
  npm run harness -- object-gate owner-waive \
    --manifest tiledata/city-audit-2026-12-07/remakes/waiver_manifest.json \
    --batch owner-city-audit-2026-12-07 --by owner --reason "owner approved city audit Carbon Medium 36 remakes (2026-12-07)" --replace
  python3 scripts/content/bake_city_audit_remakes.py [--dry]
"""
import hashlib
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
WAIVER_ID = 'owner-city-audit-2026-12-07'
BASE_DIR = os.path.join(ROOT, 'tiledata', 'city-audit-2026-12-07', 'remakes')
PLAN_PATH = os.path.join(BASE_DIR, 'plan.json')
WAIVER_MANIFEST_PATH = os.path.join(BASE_DIR, 'waiver_manifest.json')
GATE34_RECEIPT_PATH = os.path.join(BASE_DIR, 'gate34_receipt.json')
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
    'cyberpunk_city': dict(
        theme_ko='사이버펑크 도시',
        png='public/assets/cyberpunk-city/cyberpunk-city-chipset.png',
        def_json='src/assets/cyberpunkCityTileset.json',
        sheet_json='src/assets/cyberpunkCitySheet.json',
        group_id='cp:city-audit-2026-12-07',
        group_name='OGV2 도시 감사 재작화(사이버펑크 · 2026-12-07)',
        pin_prefix='city_audit_cp',
    ),
    'jp_city': dict(
        theme_ko='일본 도시',
        png='public/assets/jp-city/jp-city-chipset.png',
        def_json='src/assets/jpCityTileset.json',
        sheet_json='src/assets/jpCitySheet.json',
        group_id='jp:city-audit-2026-12-07',
        group_name='OGV2 도시 감사 재작화(일본 도시 · 2026-12-07)',
        pin_prefix='city_audit_jp',
    ),
}

ROOMSPEC_SYNC = [
    ('cyberpunk_city', 'src/assets/cyberpunkRoomSpec.json', ('',)),
    ('jp_city', 'src/assets/jpInteriorSpec.json', ('jp-in-',)),
]


def discover_items():
    plan = json.load(open(PLAN_PATH, encoding='utf-8'))
    by_ts = {}
    unique_pngs = []
    for batch_id, bcfg in plan.items():
        ts_name = bcfg['tilesetId']
        for it in bcfg['items']:
            png_abs = os.path.join(BASE_DIR, batch_id, 'pieces', f"{it['newId']}.png")
            if not os.path.exists(png_abs):
                raise SystemExit(f"Missing remake PNG: {png_abs}")
            im = Image.open(png_abs).convert('RGBA')
            exp = (int(it['w']) * T, int(it['h']) * T)
            if im.size != exp:
                raise SystemExit(f"Size mismatch for {it['newId']}: got {im.size}, expected {exp}")
            gk = 'other'
            entry = dict(
                id=it['newId'],
                replaces=it['replaces'],
                tileset=ts_name,
                name=it['name'],
                w=int(it['w']),
                h=int(it['h']),
                kind=gk,
                png=os.path.relpath(png_abs, ROOT),
            )
            by_ts.setdefault(ts_name, []).append(entry)
            unique_pngs.append(dict(
                png=os.path.relpath(png_abs, ROOT),
                kind=gk,
                chipset=ts_name,
                id=it['newId'],
            ))
    return by_ts, unique_pngs


def write_waiver_manifest():
    by_ts, unique_pngs = discover_items()
    with open(WAIVER_MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(dict(items=unique_pngs), f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f"Wrote {WAIVER_MANIFEST_PATH}: {len(unique_pngs)} PNGs across {list(by_ts.keys())}")


def inherit_solid_cells(it, prev_kits, prev_pass):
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
            if inherited:
                return inherited
    return {(x, h - 1) for x in range(w)}


def bake_tileset(ts_name, items, all_pins, dry=False):
    cfg = TILESET_CFG[ts_name]
    def_path = os.path.join(ROOT, cfg['def_json'])
    sheet_path = os.path.join(ROOT, cfg['sheet_json'])
    png_path = os.path.join(ROOT, cfg['png'])

    gate34 = json.load(open(GATE34_RECEIPT_PATH, encoding='utf-8')) if os.path.exists(GATE34_RECEIPT_PATH) else {}
    gate34_items = gate34.get('items', {})

    pcs = []
    for it in items:
        im = Image.open(os.path.join(ROOT, it['png'])).convert('RGBA')
        px_sha = hashlib.sha256(im.tobytes()).hexdigest()
        rec34 = gate34_items.get(it['id'])
        if not rec34 or rec34.get('verdict') != 'PASS' or rec34.get('pixelSha256') != px_sha:
            raise SystemExit(
                f"3/4 적대적 관문 미통과/해시 불일치 {ts_name}/{it['id']}: "
                f"receipt={rec34.get('verdict') if rec34 else 'MISSING'} (sha={px_sha[:12]})"
            )
        why = OG.refusal(im, kind=it['kind'], context='bundle')
        if why is not None:
            raise SystemExit(f"3/4 관문 출구 막힘 {ts_name}/{it['id']} (kind={it['kind']}): {why}")
        pcs.append((it, im))

    data = json.load(open(def_path, encoding='utf-8'))
    own = all_pins.setdefault(ts_name, {})
    count0, tpr = int(data['count']), int(data['tilesPerRow'])
    count = max([count0] + [v + 1 for v in own.values()])
    mine = {}
    kit_defs = []

    def slot(name):
        nonlocal count
        if name in own:
            return own[name]
        tid = count
        count += 1
        own[name] = tid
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

        rep_kit = prev_kits.get(it['replaces'], {})
        old_ai = rep_kit.get('ai') if isinstance(rep_kit.get('ai'), dict) else {}
        old_tags = [t for t in (old_ai.get('tags') or []) if isinstance(t, str)]
        tags = list(dict.fromkeys(['Carbon 그림', 'OGV2 도시 감사 재작화', ts_name] + old_tags))
        desc = f"{it['name']} — Carbon Medium(object-gen-v2) 도시 감사 재작화(대체: {it['replaces']}). {waiver_note}"

        ai = dict(
            description=desc[:400],
            placementRules=old_ai.get('placementRules') or '키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.',
            tags=tags,
            role='prop',
            repeatability='fixed',
            layerHome='upper',
            themes=[cfg['theme_ko']],
            origin='ai',
            confidence='high',
            snap='floor',
            anchor=dict(dx=0, dy=h - 1),
        )
        kit_obj = dict(
            id=kid,
            kind='section',
            name=it['name'],
            width=w,
            height=h,
            tileSize=T,
            rows=[dict(tiles=[-1] * w, upperTiles=r) for r in rows],
            learnedFrom='db-authored',
            ai=ai,
        )
        kit_defs.append(kit_obj)

    old = Image.open(png_path).convert('RGBA')
    rows_n = math.ceil(count / tpr)
    sheet = Image.new('RGBA', (tpr * T, max(rows_n * T, old.height)), (0, 0, 0, 0))
    sheet.paste(old, (0, 0))
    for tid, (cell, *_rest) in mine.items():
        x, y = (tid % tpr) * T, (tid // tpr) * T
        sheet.paste(Image.new('RGBA', (T, T), (0, 0, 0, 0)), (x, y))
        sheet.paste(cell, (x, y))

    # Strict append-only verification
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

    for tid, (_cell, pc, label, kid, it) in mine.items():
        prio, passable, passage, home = PC_TABLE[pc]
        data['passability'][tid] = dict(PASS) if passable else dict(SOLID)
        data['priority'][tid] = prio
        data['terrain'][tid] = 0
        data['tileMeta'][tid] = dict(
            label=label,
            description=f"{PC_NOTE[pc]}. 키트 {kid} 로 찍는다(낱칸으로 칠하지 않는다). {waiver_note}",
            role='prop',
            passage=passage,
            defaultLayer=home,
            tags=['Carbon 그림', 'OGV2 도시 감사 재작화', ts_name, kid],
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
            description=f"도시 감사 Carbon Medium 공백 재작화({len(kit_defs)}종). {waiver_note}",
            placementRules='키트째 위층에 찍는다. 낱칸으로 칠하지 않는다.',
            source='bundled-default',
            confidence='high',
            layerHome='upper',
        ))

    ids = {k['id'] for k in kit_defs}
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

    if not dry:
        sheet.save(png_path, optimize=True)
        with open(def_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
        with open(sheet_path, 'w', encoding='utf-8') as f:
            f.write(json.dumps(dict(count=data['count'], tilesPerRow=tpr), ensure_ascii=False, separators=(',', ': ')) + '\n')

    return dict(
        tileset=ts_name,
        kits_baked=len(kit_defs),
        legacy_kits_pointer_synced=synced_legacy,
        cells_owned=len(mine),
        count_before=count0,
        count_after=data['count'],
        sheet=[sheet.width, sheet.height],
        prior_tiles_changed=0,
    )


def sync_room_specs(by_ts, all_pins, dry=False):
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
            dy_base = (min(int(c[1]) for c in old_cells) if old_cells else 0) if (kind == 'hang' or obj_h == 0) else (obj_h - h)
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


def link_replaced_by(by_ts, dry=False):
    ret = json.load(open(RETIRED_PATH, encoding='utf-8'))
    objs = ret.setdefault('objects', {})
    linked = 0
    for ts_name, items in by_ts.items():
        bucket = objs.setdefault(ts_name, {})
        for it in items:
            rep = it['replaces']
            new_id = it['id']
            # Link both primary replaces and any grouped variants under it!
            for k, entry in bucket.items():
                if k == rep or (isinstance(entry, dict) and entry.get('groupedUnder') == rep):
                    entry['replacedBy'] = new_id
                    linked += 1
    if not dry:
        with open(RETIRED_PATH, 'w', encoding='utf-8') as f:
            json.dump(ret, f, ensure_ascii=False, indent=2)
            f.write('\n')
    return linked


def main():
    if '--write-manifest' in sys.argv:
        write_waiver_manifest()
        return
    dry = '--dry' in sys.argv
    by_ts, _unique = discover_items()
    all_pins = json.load(open(PINS_PATH, encoding='utf-8')) if os.path.exists(PINS_PATH) else {}
    reports = [bake_tileset(ts, by_ts[ts], all_pins, dry=dry) for ts in sorted(by_ts.keys())]
    roomspec_synced = sync_room_specs(by_ts, all_pins, dry=dry)
    linked = link_replaced_by(by_ts, dry=dry)
    if not dry:
        sorted_pins = {ts: dict(sorted(cells.items(), key=lambda kv: kv[1])) for ts, cells in sorted(all_pins.items())}
        with open(PINS_PATH, 'w', encoding='utf-8') as f:
            json.dump(sorted_pins, f, ensure_ascii=False, indent=2)
            f.write('\n')
    print(json.dumps(dict(
        dry=dry,
        total_kits_baked=sum(r['kits_baked'] for r in reports),
        roomspec_synced=roomspec_synced,
        retired_replacedBy_linked=linked,
        reports=reports,
    ), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
