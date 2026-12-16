import { el } from '@/util/dom';
import { tilesetTileBackgroundStyle } from '@/editor/tilesetImage';
import type { TilesetDef } from '@/project/types';
import { worldmapBrushes } from '@/project/defaults/worldmapAuthoring';
import { editorState } from '@/editor/editorState';
import { worldmapBrushMaterial } from '@/project/worldmapAutoBrush';
import { WORLDMAP_TERRAIN_V2_BRUSHES, type WorldmapBrushCategory } from '@/project/worldmapTerrainV2';
import { makeStructureKitShelf } from '@/editor/harnessSuggestion/structureKitShelf';
let background = 'auto';
let category = 'terrain';
let iconFilter = 'all';
export function hasWorldmapBrushes(t: TilesetDef): boolean {
    return t.autotileGroups?.some(g => g.id === 'worldmap-brush-grass-sea') === true;
}

const V2_CATEGORY_MAP = new Map(WORLDMAP_TERRAIN_V2_BRUSHES.map(b => [b.kind, b.category]));
const V2_CATEGORY_SECTIONS: readonly { readonly key: WorldmapBrushCategory; readonly title: string }[] = [
    { key: 'water', title: '바다 · 강 · 수계' },
    { key: 'land', title: '대륙 · 바이옴 지면' },
    { key: 'cover', title: '숲 · 산맥 · 도시' },
    { key: 'route', title: '길 · 왕도 · 철도 · 고속도로' },
];

/** Actual native tile selections, with all connection variants hidden behind each brush. */
export function makeWorldmapBrushShelf(t: TilesetDef, layer: 'lower' | 'upper', selected: number, onSelect: (tile: number) => void, rerender: () => void): HTMLElement {
    const root = el('div', { dataset: { testid: 'worldmap-brush-shelf' }, attrs: { style: 'padding:8px;overflow:auto;min-height:0;flex:1 1 auto' } });
    const tabs = el('div', {attrs:{style:'display:flex;gap:4px;margin-bottom:8px;position:sticky;top:0;z-index:2;background:var(--bg-raised)'}});
    for(const [id,name] of [['terrain','지형'],['icons','거점 · 소품']]) tabs.append(el('button',{class:'btn'+(category===id?' active':''),text:name,attrs:{type:'button','aria-pressed':String(category===id),style:'flex:1'},dataset:{testid:'worldmap-category-'+id},on:{click:()=>{category=id;rerender();}}}));
    root.append(tabs);
    if(category==='icons') {
        const allKits = (t.structureKits ?? []).filter(k => k.kind === 'section');
        const isBridge = (k: typeof allKits[number]) => Boolean(k.ai?.tags?.includes('worldmap-bridge'));
        const filterDefs = [
            ['all', '전체', (k: typeof allKits[number]) => Boolean(k)],
            ['3x3', '3×3 대도시', (k: typeof allKits[number]) => k.width === 3 && k.height === 3],
            ['2x3', '2×3 탑·관문', (k: typeof allKits[number]) => k.width === 2 && k.height === 3],
            ['2x2', '2×2 마을·유적', (k: typeof allKits[number]) => k.width === 2 && k.height === 2],
            ['1x1', '1×1 소품', (k: typeof allKits[number]) => k.width === 1 && k.height === 1 && !isBridge(k)],
            ['bridge', '교량', isBridge],
        ] as const;
        root.append(el('p',{text:`v2 거점·탑·소품·교량 총 ${allKits.length}종을 크기별로 골라 지도에 놓으세요.`,attrs:{style:'font-size:11px;line-height:1.5;margin:0 0 6px'}}));
        const pills = el('div',{attrs:{style:'display:flex;flex-wrap:wrap;gap:4px;margin-bottom:8px'}});
        for(const [fid,label,pred] of filterDefs) {
            const cnt = allKits.filter(pred).length;
            if(fid !== 'all' && cnt === 0) continue;
            pills.append(el('button',{
                class:'btn'+(iconFilter===fid?' active':''),
                text:`${label} (${cnt})`,
                attrs:{type:'button','aria-pressed':String(iconFilter===fid),style:'font-size:10.5px;padding:3px 6px'},
                dataset:{testid:'worldmap-icon-filter-'+fid},
                on:{click:()=>{iconFilter=fid;rerender();}},
            }));
        }
        root.append(pills);
        const activeFilter = filterDefs.find(([fid]) => fid === iconFilter) ?? filterDefs[0];
        const filteredKits = allKits.filter(activeFilter[2]);
        const shelf=makeStructureKitShelf({tileset:{...t,structureKits:filteredKits},title:`${activeFilter[1]} (${filteredKits.length})`,activeKitId:editorState.get().activePaletteStamp?.kitId??null,rerender,showNames:true});
        if(shelf) root.append(shelf);
        return root;
    }
    {
        const details = el('details');
        details.append(el('summary', {text:'바탕 설정',attrs:{style:'font-size:11px;cursor:pointer;margin-bottom:6px'}}));
        const select = el('select', { attrs: { 'aria-label': '붓 배경', style: 'width:100%;margin-bottom:8px' }, dataset: { testid: 'worldmap-brush-background' } }) as HTMLSelectElement;
        for (const [value, name] of [['auto', '자동 · 칠하는 자리의 바탕 유지'], ['sea', '바다 위에 육지·섬'], ['grass', '초원 위에 지형·강·길'], ['sand', '사막 위에 지형·강·길'], ['snow', '설원 위에 지형·강·길']])
            select.append(el('option', { text: name, attrs: { value } }));
        select.value = background;
        select.onchange = () => { background = select.value; editorState.set({worldmapAutoBackground:background==='auto'}); rerender(); };
        details.append(select); root.append(details);
        root.append(el('p', { text: background==='auto' ? 'v2 리마스터 붓으로 대륙·강·숲·산맥·길을 자유롭게 그리세요. 층과 연결은 자동 맞춤됩니다.' : '고른 바탕으로 칠합니다. 지형·강·길은 이웃에 맞춰 연결됩니다.', attrs: { style: 'font-size:11px;margin:0 0 8px;line-height:1.5' } }));
    }
    const tileGroups = new Map(t.tileGroups?.map(g => [g.id, g]));
    const isSelected = (tile: number) => {
        const a=worldmapBrushMaterial(t,selected), b=worldmapBrushMaterial(t,tile);
        return selected===tile || background==='auto' && a?.kind===b?.kind && !!a && !!b
            && (a.kind!=='sea' || (a.background==='plain')===(b.background==='plain'));
    };
    const button = (id: string, label: string, tile: number) => el('button', { class: 'btn' + (isSelected(tile) ? ' active' : ''), attrs: { type: 'button', 'aria-pressed': String(isSelected(tile)), title: label, style: 'display:flex;flex-direction:column;align-items:center;gap:4px;padding:6px 2px;min-height:64px;font-size:11px;white-space:normal' },
        dataset: { testid: id, tile: String(tile) }, children: [el('span', { attrs: { style: 'display:block;width:32px;height:32px;image-rendering:pixelated;' + tilesetTileBackgroundStyle(t, tile, 32) } }), el('span', { text: label })], on: { click: () => onSelect(tile) } });

    const seen = new Set<string>();
    const order = ['grass','sand','snow','river','road','sea','forest','mountain','snowforest','bridge-horizontal','bridge-vertical','conifer','snowmountain'];
    const allBrushes = worldmapBrushes();
    const brushes = background==='auto' ? [...allBrushes].sort((a,b)=>(order.includes(a.kind)?order.indexOf(a.kind):100)-(order.includes(b.kind)?order.indexOf(b.kind):100)) : allBrushes;

    const v2Grids = new Map<WorldmapBrushCategory, HTMLElement>();
    for (const sec of V2_CATEGORY_SECTIONS) {
        v2Grids.set(sec.key, el('div', { attrs: { style: 'display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px' } }));
    }
    const legacyGrid = el('div', { attrs: { style: 'display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px' } });
    const extraGrid = el('div', { attrs: { style: 'display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px' } });

    if (background==='auto' || layer === 'lower')
        for (const key of background==='auto' ? ['sea'] : ['sea', background === 'sea' ? 'grass' : background]) {
            const group = tileGroups.get('worldmap-brush-plain-' + key);
            if (group)
                legacyGrid.append(button('worldmap-brush-plain-' + key, key === 'sea' ? '바다 · 땅 지우기' : group.name + ' 바탕', group.tileIds[0]!));
        }

    for (const brush of brushes) {
        if (background!=='auto' && brush.layer !== layer) continue;
        if (background!=='auto' && layer === 'lower' && brush.background !== background && brush.background !== 'water' && brush.background !== 'any') continue;
        if (background!=='auto' && brush.background === 'water' && background !== 'sea' && background !== 'grass') continue;
        if (background==='auto') {
            if (seen.has(brush.kind)) continue;
            seen.add(brush.kind);
        }
        const group = tileGroups.get(brush.id);
        if (!group) continue;
        const auto = t.autotileGroups?.find(g => g.id === brush.id);
        const isV2 = brush.kind.startsWith('wm_v2_');
        const tile = isV2 && brush.layer === 'lower' && brush.neighborhood === 8
            ? (auto?.variantMap['255'] ?? auto?.variantMap['0'] ?? group.tileIds[0]!)
            : (auto?.variantMap['0'] ?? group.tileIds[0]!);
        if (isV2) {
            const cat = V2_CATEGORY_MAP.get(brush.kind) ?? 'land';
            const label = brush.name.replace(/^v2\s+/u, '');
            v2Grids.get(cat)!.append(button(brush.id, label, tile));
        } else {
            const targetGrid = background==='auto' && !order.includes(brush.kind) ? extraGrid : legacyGrid;
            const label = background==='auto' ? brush.name.replace(' 해안','') : brush.name;
            targetGrid.append(button(brush.id, label, tile));
        }
    }

    // 1. Primary v2 Overworld Remaster Sections (front-and-center, open by default!)
    for (const sec of V2_CATEGORY_SECTIONS) {
        const grid = v2Grids.get(sec.key)!;
        if (!grid.childElementCount) continue;
        const det = el('details', { attrs: { open: '' } });
        det.append(el('summary', { text: `${sec.title} (${grid.childElementCount})`, attrs: { style: 'font-size:12px;font-weight:600;cursor:pointer;margin:8px 0 5px' } }));
        det.append(grid);
        root.append(det);
    }

    // 2. Legacy-compatible (reskinned) brushes neatly tucked below
    if (legacyGrid.childElementCount) {
        const legDet = el('details');
        legDet.append(el('summary', { text: `기본 호환 붓 · 리마스터 (${legacyGrid.childElementCount})`, attrs: { style: 'font-size:11.5px;cursor:pointer;margin:10px 0 5px' } }));
        legDet.append(legacyGrid);
        root.append(legDet);
    }
    if (extraGrid.childElementCount) {
        const extra = el('details');
        extra.append(el('summary', { text: `추가 호환 바이옴 (${extraGrid.childElementCount})`, attrs: { style: 'font-size:11.5px;cursor:pointer;margin:8px 0 5px' } }));
        extra.append(extraGrid);
        root.append(extra);
    }

    if (background==='auto' || layer === 'lower') {
        const height = el('div', { attrs: { style: 'display:flex;flex-wrap:wrap;gap:4px;margin-top:10px' } });
        for (const [id, name, mode] of [['plateau', '고원·절벽', 'set'], ['flatten', '높이 지우기', 'flatten']] as const)
            height.append(el('button', { class: 'btn', text: name, attrs: { type: 'button' }, dataset: { testid: 'worldmap-brush-' + id }, on: { click: () => { editorState.set({ tool: 'relief', layer: 'lower', activePaletteStamp: null, reliefMode: mode, reliefLevel: 1, reliefTopGrass: false, reliefDoodad: null, reliefRoughSize: 'S', brushSize: 1 }); rerender(); } } }));
        height.append(el('button', { class: 'btn', text: '고개·경사로', attrs: { type: 'button' }, dataset: { testid: 'worldmap-brush-slope' }, on: { click: () => { editorState.set({ tool: 'relief', layer: 'lower', activePaletteStamp: null, reliefTopGrass: false, reliefDoodad: 'ramp:slope', reliefRampWidth: 2 }); rerender(); } } }));
        root.append(height);
    }
    return root;
}
