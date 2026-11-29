// src/editor/assetStore/storeUndo.ts
/**
 * 스토어 넣기를 정확히 되돌리기 · 프로젝트에서 빼기 · 옛 판본 찌꺼기 정리. 순수 함수(Project 만 만진다).
 *
 * 되돌리기는 넣기 직전 그 키들(에셋·타일셋 id, 그 그림의 캐릭터 이름표·리소스 목록 줄)의 모습을 들고 있다가 그대로 되돌린다.
 * 새 판본으로 바꾼 넣기면 옛 판본이 되살아난다. 넣은 뒤 맵·이벤트가 그것을 쓰기 시작했으면 지우지 않고 이유를 돌려준다.
 */
import { storeProjectId, type StorePackManifest } from "@/assetStore/format";
import { storeAnimationId, storeAppearanceId } from "@/assetStore/pack";
import type { BattleAnimationRecord, CharacterAppearanceRecord, CharsetLabelOverride, Project, ResourceProfile, TilesetDef, UploadedAsset } from "@/project/types";
import type { ProjectPlugin } from "@/project/plugins/types";

export interface StoreAddSnapshot {
  readonly assets: Readonly<Record<string, UploadedAsset | null>>;
  readonly tilesets: Readonly<Record<string, TilesetDef | null>>;
  readonly labels: readonly CharsetLabelOverride[];
  readonly profiles: readonly ResourceProfile[];
  /** 짝 초상이 만든 캐릭터 외형(넣기 전 모습, 없었으면 null). 옛 되돌리기 기록에는 없다. */
  readonly appearances?: Readonly<Record<string, CharacterAppearanceRecord | null>>;
  /** 팩 전투 애니메이션(넣기 전 모습, 없었으면 null). 옛 되돌리기 기록에는 없다. */
  readonly animations?: Readonly<Record<string, BattleAnimationRecord | null>>;
  /** 팩 플러그인(넣기 전 모습, 없었으면 null). */
  readonly plugins?: Readonly<Record<string, ProjectPlugin | null>>;
}

/** 넣기가 건드릴 키 — 매니페스트만 보고 안다(넣기 전에 잡아야 하므로). */
export function storeAddKeys(manifest: StorePackManifest, slug: string): { assetIds: string[]; tilesetIds: string[]; appearanceIds: string[]; animationIds: string[]; pluginIds: string[] } {
  return {
    animationIds: (manifest.content.battleAnimations ?? []).map((record) => storeAnimationId(slug, record.id)),
    assetIds: Object.keys(manifest.content.assets).map((id) => storeProjectId(slug, id)),
    tilesetIds: Object.keys(manifest.content.tilesets).map((id) => storeProjectId(slug, id)),
    appearanceIds: (manifest.content.characters ?? []).filter((c) => c.portraits).map((c) => storeAppearanceId(slug, c.asset, c.characterIndex)),
    pluginIds: (manifest.content.plugins ?? []).map((p) => p.id),
  };
}

const isStoreAppearance = (id: string, prefix: string): boolean => id.startsWith(`${prefix}appearance-`);

/**
 * 프로젝트 자료에서 이 외형·전투 애니메이션 레코드들을 뺀 사본(쓰는 곳 검색이 레코드 자신을 「쓰는 곳」으로 세지 않게 —
 * 애니메이션 레코드는 시트 에셋 id 를 들고 있다).
 */
function withoutRecords(
  project: Project,
  ids: ReadonlySet<string>,
  pluginOverrides?: Readonly<Record<string, NonNullable<Project["plugins"]>[number] | null>>,
): Project {
  const appearances = project.database?.characterAppearances?.some((record) => ids.has(record.id));
  const animations = project.database?.battleAnimations?.some((record) => ids.has(record.id));
  const hasPluginChanges = Boolean(
    (project.plugins?.some((p) => ids.has(p.id))) ||
      (pluginOverrides && Object.keys(pluginOverrides).length > 0),
  );
  if (ids.size === 0 && !hasPluginChanges) return project;
  if (!appearances && !animations && !hasPluginChanges) return project;

  let nextPlugins = project.plugins;
  if (hasPluginChanges) {
    const base = (project.plugins ?? []).filter((p) => !ids.has(p.id));
    if (pluginOverrides) {
      const rest = base.filter((p) => !Object.hasOwn(pluginOverrides, p.id));
      for (const before of Object.values(pluginOverrides)) {
        if (before) rest.push(before);
      }
      nextPlugins = rest.length > 0 ? rest : undefined;
    } else {
      nextPlugins = base.length > 0 ? base : undefined;
    }
  }

  return {
    ...project,
    ...(hasPluginChanges ? { plugins: nextPlugins } : {}),
    database: {
      ...project.database,
      ...(appearances ? { characterAppearances: project.database.characterAppearances!.filter((record) => !ids.has(record.id)) } : {}),
      ...(animations ? { battleAnimations: project.database.battleAnimations.filter((record) => !ids.has(record.id)) } : {}),
    },
  };
}

export function captureStoreAdd(project: Project, keys: { assetIds: readonly string[]; tilesetIds: readonly string[]; appearanceIds?: readonly string[]; animationIds?: readonly string[]; pluginIds?: readonly string[] }): StoreAddSnapshot {
  const assetSet = new Set(keys.assetIds);
  const own = <T>(record: Record<string, T>, id: string): T | null => (Object.hasOwn(record, id) ? structuredClone(record[id]!) : null);
  return {
    assets: Object.fromEntries(keys.assetIds.map((id) => [id, own(project.assets.uploaded, id)])),
    tilesets: Object.fromEntries(keys.tilesetIds.map((id) => [id, own(project.tilesets, id)])),
    labels: structuredClone((project.charsetLabels ?? []).filter((label) => assetSet.has(label.textureKey))),
    profiles: structuredClone(project.resourceProfiles.filter((profile) => profile.assetId !== undefined && assetSet.has(profile.assetId))),
    appearances: Object.fromEntries((keys.appearanceIds ?? []).map((id) => [id, structuredClone(project.database?.characterAppearances?.find((record) => record.id === id) ?? null)])),
    ...(keys.animationIds?.length ? { animations: Object.fromEntries(keys.animationIds.map((id) => [id, structuredClone(project.database?.battleAnimations?.find((record) => record.id === id) ?? null)])) } : {}),
    ...(keys.pluginIds?.length ? { plugins: Object.fromEntries(keys.pluginIds.map((id) => [id, structuredClone((project.plugins ?? []).find((p) => p.id === id) ?? null)])) } : {}),
  };
}

/**
 * 프로젝트에서 이 id 들을 누가 쓰는지(맵의 타일셋, 이벤트·DB 의 그림·소리 id). 쓰는 곳 이름 몇 개.
 * 스토어가 붙인 id 는 `store_<slug>__<id>` 라 우연히 겹치지 않으므로 문자열 검색으로 충분하다.
 */
export function storeItemUsages(project: Project, ids: readonly string[], ignore: ReadonlySet<string> = new Set()): string[] {
  if (ids.length === 0) return [];
  const used: string[] = [];
  const idSet = new Set(ids);
  for (const map of Object.values(project.maps)) {
    if (idSet.has(map.tilesetId)) { used.push(map.name || map.id); continue; }
    const text = JSON.stringify(map);
    if (ids.some((id) => text.includes(`"${id}"`))) used.push(map.name || map.id);
  }
  // 맵 밖(DB·시스템·공용 이벤트·메타 등)은 자료 덩어리를 통째로 훑는다. 그림·타일셋 정의 자체와 맵(위에서 봄)은 뺀다.
  const skip: ReadonlySet<string> = new Set(["maps", "assets", "tilesets", "resourceProfiles", "charsetLabels"]);
  for (const [key, value] of Object.entries(project)) {
    if (skip.has(key) || value === undefined) continue;
    const text = JSON.stringify(value);
    if (ids.some((id) => text.includes(`"${id}"`))) used.push(key === "database" || key === "system" ? "데이터베이스·시스템" : key === "commonEvents" ? "공용 이벤트" : "프로젝트 설정");
  }
  // 다른 타일셋이 이식 원본·참고문서 원본으로 가리키면 그것도 쓰는 곳이다.
  for (const tileset of Object.values(project.tilesets)) {
    if (idSet.has(tileset.id) || ignore.has(tileset.id)) continue;
    const grafts = (tileset.tileGrafts ?? []).some((graft) => idSet.has(graft.sourceChipset));
    if (grafts || (tileset.referenceSourceTilesetId && idSet.has(tileset.referenceSourceTilesetId))) used.push(tileset.name || tileset.id);
  }
  return [...new Set(used)];
}

/** 넣기 직전 모습으로 되돌린다. 쓰는 곳이 있으면 아무것도 바꾸지 않고 그 이름들을 돌려준다. */
export function undoStoreAdd(project: Project, snapshot: StoreAddSnapshot): { ok: true } | { ok: false; usedBy: string[] } {
  const created = [
    ...Object.entries(snapshot.assets).filter(([, before]) => before === null).map(([id]) => id),
    ...Object.entries(snapshot.tilesets).filter(([, before]) => before === null).map(([id]) => id),
  ];
  const newAppearances = Object.entries(snapshot.appearances ?? {}).filter(([, before]) => before === null).map(([id]) => id);
  const newAnimations = Object.entries(snapshot.animations ?? {}).filter(([, before]) => before === null).map(([id]) => id);
  const newPlugins = Object.entries(snapshot.plugins ?? {}).filter(([, before]) => before === null).map(([id]) => id);
  const records = new Set([...Object.keys(snapshot.appearances ?? {}), ...Object.keys(snapshot.animations ?? {})]);
  const usedBy = storeItemUsages(
    withoutRecords(project, records, snapshot.plugins),
    [...created, ...newAppearances, ...newAnimations, ...newPlugins],
    new Set(Object.keys(snapshot.tilesets)),
  );
  if (usedBy.length > 0) return { ok: false, usedBy };
  for (const [id, before] of Object.entries(snapshot.animations ?? {})) {
    const at = project.database.battleAnimations.findIndex((record) => record.id === id);
    if (before && at >= 0) project.database.battleAnimations[at] = structuredClone(before);
    else if (before) project.database.battleAnimations.push(structuredClone(before));
    else if (at >= 0) project.database.battleAnimations.splice(at, 1);
  }
  for (const [id, before] of Object.entries(snapshot.appearances ?? {})) {
    const rest = (project.database.characterAppearances ?? []).filter((record) => record.id !== id);
    project.database.characterAppearances = before ? [...rest, structuredClone(before)] : rest;
  }
  for (const [id, before] of Object.entries(snapshot.assets)) {
    if (before) project.assets.uploaded[id] = structuredClone(before);
    else delete project.assets.uploaded[id];
  }
  for (const [id, before] of Object.entries(snapshot.tilesets)) {
    if (before) project.tilesets[id] = structuredClone(before);
    else delete project.tilesets[id];
  }
  const keys = new Set(Object.keys(snapshot.assets));
  project.charsetLabels = [...(project.charsetLabels ?? []).filter((label) => !keys.has(label.textureKey)), ...structuredClone(snapshot.labels)];
  project.resourceProfiles = [...project.resourceProfiles.filter((profile) => profile.assetId === undefined || !keys.has(profile.assetId)), ...structuredClone(snapshot.profiles)];
  for (const [id, before] of Object.entries(snapshot.plugins ?? {})) {
    const list = project.plugins ?? [];
    const at = list.findIndex((p) => p.id === id);
    if (before && at >= 0) list[at] = structuredClone(before);
    else if (before) list.push(structuredClone(before));
    else if (at >= 0) list.splice(at, 1);
    project.plugins = list.length > 0 ? list : undefined;
  }
  return { ok: true };
}

/** 이 상품이 프로젝트에 넣은 에셋·타일셋·플러그인 id. */
export function storeItemKeys(project: Project, slug: string): { assetIds: string[]; tilesetIds: string[]; appearanceIds: string[]; animationIds: string[]; pluginIds: string[] } {
  const assetIds = Object.values(project.assets.uploaded).filter((asset) => asset.origin?.itemSlug === slug).map((asset) => asset.id);
  const assets = new Set(assetIds);
  const prefix = storeProjectId(slug, "");
  const tilesetIds = Object.values(project.tilesets)
    .filter((tileset) => tileset.id.startsWith(prefix) || (tileset.image.type === "uploaded" && assets.has(tileset.image.id)))
    .map((tileset) => tileset.id);
  const appearanceIds = (project.database?.characterAppearances ?? []).filter((record) => isStoreAppearance(record.id, prefix)).map((record) => record.id);
  const animationIds = (project.database?.battleAnimations ?? []).filter((record) => record.id.startsWith(`${prefix}anim-`)).map((record) => record.id);
  const pluginIds = (project.plugins ?? []).filter((p) => p.origin?.source === "store" && p.origin.slug === slug).map((p) => p.id);
  return { assetIds, tilesetIds, appearanceIds, animationIds, pluginIds };
}

/** 프로젝트에서 이 상품을 뺀다(받아 둔 파일은 그대로). 쓰는 곳이 있으면 바꾸지 않는다. */
export function removeStoreItem(project: Project, slug: string): { ok: true; removed: number } | { ok: false; usedBy: string[] } {
  const keys = storeItemKeys(project, slug);
  return removeKeys(project, keys);
}

/** 새 판본에 없는 옛 판본 에셋(같은 상품 출처인데 지금 판본 매니페스트에 없는 것). */
export function staleStoreAssetIds(project: Project, slug: string, currentAssetIds: readonly string[]): string[] {
  const current = new Set(currentAssetIds);
  return storeItemKeys(project, slug).assetIds.filter((id) => !current.has(id));
}

export function removeStaleStoreAssets(project: Project, staleIds: readonly string[]): { ok: true; removed: number } | { ok: false; usedBy: string[] } {
  const stale = new Set(staleIds);
  const tilesetIds = Object.values(project.tilesets).filter((t) => t.image.type === "uploaded" && stale.has(t.image.id)).map((t) => t.id);
  return removeKeys(project, { assetIds: [...staleIds], tilesetIds });
}

function removeKeys(project: Project, keys: { assetIds: string[]; tilesetIds: string[]; appearanceIds?: string[]; animationIds?: string[]; pluginIds?: string[] }): { ok: true; removed: number } | { ok: false; usedBy: string[] } {
  const appearances = new Set(keys.appearanceIds ?? []);
  const animations = new Set(keys.animationIds ?? []);
  const pluginSet = new Set(keys.pluginIds ?? []);
  const ids = [...keys.assetIds, ...keys.tilesetIds, ...appearances, ...animations, ...pluginSet];
  const usedBy = storeItemUsages(
    withoutRecords(project, new Set([...appearances, ...animations, ...pluginSet])),
    ids,
    new Set(keys.tilesetIds),
  );
  if (usedBy.length > 0) return { ok: false, usedBy };
  if (pluginSet.size > 0) {
    const rest = (project.plugins ?? []).filter((p) => !pluginSet.has(p.id));
    project.plugins = rest.length > 0 ? rest : undefined;
  }
  if (animations.size > 0) project.database.battleAnimations = project.database.battleAnimations.filter((record) => !animations.has(record.id));
  if (appearances.size > 0) project.database.characterAppearances = (project.database.characterAppearances ?? []).filter((record) => !appearances.has(record.id));
  const assets = new Set(keys.assetIds);
  for (const id of keys.assetIds) delete project.assets.uploaded[id];
  for (const id of keys.tilesetIds) delete project.tilesets[id];
  project.charsetLabels = (project.charsetLabels ?? []).filter((label) => !assets.has(label.textureKey));
  project.resourceProfiles = project.resourceProfiles.filter((profile) => profile.assetId === undefined || !assets.has(profile.assetId));
  return { ok: true, removed: ids.length };
}
