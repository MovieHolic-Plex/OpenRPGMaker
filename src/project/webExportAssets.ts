import { charsetBattler, partyWalkChipBattler, RETRO_FALLBACK_PARTY_BATTLERS, resolvePartyBattleCharset } from "@/assets/charsetBattlers";
import { BATTLE_SCENERY_CATALOG, battleSceneryStill } from "@/assets/battleSceneryCatalog";
import { tilesetBattleBackground } from "@/battle/battleBackdrop";
import { findOpeningStillPackEntry } from "@/assets/openingStillPackRuntime";
import { openingStillPackUrl } from "@/assets/openingStillPackCdn";
import { BUNDLED_IMAGE_ASSETS, TEX_DIALOGUE_FRAME, TEX_TILESET, unusedGraftSourceTextureKeys } from "@/assets/bundled";
import { isKnownRetiredResource, resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { FIELD_BATTLE_BACKGROUND_ID } from "@/project/databaseEnemyTroopRecordModel";
import {
  findSharedPortrait,
  sharedExpressionSetIdOf,
  sharedPortraitExpressionSiblings,
  sharedPortraitId,
} from "@/assets/sharedPortraitAssets";
import { isCinematicBustVeilStyle, isDualFullbodyVeilStyle } from "@/project/playSurfaceScaleMode";
import { comboBustResourceId, comboMemberActorIds } from "@/project/comboBust";
import { resolveBattleStaging } from "@/project/battleStaging";
import { DEFAULT_GAME_OVER_BACKGROUND_RESOURCE_ID } from "./cinematicSettings";
import { battlerIdleAnimation } from "@/assets/battlerIdleAnimations";
import { bundledPixelEnemySheet } from "@/assets/pixelEnemySheets";
import { findBgmRuntimeEntry } from "@/assets/bgmCatalogRuntime";
import { bgmTrackUrl } from "@/assets/bgmCdn";
import { BATTLER_PLACEMENTS } from "@/battle/battlerPlacements";
import { skinPartySpriteUrl } from "@/battle/partySpriteResources";
import { getBattleSkin, resolveSkinId } from "@/battle/skins/registry";
import { isTrainerPictureSize } from "@/player/trainerPictureSize";
import { PLAYER_RUNTIME_AUDIO_RESOURCE_IDS } from "@/player/playerRuntimeAudioIds";
import { monsterSfxRuntimeResourceIds } from "@/assets/monsterSfxAssets";
import { getResourceProfileSpec } from "@/project/resourceProfiles";
import type { ResourceKind } from "@/project/types";
import { requiredRuntimeAssetPaths } from "@/project/webExportRuntimeAssets";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { PLACEABLE_OVERLAY_TEXTURE_KEYS } from "@/player/placeableOverlayGraphics";
import { RETRO_PIXEL_FX_KEYS, RETRO_PIXEL_FX_SOUNDS, retroPixelFxResourceId } from "@/assets/retroPixelAnimations";
import { retroTimelineSoundIds } from "@/battle/retroSkillTimeline";
import { reviewedFaceIdForCharset } from "@/assets/reviewedCharsetFaces";
import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import type { Project } from "@/project/types";
import type { WebExportAsset } from "@/project/webExportTypes";
import { webUploadedAssetPath } from './webUploadedAssetPath';
import { transitVehicle } from "@/project/mapTransit";
import { transitVehicleFromSpriteId } from "@/project/transitVehicleSprites";
import { vehicleSheet } from "@/project/vehicles";
import { parseFieldFxId } from "@/project/containerFx";
import { inferInteractivePropEra, interactivePropById, interactivePropForContainer, parseInteractivePropSpriteId } from "@/project/interactiveProps";
import { opening3DBundledPublicPaths } from "@/project/openingEngineCatalog";
import battleTrainerSpriteFiles from "@/assets/battleTrainerSpriteFiles.json" with { type: "json" };
export { safeFileName } from './webUploadedAssetPath';

const encoder = new TextEncoder();

export function collectWebExportAssets(project: Project): readonly WebExportAsset[] {
  const ids = collectProjectStrings(project);
  // These backgrounds are selected by battleBackdrop at runtime, so they need
  // not appear in an authored troop or terrain row. Export their real bytes.
  if (project.system.battleUiStyle === "pokemon") ids.add("battle-skin-pokemon-backdrop");
  if (Object.values(project.maps).some((map) => map.climate?.mode === "fixed" && map.climate.weather === "snow")) {
    ids.add("scarloxy-backdrop-ice");
  }
  // Retro (side-view dot) battles swap bundled effects for the pixel-fx sheets and play their sounds from
  // source tables (retroPixelAnimations, retroSkillTimeline) — none of those ids are in project data.
  if (getBattleSkin(resolveSkinId(project.system.battleUiStyle)).motionStyle === "retro") {
    for (const key of RETRO_PIXEL_FX_KEYS) ids.add(retroPixelFxResourceId(key));
    for (const sound of Object.values(RETRO_PIXEL_FX_SOUNDS)) ids.add(sound);
    for (const sound of retroTimelineSoundIds()) ids.add(sound);
  }
  // Dialogue shows the reviewed face paired with a speaker's walking sprite (dialogue.ts reviewedFaceIdForCharset).
  for (const actor of project.database.actors) {
    const face = actor.characterResourceId ? reviewedFaceIdForCharset(actor.characterResourceId, actor.characterIndex ?? 0) : undefined;
    if (face) ids.add(face);
  }
  for (const map of Object.values(project.maps)) for (const event of map.events) for (const page of event.pages ?? []) {
    const spriteId = page.graphic?.sprite?.id;
    if (!spriteId) continue;
    const pattern = typeof page.graphic.pattern === "number" ? page.graphic.pattern : 0;
    const face = reviewedFaceIdForCharset(spriteId, decodeCharsetFrameIndex(pattern).characterIndex);
    if (face) ids.add(face);
  }
  // The player always loads the placeable overlay textures (rock/gem charset, tree) — see
  // projectBundledTextureKeys in bundled.ts — so the export must always ship them.
  for (const key of PLACEABLE_OVERLAY_TEXTURE_KEYS) ids.add(key);
  // 탈것(system.vehicles) 그림 시트는 id·size 만 저장하므로 문자열 수집에 안 걸린다(bundled.ts 와 동일).
  for (const vehicle of project.system.vehicles ?? []) ids.add(vehicleSheet(vehicle.id, vehicle).textureKey);
  // 연계기 「얼굴 교차」 컷인은 런타임이 배우의 결의 흉상을 고른다 — 데이터에 이름이 없으니 같이 싣는다(project/comboBust.ts).
  if (resolveBattleStaging(project.system.battleStaging).comboCutIn === "faces") {
    for (const actorId of comboMemberActorIds(project)) for (const candidate of comboBustResourceId(project, actorId)) ids.add(candidate.resourceId);
  }
  // 양쪽 전신(dual-fullbody-veil)·시네마틱 흉상(cinematic-bust-veil) 대화창은 얼굴·흉상 ID를 런타임에 같은 인물의 전신·흉상 초상으로 승격한다
  // (dialogue.ts promoteFaceToFullPortrait / promoteFaceToBustPortrait / resolveVeilCornerFaceResourceId).
  if (isDualFullbodyVeilStyle(project) || isCinematicBustVeilStyle(project)) {
    for (const id of [...ids]) {
      const setId = sharedExpressionSetIdOf(id);
      if (setId) {
        const baseExpr = findSharedPortrait(id)?.expression ?? "base";
        const fullId = sharedPortraitId(setId, "full", baseExpr);
        const bustId = sharedPortraitId(setId, "bust", baseExpr);
        if (findSharedPortrait(fullId)) ids.add(fullId);
        if (findSharedPortrait(bustId)) ids.add(bustId);
      } else if (id === "generated-face-actor1-bust") {
        ids.add("generated-face-actor1-full");
      } else if (id === "generated-face-actor1-full") {
        ids.add("generated-face-actor1-bust");
      }
    }
  }
  // 공용 흉상·전신은 대사의 표정에 따라 런타임이 같은 모양의 다른 표정 그림으로 바꾼다 — 참조된 모양의 5표정을 같이 싣는다.
  for (const id of [...ids]) for (const sibling of sharedPortraitExpressionSiblings(id)) ids.add(sibling);
  const usedUploadedIds = collectUsedUploadedAssetIds(project);
  const assets = new Map<string, WebExportAsset>();
  for (const path of requiredRuntimeAssetPaths(project)) {
    assets.set(path, { kind: "public", sourcePath: path, zipPath: path });
  }
  if (getBattleSkin(resolveSkinId(project.system.battleUiStyle)).scenery === "layered") {
    // 겹 배경 5지형 × 4레이어는 저장소에 커밋된 번들 그림이다(public/assets/generated/battle-scenery).
    // 지형은 전투마다 위치·기후로 정해지므로 전부 싣는다(약 1.3MB).
    for (const entry of BATTLE_SCENERY_CATALOG) {
      for (const path of Object.values(entry.layers)) {
        assets.set(path, { kind: "public", sourcePath: path, zipPath: path });
      }
    }
  }
  // 종류 id(battle-scenery-*)의 단일 그림 — 몬스터 대치에서 이 id 를 고르면 이 한 장을 깐다(다섯 장 약 35KB).
  for (const entry of BATTLE_SCENERY_CATALOG) {
    assets.set(entry.preview, { kind: "public", sourcePath: entry.preview, zipPath: entry.preview });
  }
  // 맵에 battleBackground 가 비어 있거나 battle-scenery-field 일 때 런타임 타일셋 폴백이 고르는 측면 전투 배경 스틸도 내보낸다.
  for (const map of Object.values(project.maps)) {
    const fallbackBg = tilesetBattleBackground(project, map.id);
    const still = fallbackBg ? battleSceneryStill(fallbackBg) : undefined;
    if (still) {
      assets.set(still.image, {
        kind: "public",
        sourcePath: still.image,
        zipPath: still.image,
        resourceId: still.resourceId,
      });
    }
  }
  const unusedGraftSources = unusedGraftSourceTextureKeys(project, ids);
  for (const key of unusedGraftSources) ids.delete(key);
  for (const asset of BUNDLED_IMAGE_ASSETS) {
    if (
      asset.textureKey === TEX_TILESET
      || asset.textureKey === TEX_DIALOGUE_FRAME
      || ids.has(asset.textureKey)
    ) {
      assets.set(asset.path, {
        kind: "public",
        sourcePath: asset.path,
        zipPath: asset.path,
        resourceId: asset.textureKey,
      });
    }
  }
  if ([...ids].some((id) => charsetBattler(id))) {
    const path = "assets/easyrpg/AUTHORS.md";
    assets.set(path, { kind: "public", sourcePath: path, zipPath: path });
  }
  for (const id of ids) {
    const charset = charsetBattler(id);
    if (charset) {
      // The caster's element-specific pose sheet is selected at runtime, never stored in the actor row.
      assets.set(charset.castPath, {
        kind: "public", sourcePath: charset.castPath, zipPath: charset.castPath,
        resourceId: `${charset.resourceId}-cast`,
      });
    }
    const idle = battlerIdleAnimation(id);
    if (idle) assets.set(idle.path, { kind: "public", sourcePath: idle.path, zipPath: idle.path });
    // 도트 측면 전투의 적 도트 시트도 경로로만 참조된다(pixelEnemySheets.ts) — 같은 id 면 함께 싣는다.
    // 저작 시트(uploaded)는 public 파일이 없다 — collectUsedUploadedAssetIds 가 시트 자산을 싣는다.
    const pixelSheet = bundledPixelEnemySheet(id);
    if (pixelSheet) assets.set(pixelSheet.path, { kind: "public", sourcePath: pixelSheet.path, zipPath: pixelSheet.path });
    const bundled = BUNDLED_IMAGE_ASSETS.find((asset) => asset.textureKey === id);
    if (bundled) {
      assets.set(bundled.path, { kind: "public", sourcePath: bundled.path, zipPath: bundled.path, resourceId: id });
      continue;
    }
    const url = resolveAssetResourceUrl(id, { project });
    // The editor may stream catalog music from a CDN; the shipped player uses its local path.
    const catalogTrack = findBgmRuntimeEntry(id);
    const catalogStill = findOpeningStillPackEntry(id);
    const path = localPublicPath(catalogTrack ? bgmTrackUrl(catalogTrack.fileName, {})
      : catalogStill ? openingStillPackUrl(catalogStill.fileName, {}) : url);
    if (path && url) assets.set(path, { kind: "public", sourcePath: localPublicPath(url) ?? url, zipPath: path, resourceId: id });
  }
  for (const id of usedUploadedIds) {
    const asset = project.assets.uploaded[id];
    if (!asset) continue;
    const zipPath = webUploadedAssetPath(asset);
    assets.set(zipPath, { kind: "uploaded", asset, zipPath });
  }
  // 맵 위를 다니는 탈것(map.transit — 승용차 흐름·버스·지하철)의 시트는 런타임이 경로로 읽는다(playSceneTransit ensureFrames) —
  // 프로젝트 문자열에는 차량 id 만 있고 그림 경로가 없어, 출하 판본에 차·열차 그림이 하나도 실리지 않았다
  // (사용자 2026-10-30 「차가 안 나옴」 — 첫사랑 1.16 판본에서 modern-city/vehicles·jp-city/vehicles 전부 404).
  for (const path of transitVehicleImagePaths(project)) assets.set(path, { kind: "public", sourcePath: path, zipPath: path });
  // 트레이너 전투 그림도 런타임이 경로로 읽는다(battleAssetPrefetch.ts:69, emeraldTrainerIntro.ts:40 —
  // /assets/battle-trainers/<role>/<file>.png). 프로젝트에는 역할 id 만 있어 출하 판본에 폴더가 통째로 빠졌고,
  // 아스트라 1.19 트레이너 전투 그림 10종이 404 였다(QA-AH119-001).
  for (const path of trainerSpriteImagePaths(project)) assets.set(path, { kind: "public", sourcePath: path, zipPath: path });
  // 상호작용 오브젝트 100종 멀티프레임 PNG 스트립(interaction.propId / fx:prop:<id> / wardrobe 자동 업그레이드)을 출하 판본에 싣는다.
  for (const path of interactivePropStripPaths(project)) assets.set(path, { kind: "public", sourcePath: path, zipPath: path });
  // HD-2D 3D 오프닝·엔딩(engine3d)이 런타임에 읽는 번들 건물·지형·FantasyPeople 캐릭터 시트를 출하 판본에 싣는다.
  const cinematicSequences = [
    project.system.opening,
    project.system.titleIntro,
    ...(project.endings ?? []).flatMap((ending) => [
      ending.presentation?.sequence,
      ending.presentation?.afterCredits,
      ending.continueTo?.sequence,
    ]),
  ];
  for (const seq of cinematicSequences) {
    for (const scene of seq?.scenes ?? []) {
      if (scene.kind !== "animatic" || !scene.composition?.engine3d) continue;
      for (const path of opening3DBundledPublicPaths(scene.composition.engine3d)) {
        assets.set(path, { kind: "public", sourcePath: path, zipPath: path });
      }
    }
  }
  if (ids.has('tex_worldmap_selected')) {
    const path = 'assets/worldmap-icons/ATTRIBUTION.md';
    assets.set(path, { kind: 'public', sourcePath: path, zipPath: path });
  }
  // 저작자 표기 정본. CC BY 계열 기본 에셋(EasyRPG RTP 등)은 번들 여부와 무관하게 표기 의무가
  // 따라오므로 조건부로 돌리지 않는다 — 타이틀 화면의 라이선스 표기도 이 파일을 연다.
  assets.set("assets/ATTRIBUTION.md", { kind: "public", sourcePath: "assets/ATTRIBUTION.md", zipPath: "assets/ATTRIBUTION.md" });
  return [...assets.values()].sort((left, right) => left.zipPath.localeCompare(right.zipPath));
}

/**
 * Troops' trainer battle sprites (troop.trainerSprite.{front,back,throw,backThrow}) as public paths (no leading /).
 * The runtime composes these paths itself, so they never appear in project strings the collector walks. Only roles
 * whose art is actually committed are shipped: the file names come from battleTrainerSpriteFiles.json, which
 * scripts/content/sync-battle-trainer-sprite-files.mjs regenerates from public/assets/battle-trainers/.
 * Uploaded picture ids are not handled here — collectUsedUploadedAssetIds ships those.
 */
export function trainerSpriteImagePaths(project: Project): string[] {
  const bundled = /^[a-z][a-z0-9_]*$/u;
  const files = battleTrainerSpriteFiles as Readonly<Record<string, readonly string[]>>;
  const paths = new Set<string>();
  const add = (role: string | undefined): void => {
    if (!role || !bundled.test(role)) return;
    if (Object.hasOwn(project.assets.uploaded, role)) return;
    for (const file of Object.hasOwn(files, role) ? files[role]! : []) paths.add(`assets/battle-trainers/${role}/${file}`);
  };
  for (const troop of project.database.troops) {
    const sprite = troop.trainerSprite;
    if (!sprite) continue;
    add(sprite.front);
    add(sprite.back);
    add(sprite.throw);
    add(sprite.backThrow);
  }
  return [...paths].sort();
}

/** 맵 탈것 노선(map.transit.routes[].vehicles) 및 차량 이벤트(`tveh:<id>`)가 쓰는 차량 시트의 public 경로(앞 / 없음). 목록에 없는 id 는 건너뛴다. */
export function transitVehicleImagePaths(project: Project): string[] {
  const paths = new Set<string>();
  const addBySpriteId = (spriteId: string | undefined): void => {
    const image = transitVehicleFromSpriteId(spriteId)?.image;
    if (image) paths.add(image.replace(/^\/+/u, ""));
  };
  for (const map of Object.values(project.maps)) {
    for (const route of map.transit?.routes ?? []) {
      if (route.enabled === false) continue;
      for (const id of route.vehicles ?? []) {
        const image = transitVehicle(id)?.image;
        if (image) paths.add(image.replace(/^\/+/u, ""));
      }
    }
    for (const ev of map.events) {
      addBySpriteId(ev.sprite?.id);
      for (const page of ev.pages ?? []) addBySpriteId(page.graphic?.sprite?.id);
    }
  }
  return [...paths].sort();
}

/**
 * Resource ids the project still references whose art was deleted (see retiredAssets.ts).
 * Export skips them; the caller reports them as warnings instead of failing the whole export.
 */
export function collectRetiredExportReferences(project: Project): readonly string[] {
  const authored = new Set<string>();
  collectStrings({ ...project, audioDescriptions: undefined, monsterMetadata: undefined }, authored);
  // Only ids the author's data actually references — not the implicit runtime defaults collectProjectStrings adds.
  return [...authored]
    .filter((id) => id !== FIELD_BATTLE_BACKGROUND_ID && isKnownRetiredResource(id) && !resolveAssetResourceUrl(id, { project }))
    .sort();
}

export function collectUsedUploadedAssetIds(project: Project): Set<string> {
  const ids = collectProjectStrings(project);
  const uploaded = new Set<string>();
  for (const id of Object.keys(project.assets.uploaded)) {
    if (ids.has(id)) uploaded.add(id);
  }
  // 저작 적 도트 시트: 초상(=monsterResourceId)이 쓰이면 meta 로만 이어진 3×3 시트 자산도 함께 쓰인다.
  for (const id of [...uploaded]) {
    const sheetId = project.assets.uploaded[id]?.meta?.pixelEnemySheet?.sheetResourceId;
    if (sheetId && Object.hasOwn(project.assets.uploaded, sheetId)) uploaded.add(sheetId);
  }
  return uploaded;
}

export function estimateAssetBytes(asset: WebExportAsset): number {
  return asset.kind === "uploaded" ? (asset.asset.ref ? asset.asset.ref.bytes : dataUrlBytes(asset.asset.dataUrl ?? "").length) : 0;
}

export function exportAssetSourceUrl(sourcePath: string): string {
  return /^https?:\/\//i.test(sourcePath) ? sourcePath : `/${sourcePath.replace(/^\//, "")}`;
}

export function invalidExportDependencyBytes(bytes: Uint8Array): boolean {
  const prefix = new TextDecoder().decode(bytes.subarray(0, 512)).trimStart();
  return bytes.length === 0 || /^(?:<!doctype\s+html\b|<(?:html|head|body)\b)/i.test(prefix);
}

export function dataUrlBytes(dataUrl: string): Uint8Array {
  const comma = dataUrl.indexOf(",");
  if (comma < 0) return encoder.encode(dataUrl);
  const meta = dataUrl.slice(0, comma).toLowerCase();
  const body = dataUrl.slice(comma + 1);
  if (meta.endsWith(";base64")) return base64ToBytes(body);
  return encoder.encode(decodeURIComponent(body));
}

// 바이너리 dataUrl 문자열 폭발·오탐 방지(기존).
const USAGE_WALK_SKIPPED_KEYS: readonly string[] = ["uploaded"];

// resourceProfiles 는 저작자가 고를 수 있는 리소스 **카탈로그** 다 — 「쓸 수 있는 것」 이지
// 「쓰는 것」 이 아니다. 그래서 오디오 행만 사용처 집계에서 뺀다.
//
// - 오디오: 빈 프로젝트에 100개 20.2MB 가 등록돼 있는데 실제 재생은 두 트랙뿐이다. 진짜 재생은
//   system.defaultBgmResourceId 처럼 별도 필드에 박혀 있어 그쪽에서 잡힌다.
// - 이미지: 그대로 센다. webExportFacesetFaces.test.ts 가 "등록만 하고 대사에 안 쓴 얼굴도
//   함께 나간다" 를 현재 계약으로 못 박아 뒀고, 그 이유("저작 중 고른 얼굴이 빠지는 사고를
//   막는다")가 타당하다. 전량이 0.37MB 라 이걸 뒤집어 벌 이득도 없다.
//
// - 칩셋: 맵이 쓰는 칩셋 그림은 타일셋(tilesets[*].image)으로 이미 잡힌다. 카탈로그 행까지 세면 모든 번들 칩셋
//   시트(수십 MB)가 모든 게임에 실렸고, 2026-10-07 저작권 정리로 파일이 지워진 합본 마을 칩셋 행
//   (tex_easyrpg_chipset_combined_town, 모든 새 프로젝트의 기본 카탈로그) 때문에 빈 프로젝트까지
//   «runtime-asset-unavailable» 로 웹·HTML 내보내기가 실패했다(2026-10-23 실측).
//
// 어느 쪽이든 카탈로그 행 자체는 project.json 에 그대로 남으므로 id→파일 해석은 계속 동작한다.
const USAGE_WALK_CATALOG_KEY = "resourceProfiles";

function collectProjectStrings(project: Project): Set<string> {
  const values = new Set<string>();
  if ([project.system.gameOver, ...(project.system.gameOvers ?? []).map(row => row.settings)].some(settings => !settings?.backgroundResourceId)) values.add(DEFAULT_GAME_OVER_BACKGROUND_RESOURCE_ID);
  collectStrings({ ...project, audioDescriptions: undefined, monsterMetadata: undefined }, values);
  // This resource is read only by the persistent confirm-page portrait controller.
  // Keep it explicit even if export's general project-string walk changes later.
  if (project.meta.oprnOpeningBook?.portraitMotion?.resourceId) values.add(project.meta.oprnOpeningBook.portraitMotion.resourceId);
  // Party menus resolve a separately authored sibling icon at runtime. Retain
  // those indirect dependencies when pruning uploaded assets for publication.
  if (isEmeraldMonsterStyle(project)) for (const species of project.database.monsterSpecies ?? []) {
    const front = species.graphic.monsterResourceId;
    const icon = front?.replace(/_front$/u, '_icon');
    if (icon && icon !== front && project.assets.uploaded[icon]) values.add(icon);
  }
  // Trainer portraits are resolved from the event's shared charset slot at runtime.
  // Their resource IDs are implicit, just like sibling party icons.
  if (isEmeraldMonsterStyle(project) && ['oprn_emerald_field_cast_1', 'oprn_emerald_field_cast_2'].some(id => values.has(id))) {
    for (const [id, asset] of Object.entries(project.assets.uploaded)) {
      if (id.startsWith('oprn_emerald_trainer_') && asset.kind === 'picture' &&
          isTrainerPictureSize(asset.meta.width ?? 0, asset.meta.height ?? 0)) values.add(id);
    }
  }
  // 소스에 박힌 재생 — 프로젝트 문자열에는 없지만 플레이어가 반드시 읽는다.
  for (const id of PLAYER_RUNTIME_AUDIO_RESOURCE_IDS) values.add(id);
  // 몬스터 장르 기본 효과음 세트 — 소스에서 고르는 소리라 위 훑기로는 보이지 않는다. 다른 장르의 내보내기에는 싣지 않는다.
  for (const id of monsterSfxRuntimeResourceIds(project)) values.add(id);
  const skinId = resolveSkinId(project.system.battleUiStyle);
  const facing = BATTLER_PLACEMENTS[skinId].partyFacing;
  // Include reserve actors too: party membership/order can change after export.
  for (const actor of project.database.actors) {
    // 무기 계열로 갈아 서는 시트(ActorRecord.weaponBattleSheets) — 어느 무기를 들지는 내보낸 뒤에 정해진다.
    for (const sheet of Object.values(actor.weaponBattleSheets ?? {})) values.add(sheet);
    if (facing === "front") {
      const retro = getBattleSkin(skinId).motionStyle === "retro";
      const rawSheet = resolvePartyBattleCharset(actor, retro);
      const rejectedUploadedWalkSheet = Boolean(rawSheet && project.assets.uploaded[rawSheet]?.kind === "charset");
      const actorForBattle = rejectedUploadedWalkSheet ? { ...actor, battleCharacterResourceId: undefined } : actor;
      const sheet = rejectedUploadedWalkSheet ? resolvePartyBattleCharset(actorForBattle, retro) : rawSheet;
      if (sheet) { values.add(sheet); continue; }
      // 칩 대응이 없으면 그 배우의 걷기 칩으로 선다(battleWalkChipBattler.ts). 칩을 못 풀 때를 위해 기본 도트도 싣는다.
      const walkChip = retro ? partyWalkChipBattler(actorForBattle, retro) : undefined;
      if (walkChip) values.add(walkChip.characterResourceId);
      // 칩 대응이 없으면 자리 순서에 따라 두 기본 도트 중 하나가 선다 — 파티 순서는 내보낸 뒤에도 바뀐다.
      if (retro) { for (const fallback of RETRO_FALLBACK_PARTY_BATTLERS) values.add(fallback); continue; }
    }
    // Either fallback slot can be selected after reordering the party.
    for (const index of [0, 1]) {
      const sprite = skinPartySpriteUrl(project, skinId, index, facing, actor);
      if (sprite) values.add(sprite.resourceId);
    }
  }
  // 배치된 커스텀 상호작용 프롭(author_interactive_prop)은 propId / fx:prop:<id> 로만 참조되므로
  // 해당하는 uploaded resourceId 를 명시적으로 수집해 내보내기 시 스트립 바이트가 누락되지 않게 한다.
  for (const rid of collectReferencedCustomPropResourceIds(project)) values.add(rid);
  return values;
}

function collectReferencedCustomPropResourceIds(project: Project): readonly string[] {
  const resourceIds = new Set<string>();
  const addProp = (id: string | undefined) => {
    const prop = interactivePropById(id, project);
    if (prop?.resourceId) resourceIds.add(prop.resourceId);
  };
  const scanCommands = (commands: readonly unknown[] | undefined) => {
    if (!Array.isArray(commands)) return;
    for (const raw of commands) {
      if (!raw || typeof raw !== "object") continue;
      const cmd = raw as { kind?: unknown; animationId?: unknown; then?: unknown[]; else?: unknown[]; body?: unknown[]; cases?: Array<{ commands?: unknown[] }> };
      if (cmd.kind === "showAnimation" && typeof cmd.animationId === "string") {
        const fx = parseFieldFxId(cmd.animationId, project);
        if (fx?.kind === "prop") addProp(fx.propId);
      }
      if (Array.isArray(cmd.then)) scanCommands(cmd.then);
      if (Array.isArray(cmd.else)) scanCommands(cmd.else);
      if (Array.isArray(cmd.body)) scanCommands(cmd.body);
      if (Array.isArray(cmd.cases)) {
        for (const c of cmd.cases) scanCommands(c?.commands);
      }
    }
  };
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      const legacyPropId = parseInteractivePropSpriteId(event.sprite?.id);
      if (legacyPropId) addProp(legacyPropId);
      for (const page of event.pages ?? []) {
        const inter = page.interaction;
        if (inter?.kind === "container" && inter.propId) addProp(inter.propId);
        const spritePropId = parseInteractivePropSpriteId(page.graphic?.sprite?.id);
        if (spritePropId) addProp(spritePropId);
        scanCommands(page.commands);
      }
      scanCommands(event.commands);
    }
  }
  for (const common of project.commonEvents ?? []) scanCommands(common.commands);
  return [...resourceIds];
}

export function isAudioCatalogRow(row: unknown): boolean {
  if (typeof row !== "object" || row === null) return false;
  const kind = (row as { readonly kind?: unknown }).kind;
  // 모르는 kind 는 getResourceProfileSpec 이 이미지 스펙으로 떨어뜨린다 — 안전한 쪽 기본값.
  return typeof kind === "string" && getResourceProfileSpec(kind as ResourceKind).media === "audio";
}

function isChipsetCatalogRow(row: unknown): boolean {
  return typeof row === "object" && row !== null && (row as { readonly kind?: unknown }).kind === "chipset";
}

function collectStrings(value: unknown, out: Set<string>): void {
  if (typeof value === "string") {
    out.add(value);
    return;
  }
  if (Array.isArray(value)) {
    for (const item of value) collectStrings(item, out);
    return;
  }
  if (typeof value !== "object" || value === null) return;
  for (const [key, child] of Object.entries(value)) {
    if (USAGE_WALK_SKIPPED_KEYS.includes(key)) continue;
    if (key === USAGE_WALK_CATALOG_KEY && Array.isArray(child)) {
      collectStrings(child.filter((row) => !isAudioCatalogRow(row) && !isChipsetCatalogRow(row)), out);
      continue;
    }
    collectStrings(child, out);
  }
}

function interactivePropStripPaths(project: Project): readonly string[] {
  const paths = new Set<string>();
  const addProp = (id: string | undefined) => {
    const prop = interactivePropById(id, project);
    // 커스텀 프롭(resourceId 있음)은 collectUsedUploadedAssetIds 가 project.assets.uploaded 에 보존하므로 public/ 경로로 추가하지 않는다.
    if (prop && !prop.resourceId && !prop.stripPath.startsWith("data:")) paths.add(prop.stripPath);
  };
  const mapEras = new Set<ReturnType<typeof inferInteractivePropEra>>();
  for (const map of Object.values(project.maps)) {
    const tileset = project.tilesets[map.tilesetId];
    mapEras.add(inferInteractivePropEra(map.tilesetId, tileset?.name));
  }
  const addContainerFallback = (style: string, eventName?: string, era?: ReturnType<typeof inferInteractivePropEra>) => {
    const auto = interactivePropForContainer(style as Parameters<typeof interactivePropForContainer>[0], eventName, era);
    if (auto) addProp(auto.id);
  };
  const scanCommands = (
    commands: readonly unknown[] | undefined,
    eventName?: string,
    era?: ReturnType<typeof inferInteractivePropEra>,
    allEras?: boolean,
  ) => {
    if (!Array.isArray(commands)) return;
    for (const raw of commands) {
      if (!raw || typeof raw !== "object") continue;
      const cmd = raw as { kind?: unknown; animationId?: unknown; then?: unknown[]; else?: unknown[]; body?: unknown[]; cases?: Array<{ commands?: unknown[] }> };
      if (cmd.kind === "showAnimation" && typeof cmd.animationId === "string") {
        const fx = parseFieldFxId(cmd.animationId);
        if (fx?.kind === "prop") addProp(fx.propId);
        else if (fx?.kind === "container") {
          if (allEras && mapEras.size > 0) {
            for (const mapEra of mapEras) addContainerFallback(fx.style, eventName, mapEra);
          } else {
            addContainerFallback(fx.style, eventName, era);
          }
        }
      }
      if (Array.isArray(cmd.then)) scanCommands(cmd.then, eventName, era, allEras);
      if (Array.isArray(cmd.else)) scanCommands(cmd.else, eventName, era, allEras);
      if (Array.isArray(cmd.body)) scanCommands(cmd.body, eventName, era, allEras);
      if (Array.isArray(cmd.cases)) {
        for (const c of cmd.cases) scanCommands(c?.commands, eventName, era, allEras);
      }
    }
  };
  for (const map of Object.values(project.maps)) {
    const tileset = project.tilesets[map.tilesetId];
    const era = inferInteractivePropEra(map.tilesetId, tileset?.name);
    for (const event of map.events) {
      const legacyPropId = parseInteractivePropSpriteId(event.sprite?.id);
      if (legacyPropId) addProp(legacyPropId);
      for (const page of event.pages ?? []) {
        const inter = page.interaction;
        if (inter?.kind === "container") {
          if (inter.propId) addProp(inter.propId);
          else if (inter.style) addContainerFallback(inter.style, event.name, era);
        }
        const spritePropId = parseInteractivePropSpriteId(page.graphic?.sprite?.id);
        if (spritePropId) addProp(spritePropId);
        scanCommands(page.commands, event.name, era);
      }
      scanCommands(event.commands, event.name, era);
    }
  }
  for (const common of project.commonEvents ?? []) scanCommands(common.commands, undefined, undefined, true);
  return [...paths];
}

function localPublicPath(url: string | null): string | null {
  if (!url?.startsWith("/")) return null;
  const path = url.slice(1);
  return path.includes("://") || path.includes("..") ? null : path;
}

function base64ToBytes(value: string): Uint8Array {
  if (typeof atob !== "function") return encoder.encode(value);
  const binary = atob(value);
  const bytes = new Uint8Array(binary.length);
  for (let index = 0; index < binary.length; index += 1) bytes[index] = binary.charCodeAt(index);
  return bytes;
}
