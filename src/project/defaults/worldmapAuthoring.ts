import { bundledJson } from './bundledJson';
import type { AutotileGroup, TilesetDef } from '../types';
import { WORLDMAP_SELECTED_TEXTURE, WORLDMAP_SELECTED_ICONS } from './worldmapSelected';
export const WORLDMAP_AUTHORING_ID = 'worldmap_authoring';
export const WORLDMAP_AUTHORING_TEXTURE = 'tex_worldmap_authoring';
const getSheet = () => bundledJson('worldmapAuthoringSheet');
export function worldmapBrushes() { return getSheet().brushes; }
const BACKGROUND_NAMES: Record<string, string> = { grass: '초원', sand: '사막', snow: '설원' };
function materialName(name: string, background: string): string {
    return BACKGROUND_NAMES[background] ? `${name} · ${BACKGROUND_NAMES[background]}` : name;
}
const WATER_V2_KINDS = [
    'wm_v2_deep_ocean',
    'wm_v2_coral_atoll',
    'wm_v2_cloud_sea',
    'wm_v2_frozen_sea',
    'wm_v2_volcanic_lava',
    'wm_v2_toxic_bog',
    'wm_v2_azure_river',
] as const;
const V2_LAND_KINDS = new Set([
    'wm_v2_emerald_plains',
    'wm_v2_terraced_fields',
    'wm_v2_golden_dunes',
    'wm_v2_wasteland_crater',
    'wm_v2_frost_tundra',
    'wm_v2_golden_farmland',
    'wm_v2_badlands_mesa',
]);
const V2_ROUTE_KINDS = new Set([
    'wm_v2_highway_network',
    'wm_v2_dirt_trail',
    'wm_v2_royal_cobble_road',
    'wm_v2_steam_railway',
]);
const LIQUID_KINDS = ['sea', 'river', 'lava', 'toxic', ...WATER_V2_KINDS];
const WATER_TAG_KINDS = ['sea', 'river', 'wm_v2_deep_ocean', 'wm_v2_coral_atoll', 'wm_v2_frozen_sea', 'wm_v2_azure_river'];

type SheetLandmark = { id: string; name: string; en: string; family: string; width: number; height: number; rows: readonly (readonly number[])[] };
type SheetBridge = { id: string; name: string; en: string; axis: 'horizontal' | 'vertical'; tile: number };
type SheetProp = { id: string; name: string; en: string; family: string; walkable: boolean; tile: number };

/** Refresh only bundle-owned liquid flags, including prototypes saved before deployment. */
function ensureWaterFlags(t: TilesetDef): boolean {
    const sheet = getSheet();
    const own = t.image.type === 'bundled' && t.image.id === WORLDMAP_AUTHORING_TEXTURE;
    const grafts = t.tileGrafts ?? [];
    const authored = grafts.filter(g => g.sourceChipset === WORLDMAP_AUTHORING_TEXTURE);
    const occupied = new Set(grafts.map(g => g.targetTile));
    const cells = own ? [...sheet.tiles.flatMap((_, i) => occupied.has(i) ? [] : [{sourceTile: i, targetTile: i}]), ...authored] : authored;
    let changed = false;
    for (const {sourceTile, targetTile} of cells) {
        const kind = sheet.tiles[sourceTile]?.kind;
        if (!kind || !LIQUID_KINDS.includes(kind) && !kind.startsWith('bridge-')) continue;
        const meta = t.tileMeta?.[targetTile];
        if (meta?.source !== 'bundled-default') continue;
        const pass = t.passability[targetTile];
        const horizontal = kind === 'bridge-horizontal', vertical = kind === 'bridge-vertical';
        const expected = {up: vertical, down: vertical, left: horizontal, right: horizontal};
        if (!pass || JSON.stringify(pass) !== JSON.stringify(expected)) {
            t.passability[targetTile] = expected;
            meta.passage = horizontal || vertical ? 'passable' : 'solid';
            changed = true;
        }
        if (WATER_TAG_KINDS.includes(kind) && !meta.tags?.includes('water')) {
            meta.tags = [...(meta.tags ?? []), 'water'];
            changed = true;
        }
    }
    return changed;
}

function groups(remap: (tile: number) => number): AutotileGroup[] {
    const sheet = getSheet();
    return sheet.brushes.filter(b => b.variantMap).map<AutotileGroup>(b => {
        const forests = ['forest', 'conifer', 'jungleforest', 'deadforest', 'snowforest'];
        const mountains = ['mountain', 'snowmountain', 'volcano', 'mesa'];
        const riverLike = (t: { kind: string }) => t.kind === 'river' || t.kind.startsWith('bridge-');
        const lowerGround = b.layer !== 'upper' && ![...LIQUID_KINDS, 'road', ...V2_ROUTE_KINDS].includes(b.kind) && !b.kind.startsWith('bridge-');
        const connects = sheet.tiles.flatMap((t, i) => {
            // v2 continent land biomes connect smoothly to EVERY other v2 land biome so plains<->desert<->snow
            // never draw fake sandy coastlines against each other, while still drawing coasts against oceans/seas!
            if (V2_LAND_KINDS.has(b.kind)) {
                return (V2_LAND_KINDS.has(t.kind) || (t.layer === 'lower' && !LIQUID_KINDS.includes(t.kind) && !t.kind.startsWith('wm_v2_')))
                    ? [remap(i)]
                    : [];
            }
            if (b.kind === 'wm_v2_cloud_sea') {
                return (t.kind === 'wm_v2_cloud_sea') ? [remap(i)] : [];
            }
            const match = b.background === 'sea'
                ? t.layer === 'lower' && !['sea', 'lava', 'toxic', ...WATER_V2_KINDS].includes(t.kind)
                : b.kind === 'river' || b.kind.startsWith('bridge-') ? ['river', 'sea'].includes(t.kind) || t.kind.startsWith('bridge-')
                    : b.kind === 'road' ? t.kind === 'road' || t.kind.startsWith('bridge-')
                        : forests.includes(b.kind) ? forests.includes(t.kind)
                            : mountains.includes(b.kind) ? mountains.includes(t.kind)
                                : t.kind === b.kind || lowerGround && riverLike(t);
            return match ? [remap(i)] : [];
        });
        return { id: b.id, name: materialName(b.name, b.background), neighborhood: b.neighborhood === 4 ? 4 : 8,
            layer: b.layer === 'upper' ? 'upper' : 'lower', memberTileIds: b.tiles.map(remap), connectTileIds: connects,
            variantMap: Object.fromEntries(Object.entries(b.variantMap!).map(([mask, tile]) => [mask, remap(tile)])) };
    });
}

/** Append-only: original raster materials and every authored cell keep their IDs. */
export function attachWorldmapAuthoringBrushes(t: TilesetDef): boolean {
    const sheet = getSheet();
    let changed = false;
    const own = t.image.type === 'bundled' && t.image.id === WORLDMAP_AUTHORING_TEXTURE;
    const mapping = new Map<number, number>();
    const existing = new Map(t.tileGrafts?.filter(g => g.sourceChipset === WORLDMAP_AUTHORING_TEXTURE).map(g => [g.sourceTile, g.targetTile]));
    for (let tile = 0; tile < sheet.count; tile++) {
        const occupied = t.tileGrafts?.some(g => g.targetTile === tile);
        const before = existing.get(tile) ?? (own && !occupied ? tile : undefined), target = before ?? t.count++;
        if (before === undefined) {
            (t.tileGrafts ??= []).push({ targetTile: target, sourceChipset: WORLDMAP_AUTHORING_TEXTURE, sourceTile: tile });
            changed = true;
        }
        if (own && target >= t.count) { t.count = target + 1; changed = true; }
        mapping.set(tile, target);
        const m = sheet.tiles[tile]!;
        if (t.tileMeta?.[target]) continue;
        changed = true;
        t.passability[target] = { up: m.walkable, down: m.walkable, left: m.walkable, right: m.walkable };
        // Upper walkable bridges & routes use priority='lower' so MZ top-down collision overrides water/terrain underneath cleanly
        const isV2Bridge = m.kind === 'wm_v2_bridge_horizontal' || m.kind === 'wm_v2_bridge_vertical';
        const isV2Route = V2_ROUTE_KINDS.has(m.kind);
        t.priority[target] = (isV2Bridge || isV2Route) ? 'lower' : (m.layer === 'upper' ? 'upper' : 'lower');
        t.terrain[target] = 0;
        (t.tileMeta ??= [])[target] = { label: materialName(m.label, m.background), description: '연결 붓: 이웃에 맞춰 경계·모서리·교차로를 고른다.',
            defaultLayer: m.layer === 'upper' ? 'upper' : 'lower', passage: m.walkable ? 'passable' : 'solid',
            tags: ['worldmap-brush', m.kind, m.background], source: 'bundled-default' };
    }
    const remap = (tile: number) => mapping.get(tile)!;
    const added = groups(remap);
    const historical = (t.tileMeta ?? []).flatMap((m, i) => m.tags?.includes('worldmap-material') ? [{ i, label: m.label ?? '' }] : []);
    for (const g of added)
        if (g.id.endsWith('-sea'))
            g.connectTileIds!.push(...historical.filter(m => !['바다', '강', '용암', '독수'].includes(m.label)).map(m => m.i));
    t.autotileGroups ??= [];
    for (const g of added) {
        const before = t.autotileGroups.find(old => old.id === g.id);
        if (!before) { t.autotileGroups.push(g); changed = true; }
        else if (JSON.stringify(before.memberTileIds) === JSON.stringify(g.memberTileIds)
            && JSON.stringify(before.variantMap) === JSON.stringify(g.variantMap)
            && JSON.stringify(before.connectTileIds) !== JSON.stringify(g.connectTileIds)) {
            before.connectTileIds = g.connectTileIds; changed = true;
        }
    }
    const paletteGroups = [...sheet.brushes.map(b => ({ id: b.id, name: materialName(b.name, b.background), role: 'terrain' as const,
            defaultLayer: b.layer === 'upper' ? 'upper' as const : 'lower' as const, tileIds: b.tiles.map(remap),
            description: `연결 붓 · 바탕 ${b.background}`, placementRules: '대표 칸을 칠하면 이웃 연결을 계산한다. 숲·산·강·길은 위층, 대륙·바다는 아래층.', source: 'bundled-default' as const })),
        ...sheet.tiles.slice(0, 15).map((m, i) => ({ id: 'worldmap-brush-plain-' + m.kind, name: m.label, role: 'terrain' as const, defaultLayer: 'lower' as const, tileIds: [remap(i)], description: '단일 바탕 칸. 주변 연결 붓도 다시 맞춘다.', placementRules: '아래층 바탕을 채운다. 바다로 칠하면 땅을 깎는다.', source: 'bundled-default' as const }))];
    t.tileGroups ??= [];
    for (const g of paletteGroups) {
        const before = t.tileGroups.find(old => old.id === g.id);
        if (!before) { t.tileGroups.push(g); changed = true; }
        else if (before.source === 'bundled-default' && JSON.stringify(before.tileIds) !== JSON.stringify(g.tileIds)) {
            before.tileIds = g.tileIds; changed = true;
        }
    }

    const ext = sheet as unknown as { landmarks?: readonly SheetLandmark[]; bridges?: readonly SheetBridge[]; props?: readonly SheetProp[] };
    t.structureKits ??= [];

    // Attach all v2 overworld landmarks (2x2 & 3x3)
    for (const lm of ext.landmarks ?? []) {
        const rows = lm.rows.map((row, dy) => row.map((srcTile, dx) => {
            const target = remap(srcTile), bottom = dy === lm.height - 1, entrance = bottom && dx === Math.floor(lm.width / 2), walk = !bottom || entrance;
            t.passability[target] = { up: walk, down: walk, left: walk, right: walk };
            t.priority[target] = 'upper';
            t.terrain[target] = 0;
            t.tileMeta![target] = {
                label: entrance ? `${lm.name} 입구` : lm.name,
                description: `${lm.name} (${lm.en})`,
                defaultLayer: 'upper',
                passage: !bottom ? 'star' : entrance ? 'passable' : 'solid',
                tags: entrance ? ['worldmap-icon', 'worldmap-v2', lm.family, '입구'] : ['worldmap-icon', 'worldmap-v2', lm.family],
                source: 'bundled-default',
            };
            return target;
        }));
        const kitId = 'wmi-v2-' + lm.id;
        if (!t.structureKits.some(k => k.id === kitId)) {
            t.structureKits.push({
                id: kitId,
                name: lm.name,
                kind: 'section',
                tileSize: 16,
                width: lm.width,
                height: lm.height,
                rows: rows.map(row => ({ tiles: row.map(() => -1), upperTiles: row })),
                learnedFrom: 'db-authored',
                ai: {
                    role: 'prop',
                    repeatability: 'fixed',
                    layerHome: 'upper',
                    description: `${lm.name} (${lm.en})`,
                    placementRules: '열린 육지 위에 전체 키트로 놓는다. 이동 이벤트는 별도.',
                    tags: ['worldmap-icon', 'worldmap-v2', lm.family],
                },
            });
            changed = true;
        }
    }

    // Attach all 6 walkable overworld bridge kits (upperTiles + priority='lower' + PASS overrides water/river underneath!)
    for (const br of ext.bridges ?? []) {
        const target = remap(br.tile);
        t.passability[target] = { up: true, down: true, left: true, right: true };
        t.priority[target] = 'lower';
        t.terrain[target] = 0;
        t.tileMeta![target] = {
            label: br.name,
            description: `${br.name} (${br.en}) — 강·해협 위를 통행 가능하게 잇는 오버월드 교량.`,
            defaultLayer: 'upper',
            passage: 'passable',
            tags: ['worldmap-bridge', 'worldmap-v2', br.axis],
            source: 'bundled-default',
        };
        const kitId = 'wmi-v2-' + br.id;
        if (!t.structureKits.some(k => k.id === kitId)) {
            t.structureKits.push({
                id: kitId,
                name: br.name,
                kind: 'section',
                tileSize: 16,
                width: 1,
                height: 1,
                rows: [{ tiles: [-1], upperTiles: [target] }],
                learnedFrom: 'db-authored',
                ai: {
                    role: 'terrain',
                    repeatability: 'repeat',
                    layerHome: 'upper',
                    description: `${br.name} (${br.en})`,
                    placementRules: '강·해협 위 상위 레이어에 놓아 물 위를 걸어 건너게 한다.',
                    tags: ['worldmap-bridge', 'worldmap-v2', br.axis],
                },
            });
            changed = true;
        }
    }

    // Attach all 6 maritime & overworld decorative props (1x1 upper kits)
    for (const pr of ext.props ?? []) {
        const target = remap(pr.tile);
        t.passability[target] = { up: pr.walkable, down: pr.walkable, left: pr.walkable, right: pr.walkable };
        t.priority[target] = pr.walkable ? 'lower' : 'upper';
        t.terrain[target] = 0;
        t.tileMeta![target] = {
            label: pr.name,
            description: `${pr.name} (${pr.en})`,
            defaultLayer: 'upper',
            passage: pr.walkable ? 'passable' : 'solid',
            tags: ['worldmap-prop', 'worldmap-v2', pr.family],
            source: 'bundled-default',
        };
        const kitId = 'wmi-v2-' + pr.id;
        if (!t.structureKits.some(k => k.id === kitId)) {
            t.structureKits.push({
                id: kitId,
                name: pr.name,
                kind: 'section',
                tileSize: 16,
                width: 1,
                height: 1,
                rows: [{ tiles: [-1], upperTiles: [target] }],
                learnedFrom: 'db-authored',
                ai: {
                    role: 'prop',
                    repeatability: 'fixed',
                    layerHome: 'upper',
                    description: `${pr.name} (${pr.en})`,
                    placementRules: '바다·운해·해안·대륙 위 상위 레이어 장식으로 배치한다.',
                    tags: ['worldmap-prop', 'worldmap-v2', pr.family],
                },
            });
            changed = true;
        }
    }

    return ensureWaterFlags(t) || changed;
}

export function createWorldmapAuthoringTileset(): TilesetDef {
    const sheet = getSheet();
    const t: TilesetDef = { id: WORLDMAP_AUTHORING_ID, name: '월드맵 · 연결 지형 붓', family: 'worldmap-kit', kind: 'custom',
        image: { type: 'bundled', id: WORLDMAP_AUTHORING_TEXTURE }, tileSize: 16, tilesPerRow: sheet.tilesPerRow, count: sheet.count,
        priority: [], passability: [], terrain: [], referenceSourceTilesetId: 'worldmap_selected' };
    attachWorldmapAuthoringBrushes(t);
    for (const icon of WORLDMAP_SELECTED_ICONS.filter(i => i.theme === 'fantasy')) {
        const rows = icon.rows.map((row, dy) => row.map((sourceTile, dx) => {
            const target = t.count++, bottom = dy === icon.height - 1, entrance = bottom && dx === Math.floor(icon.width / 2), walk = !bottom || entrance;
            (t.tileGrafts ??= []).push({ targetTile: target, sourceChipset: WORLDMAP_SELECTED_TEXTURE, sourceTile });
            t.passability[target] = { up: walk, down: walk, left: walk, right: walk };
            t.priority[target] = 'upper';
            t.terrain[target] = 0;
            t.tileMeta![target] = { label: entrance ? `${icon.name} 입구` : icon.name, description: icon.name, defaultLayer: 'upper', passage: !bottom ? 'star' : entrance ? 'passable' : 'solid', tags: entrance ? ['worldmap-icon', '입구'] : ['worldmap-icon'], source: 'bundled-default' };
            return target;
        }));
        (t.structureKits ??= []).push({ id: 'wmi-' + icon.id, name: icon.name, kind: 'section', tileSize: 16, width: icon.width, height: icon.height,
            rows: rows.map(row => ({ tiles: row.map(() => -1), upperTiles: row })), learnedFrom: 'db-authored',
            ai: { role: 'prop', repeatability: 'fixed', layerHome: 'upper', description: icon.name, placementRules: '열린 육지 위에 전체 키트로 놓는다. 이동 이벤트는 별도.' } });
    }
    return t;
}

export function ensureWorldmapAuthoringBrushes(project: {
    tilesets: Record<string, TilesetDef>;
}): boolean {
    let changed = false;
    for (const t of Object.values(project.tilesets))
        if (t.id === WORLDMAP_AUTHORING_ID || t.family === 'worldmap-kit' && t.tileGroups?.some(g => g.id.startsWith('worldmap-material-')))
            changed = attachWorldmapAuthoringBrushes(t) || changed;
    return changed;
}
