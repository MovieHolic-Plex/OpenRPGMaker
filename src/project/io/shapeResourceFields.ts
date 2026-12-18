import { validateTilesetReferences } from "../tilesetReferences";
import { isShopUiPreset } from '../shopUiPresets';
import { validateFieldMenu } from '../fieldMenu';
import { validateDialogueSystem } from '../dialogueSystem';
import { validateVnExtras } from '../vnExtras';
import { validateVnLook } from '../vnLook';
import { validateStoryJournal } from "../storyJournal";
import { validateMusicScore } from '../musicScore';
import { validateOpeningPortraitMotion } from '../openingPortraitMotion';
import { isInteriorRoomShape } from "@/project/interiorRoomFootprint";
import { parsePublication } from "../publication";
import {
  CONCEPT_PLACE_COUNT_MAX,
  CONCEPT_PLACE_LEVEL_MAX,
  isConceptPlaceLevel,
  isConceptFloorMaterial,
  isConceptPlaceRole,
  isConceptPlaceSize,
  isConceptWallMaterial,
  validateConceptChipId,
} from "../types/conceptBundle";
import { isPaletteSlotRole } from "../tilesetPalette";
import { TERM_KEYS } from "../terms";
import { assert, requireArray, requireBoolean, requireNumber, requireRecord, requireString, resourceKinds } from "./guards";
import { validateAssetRef } from "./shapeReferenceFields";
import { validateTileGroupKnowledgeFields } from "./validateTilesetKnowledgeFields";

export function validateMeta(value: unknown): void {
  const meta = requireRecord("meta", value);
  requireString("meta.title", meta.title);
  requireString("meta.author", meta.author);
  if (meta.oprnMonsterStyle !== undefined) {
    const style = requireRecord('meta.oprnMonsterStyle', meta.oprnMonsterStyle);
    assert(style.version === 1 && style.reference === 'emerald', 'Invalid monster style reference');
    assert(Object.keys(style).every(key => key === 'version' || key === 'reference'), 'Unknown monster style field');
  }
  if(meta.oprnShopPreset!==undefined)assert(isShopUiPreset(requireString('shop preset',meta.oprnShopPreset)),'Unknown shop preset');
  if(meta.oprnOpeningBook!==undefined){
    const book=requireRecord('opening book',meta.oprnOpeningBook);
    assert(book.version===1&&['amber','ivory'].includes(String(book.ink)),'Invalid opening book');
    const ids=requireArray('opening book sceneIds',book.sceneIds);
    assert(ids.length>=1&&ids.length<=64&&new Set(ids).size===ids.length,'Invalid opening book pages');
    for(const id of ids)assert(requireString('opening page id',id).length>0,'Empty page id');
    if(book.portraitResourceId!==undefined)assert(requireString('opening portrait',book.portraitResourceId).length>0,'Empty opening portrait');
    if(book.portraitMotion!==undefined){
      assert(typeof book.portraitResourceId==='string'&&book.portraitResourceId.length>0,'Portrait motion needs a still portrait fallback');
      validateOpeningPortraitMotion(book.portraitMotion, ids as string[]);
    }
  }
  if (meta.oprnFieldMenu !== undefined) validateFieldMenu(meta.oprnFieldMenu);
  if (meta.oprnDialogueSystem !== undefined) validateDialogueSystem(meta.oprnDialogueSystem);
  if (meta.oprnVnExtras !== undefined) validateVnExtras(meta.oprnVnExtras);
  if (meta.oprnVnLook !== undefined) validateVnLook(meta.oprnVnLook);
  if (meta.oprnStoryJournal !== undefined) validateStoryJournal(meta.oprnStoryJournal);
  if (meta.oprnJpCityPinRepairs !== undefined) {
    for (const item of requireArray("meta.oprnJpCityPinRepairs", meta.oprnJpCityPinRepairs)) {
      const record = requireRecord("jp_city pin repair", item);
      requireString("jp_city pin repair mapId", record.mapId);
      requireString("jp_city pin repair era", record.era);
      requireString("jp_city pin repair at", record.at);
      requireNumber("jp_city pin repair moved", record.moved);
    }
  }
  if(meta.oprnMenuSounds!==undefined) {
    const sounds=requireRecord('meta.oprnMenuSounds',meta.oprnMenuSounds);
    assert(Object.keys(sounds).every(k=>['cursor','confirm','cancel'].includes(k)),'Unknown menu sound cue');
    for(const value of Object.values(sounds))requireString('menu sound resource',value);
  }
  if (meta.oprnMusicScores !== undefined) {
    const scores = requireRecord('meta.oprnMusicScores', meta.oprnMusicScores);
    assert(Object.keys(scores).length <= 32, 'At most32 music scores');
    for(const value of Object.values(scores)) validateMusicScore(requireRecord('music score', value).score);
  }
  if (meta.publication !== undefined) parsePublication(meta.publication);
  if (meta.language !== undefined) {
    const lang = requireString("meta.language", meta.language);
    assert(lang === "ko" || lang === "en" || lang === "ja" || lang === "zh" || lang === "auto", `meta.language가 올바르지 않습니다: ${lang}`);
  }
  if (meta.customCredits !== undefined) {
    requireString("meta.customCredits", meta.customCredits);
  }
  if (meta.localizations !== undefined) {
    const localizations = requireRecord("meta.localizations", meta.localizations);
    for (const [locale, rawTable] of Object.entries(localizations)) {
      const table = requireRecord(`meta.localizations.${locale}`, rawTable);
      for (const [key, text] of Object.entries(table)) {
        requireString(`meta.localizations.${locale}.${key}`, text);
      }
    }
  }
  repairTerms(meta);
}

function repairTerms(meta: Record<string, unknown>): void {
  if (meta.terms === undefined) {
    meta.terms = {};
    warnTermsRepair("meta.terms가 없어 빈 용어 설정으로 정리하고 로드했습니다.");
    return;
  }
  if (!isRecord(meta.terms)) {
    meta.terms = {};
    warnTermsRepair("meta.terms가 객체가 아니어서 빈 용어 설정으로 정리하고 로드했습니다.");
    return;
  }
  const terms = meta.terms;
  let removed = 0;
  for (const key of TERM_KEYS) {
    if (terms[key] === undefined || typeof terms[key] === "string") continue;
    delete terms[key];
    removed += 1;
  }
  if (removed > 0) warnTermsRepair(`문자열이 아닌 용어 필드 ${removed}개를 삭제하고 로드했습니다.`);
}

function warnTermsRepair(message: string): void {
  if (typeof console === "undefined") return;
  console.warn(`[project] ${message}`);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

export function validateAssets(value: unknown): void {
  const assets = requireRecord("assets", value);
  const sprites = requireRecord("assets.sprites", assets.sprites);
  for (const [id, sprite] of Object.entries(sprites)) {
    const record = requireRecord(`assets.sprites.${id}`, sprite);
    requireString(`${id}.id`, record.id);
    validateAssetRef(`${id}.image`, record.image);
    requireNumber(`${id}.frames`, record.frames);
    requireNumber(`${id}.frameWidth`, record.frameWidth);
    requireNumber(`${id}.frameHeight`, record.frameHeight);
    if (record.anchor !== undefined) {
      const anchor = requireRecord(`${id}.anchor`, record.anchor);
      const x = requireNumber(`${id}.anchor.x`, anchor.x);
      const y = requireNumber(`${id}.anchor.y`, anchor.y);
      const width = record.frameWidth as number, height = record.frameHeight as number;
      assert(width > 0 && height > 0 && x >= 0 && x <= width && y >= 0 && y <= height,
        `${id}.anchor must lie within its positive frame dimensions`);
    }
  }
  const uploaded = requireRecord("assets.uploaded", assets.uploaded);
  for (const [id, value] of Object.entries(uploaded)) {
    if (!isRecord(value) || !isRecord(value.meta) || value.meta.walkFrameMs === undefined) continue;
    const cadence = requireNumber(`${id}.meta.walkFrameMs`, value.meta.walkFrameMs);
    assert(value.kind === 'charset' && Number.isFinite(cadence) && cadence >= 50 && cadence <= 1000,
      `${id}.meta.walkFrameMs requires a charset cadence of 50..1000ms`);
  }
}

export function validateResourceProfiles(value: unknown): void {
  for (const profile of requireArray("resourceProfiles", value)) {
    const record = requireRecord("resourceProfile", profile);
    const kind = requireString("resourceProfile.kind", record.kind);
    assert(resourceKinds.has(kind), `resourceProfile.kind가 잘못되었습니다: ${kind}`);
    requireString("resourceProfile.name", record.name);
  }
}

export function validateTileset(id: string, value: unknown): void {
  const tileset = requireRecord(`tileset ${id}`, value);
  if (tileset.referenceDocuments !== undefined) validateTilesetReferences(tileset.referenceDocuments);
  if (Array.isArray(tileset.structureKits)) for (const kit of tileset.structureKits) {
    if (kit && typeof kit === 'object' && 'referenceDocuments' in kit && kit.referenceDocuments !== undefined) validateTilesetReferences(kit.referenceDocuments);
  }
  if (tileset.referenceSourceTilesetId !== undefined) {
    const source = requireString(`tileset ${id}.referenceSourceTilesetId`, tileset.referenceSourceTilesetId);
    assert(source.length > 0 && source !== id, "참고문서 원본은 다른 타일셋이어야 합니다.");
    assert(!tileset.referenceDocuments || (tileset.referenceDocuments as unknown[]).length === 0, "공유 문서와 자체 문서를 동시에 저장할 수 없습니다.");
  }
  if (tileset.family !== undefined) {
    assert(requireString(`tileset ${id}.family`, tileset.family).length > 0, `tileset ${id}: family 는 빈 문자열일 수 없습니다.`);
  }
  if (tileset.look !== undefined) {
    const look = requireRecord(`tileset ${id}.look`, tileset.look);
    assert(requireString(`tileset ${id}.look.textureKey`, look.textureKey).length > 0, `tileset ${id}: look.textureKey 는 빈 문자열일 수 없습니다.`);
    for (const part of ["surface", "trees", "woods", "houses", "plaza", "stand", "meadow", "grain", "standKey", "water", "waterKey", "cliff", "dungeon"]) if (look[part] !== undefined) requireString(`tileset ${id}.look.${part}`, look[part]);
  }
  requireString(`tileset ${id}.id`, tileset.id);
  requireString(`tileset ${id}.name`, tileset.name);
  validateAssetRef(`tileset ${id}.image`, tileset.image);
  if (tileset.kind !== undefined) {
    const kind = requireString(`tileset ${id}.kind`, tileset.kind);
    assert(kind === "rpg2k" || kind === "custom", `tileset ${id}: kind must be rpg2k or custom`);
  }
  const count = requireNumber(`tileset ${id}.count`, tileset.count);
  requireNumber(`tileset ${id}.tileSize`, tileset.tileSize);
  requireNumber(`tileset ${id}.tilesPerRow`, tileset.tilesPerRow);
  assert(
    requireArray(`tileset ${id}.passability`, tileset.passability).length === count,
    `tileset ${id}: passability 길이 불일치.`
  );
  assert(
    requireArray(`tileset ${id}.priority`, tileset.priority).length === count,
    `tileset ${id}: priority 길이 불일치.`
  );
  assert(
    requireArray(`tileset ${id}.terrain`, tileset.terrain).length === count,
    `tileset ${id}: terrain 길이 불일치.`
  );
  if (tileset.tileMeta !== undefined) {
    assert(
      requireArray(`tileset ${id}.tileMeta`, tileset.tileMeta).length === count,
      `tileset ${id}: tileMeta 길이 불일치.`
    );
    for (const [index, meta] of requireArray(`tileset ${id}.tileMeta`, tileset.tileMeta).entries()) {
      if (meta === undefined || meta === null) continue;
      const record = requireRecord(`tileset ${id}.tileMeta[${index}]`, meta);
      if (record.confidence !== undefined) {
        if (typeof record.confidence === "number") {
          const confidence = requireNumber(`tileset ${id}.tileMeta[${index}].confidence`, record.confidence);
          assert(confidence >= 0 && confidence <= 1, `tileset ${id}: tileMeta[${index}] confidence must be 0~1`);
        } else {
          const confidence = requireString(`tileset ${id}.tileMeta[${index}].confidence`, record.confidence);
          assert(
            confidence === "high" || confidence === "medium" || confidence === "low",
            `tileset ${id}: tileMeta[${index}] confidence invalid`
          );
        }
      }
      if (record.origin !== undefined) {
        const origin = requireString(`tileset ${id}.tileMeta[${index}].origin`, record.origin);
        assert(origin === "user" || origin === "ai", `tileset ${id}: tileMeta[${index}] origin invalid`);
      }
      if (record.locked !== undefined) requireBoolean(`tileset ${id}.tileMeta[${index}].locked`, record.locked);
    }
  }
  if (tileset.transparentColor !== undefined) {
    requireString(`tileset ${id}.transparentColor`, tileset.transparentColor);
  }
  if (tileset.tileGrafts !== undefined) {
    for (const [index, graft] of requireArray(`tileset ${id}.tileGrafts`, tileset.tileGrafts).entries()) {
      const record = requireRecord(`tileset ${id}.tileGrafts[${index}]`, graft);
      const targetTile = requireNumber(`tileset ${id}.tileGrafts[${index}].targetTile`, record.targetTile);
      assert(targetTile >= 0, `tileset ${id}: tileGrafts[${index}] targetTile must be >= 0`);
      // count 확장 규칙 일관성: 확장 모드는 addTileGraft 가 count 를 먼저 늘려 저장하므로
      // 로드 시 targetTile 은 항상 count 범위 안이어야 한다.
      assert(targetTile < count, `tileset ${id}: tileGrafts[${index}] targetTile out of range (count 확장 누락)`);
      const sourceTile = requireNumber(`tileset ${id}.tileGrafts[${index}].sourceTile`, record.sourceTile);
      assert(sourceTile >= 0, `tileset ${id}: tileGrafts[${index}] sourceTile must be >= 0`);
      const sourceChipset = requireString(`tileset ${id}.tileGrafts[${index}].sourceChipset`, record.sourceChipset);
      assert(sourceChipset.length > 0, `tileset ${id}: tileGrafts[${index}] sourceChipset must not be empty`);
    }
  }
  if (tileset.grammarProfile !== undefined) {
    requireString(`tileset ${id}.grammarProfile`, tileset.grammarProfile);
  }
  if (tileset.ledgeDirections !== undefined) {
    const ledges = requireRecord(`tileset ${id}.ledgeDirections`, tileset.ledgeDirections);
    for (const [tile, dir] of Object.entries(ledges)) {
      const index = Number(tile);
      assert(Number.isInteger(index) && index >= 0 && index < count, `tileset ${id}: ledgeDirections 타일 ${tile} 범위 밖`);
      assert(dir === "up" || dir === "down" || dir === "left" || dir === "right", `tileset ${id}: ledgeDirections[${tile}] 방향 오류`);
    }
  }
  if (tileset.slideTiles !== undefined) {
    const slides = requireRecord(`tileset ${id}.slideTiles`, tileset.slideTiles);
    for (const [tile, rule] of Object.entries(slides)) {
      const index = Number(tile);
      assert(Number.isInteger(index) && index >= 0 && index < count, `tileset ${id}: slideTiles 타일 ${tile} 범위 밖`);
      assert(["up", "down", "left", "right", "ice", "stop"].includes(rule as string), `tileset ${id}: slideTiles[${tile}] 규칙 오류`);
    }
  }
  if (tileset.collisionShapes !== undefined) {
    const shapes = requireRecord(`tileset ${id}.collisionShapes`, tileset.collisionShapes);
    const validShapes = new Set([
      "none", "full", "bottomHalf", "topHalf", "leftHalf", "rightHalf",
      "wallBase", "pillar", "slopeNE", "slopeNW", "slopeSE", "slopeSW",
      "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10", "q11", "q12", "q13", "q14", "q15",
    ]);
    for (const [tile, shape] of Object.entries(shapes)) {
      const index = Number(tile);
      assert(Number.isInteger(index) && index >= 0 && index < count, `tileset ${id}: collisionShapes 타일 ${tile} 범위 밖`);
      assert(typeof shape === "string" && validShapes.has(shape), `tileset ${id}: collisionShapes[${tile}] 형상 오류`);
    }
  }
  if (tileset.counterTiles !== undefined) {
    // 위 한계는 걸지 않는다 — 공방 칸을 떼었다 붙이는 동안 count 가 잠시 줄 수 있고, 범위 밖 번호는 그냥 안 맞을 뿐이다.
    for (const tile of requireArray(`tileset ${id}.counterTiles`, tileset.counterTiles)) {
      assert(Number.isInteger(tile) && (tile as number) >= 0, `tileset ${id}: counterTiles 타일 ${String(tile)} 오류`);
    }
  }
  if (tileset.suppressedHarnessGroupIds !== undefined) {
    for (const groupId of requireArray(`tileset ${id}.suppressedHarnessGroupIds`, tileset.suppressedHarnessGroupIds)) {
      requireString(`tileset ${id}.suppressedHarnessGroupIds[]`, groupId);
    }
  }
  if (tileset.tileGroups !== undefined) {
    for (const [index, group] of requireArray(`tileset ${id}.tileGroups`, tileset.tileGroups).entries()) {
      const record = requireRecord(`tileset ${id}.tileGroups[${index}]`, group);
      requireString(`tileset ${id}.tileGroups[${index}].id`, record.id);
      requireString(`tileset ${id}.tileGroups[${index}].name`, record.name);
      requireString(`tileset ${id}.tileGroups[${index}].role`, record.role);
      requireString(`tileset ${id}.tileGroups[${index}].defaultLayer`, record.defaultLayer);
      requireString(`tileset ${id}.tileGroups[${index}].description`, record.description);
      requireString(`tileset ${id}.tileGroups[${index}].placementRules`, record.placementRules);
      if (record.origin !== undefined) {
        const origin = requireString(`tileset ${id}.tileGroups[${index}].origin`, record.origin);
        assert(origin === "user" || origin === "ai", `tileset ${id}: tileGroups[${index}] origin invalid`);
      }
      if (record.layerHome !== undefined) {
        const layerHome = requireString(`tileset ${id}.tileGroups[${index}].layerHome`, record.layerHome);
        assert(
          layerHome === "lower" || layerHome === "upper" || layerHome === "perCell",
          `tileset ${id}: tileGroups[${index}] layerHome invalid`
        );
      }
      if (record.confidence !== undefined) {
        const confidence = requireString(`tileset ${id}.tileGroups[${index}].confidence`, record.confidence);
        assert(
          confidence === "high" || confidence === "medium" || confidence === "low",
          `tileset ${id}: tileGroups[${index}] confidence invalid`
        );
      }
      if (record.sourceRect !== undefined) {
        const sourceRect = requireRecord(`tileset ${id}.tileGroups[${index}].sourceRect`, record.sourceRect);
        requireNumber(`tileset ${id}.tileGroups[${index}].sourceRect.x`, sourceRect.x);
        requireNumber(`tileset ${id}.tileGroups[${index}].sourceRect.y`, sourceRect.y);
        requireNumber(`tileset ${id}.tileGroups[${index}].sourceRect.width`, sourceRect.width);
        requireNumber(`tileset ${id}.tileGroups[${index}].sourceRect.height`, sourceRect.height);
      }
      if (record.previewMap !== undefined) {
        const previewMap = requireRecord(`tileset ${id}.tileGroups[${index}].previewMap`, record.previewMap);
        const width = requireNumber(`tileset ${id}.tileGroups[${index}].previewMap.width`, previewMap.width);
        const height = requireNumber(`tileset ${id}.tileGroups[${index}].previewMap.height`, previewMap.height);
        const expected = width * height;
        assert(
          requireArray(`tileset ${id}.tileGroups[${index}].previewMap.lowerTiles`, previewMap.lowerTiles).length === expected,
          `tileset ${id}: tileGroups[${index}] previewMap.lowerTiles length mismatch`
        );
        assert(
          requireArray(`tileset ${id}.tileGroups[${index}].previewMap.upperTiles`, previewMap.upperTiles).length === expected,
          `tileset ${id}: tileGroups[${index}] previewMap.upperTiles length mismatch`
        );
      }
      if (record.patternGrammar !== undefined) {
        const grammar = requireRecord(`tileset ${id}.tileGroups[${index}].patternGrammar`, record.patternGrammar);
        const kind = requireString(`tileset ${id}.tileGroups[${index}].patternGrammar.kind`, grammar.kind);
        assert(
          [
            "animated_terrain",
            "autotile_3x3",
            "event_required_object",
            "horizontal_expandable",
            "nine_slice_expandable",
            "overlay_detail",
            "repeatable_block",
            "single",
            "source_rect",
            "vertical_expandable",
          ].includes(kind),
          `tileset ${id}: tileGroups[${index}] patternGrammar.kind invalid`
        );
        if (grammar.axis !== undefined) {
          const axis = requireString(`tileset ${id}.tileGroups[${index}].patternGrammar.axis`, grammar.axis);
          assert(axis === "horizontal" || axis === "vertical" || axis === "both", `tileset ${id}: tileGroups[${index}] patternGrammar.axis invalid`);
        }
        if (grammar.minWidth !== undefined) requireNumber(`tileset ${id}.tileGroups[${index}].patternGrammar.minWidth`, grammar.minWidth);
        if (grammar.minHeight !== undefined) requireNumber(`tileset ${id}.tileGroups[${index}].patternGrammar.minHeight`, grammar.minHeight);
        if (grammar.blockWidth !== undefined) requireNumber(`tileset ${id}.tileGroups[${index}].patternGrammar.blockWidth`, grammar.blockWidth);
        if (grammar.blockHeight !== undefined) requireNumber(`tileset ${id}.tileGroups[${index}].patternGrammar.blockHeight`, grammar.blockHeight);
        const repeat = requireString(`tileset ${id}.tileGroups[${index}].patternGrammar.repeat`, grammar.repeat);
        assert(repeat === "body" || repeat === "center" || repeat === "source_order", `tileset ${id}: tileGroups[${index}] patternGrammar.repeat invalid`);
        assert(typeof grammar.preserveCaps === "boolean", `tileset ${id}: tileGroups[${index}] patternGrammar.preserveCaps invalid`);
        for (const [partIndex, part] of requireArray(`tileset ${id}.tileGroups[${index}].patternGrammar.parts`, grammar.parts).entries()) {
          const partRecord = requireRecord(`tileset ${id}.tileGroups[${index}].patternGrammar.parts[${partIndex}]`, part);
          requireString(`tileset ${id}.tileGroups[${index}].patternGrammar.parts[${partIndex}].role`, partRecord.role);
          for (const tileId of requireArray(`tileset ${id}.tileGroups[${index}].patternGrammar.parts[${partIndex}].tileIds`, partRecord.tileIds)) {
            requireNumber(`tileset ${id}.tileGroups[${index}].patternGrammar.parts[${partIndex}].tileIds[]`, tileId);
          }
        }
      }
      for (const tileId of requireArray(`tileset ${id}.tileGroups[${index}].tileIds`, record.tileIds)) {
        const tileNumber = requireNumber(`tileset ${id}.tileGroups[${index}].tileIds[]`, tileId);
        assert(tileNumber >= 0 && tileNumber < count, `tileset ${id}: tileGroups[${index}] tileId out of range`);
      }
      validateTileGroupKnowledgeFields(`tileset ${id}.tileGroups[${index}]`, record, count);
    }
  }
  if (tileset.palettePresets !== undefined) {
    for (const [index, preset] of requireArray(`tileset ${id}.palettePresets`, tileset.palettePresets).entries()) {
      const record = requireRecord(`tileset ${id}.palettePresets[${index}]`, preset);
      requireString(`tileset ${id}.palettePresets[${index}].id`, record.id);
      requireString(`tileset ${id}.palettePresets[${index}].name`, record.name);
      const origin = requireString(`tileset ${id}.palettePresets[${index}].origin`, record.origin);
      assert(origin === "user" || origin === "ai", `tileset ${id}: palettePresets[${index}] origin invalid`);
      if (record.locked !== undefined) requireBoolean(`tileset ${id}.palettePresets[${index}].locked`, record.locked);
      for (const [slotIndex, slot] of requireArray(`tileset ${id}.palettePresets[${index}].slots`, record.slots).entries()) {
        const slotRecord = requireRecord(`tileset ${id}.palettePresets[${index}].slots[${slotIndex}]`, slot);
        const role = requireString(`tileset ${id}.palettePresets[${index}].slots[${slotIndex}].role`, slotRecord.role);
        assert(isPaletteSlotRole(role), `tileset ${id}: palettePresets[${index}].slots[${slotIndex}] role invalid`);
        for (const tileId of requireArray(`tileset ${id}.palettePresets[${index}].slots[${slotIndex}].tileIds`, slotRecord.tileIds)) {
          const tileNumber = requireNumber(`tileset ${id}.palettePresets[${index}].slots[${slotIndex}].tileIds[]`, tileId);
          assert(tileNumber >= 0 && tileNumber < count, `tileset ${id}: palettePresets[${index}] tileId out of range`);
        }
        if (slotRecord.weight !== undefined) {
          const weight = requireNumber(`tileset ${id}.palettePresets[${index}].slots[${slotIndex}].weight`, slotRecord.weight);
          assert(weight > 0, `tileset ${id}: palettePresets[${index}].slots[${slotIndex}] weight must be > 0`);
        }
      }
    }
  }
  if (tileset.autotileGroups !== undefined) {
    for (const [index, group] of requireArray(`tileset ${id}.autotileGroups`, tileset.autotileGroups).entries()) {
      const record = requireRecord(`tileset ${id}.autotileGroups[${index}]`, group);
      requireString(`tileset ${id}.autotileGroups[${index}].id`, record.id);
      requireString(`tileset ${id}.autotileGroups[${index}].name`, record.name);
      if (record.neighborhood !== undefined) {
        const neighborhood = requireNumber(`tileset ${id}.autotileGroups[${index}].neighborhood`, record.neighborhood);
        assert(neighborhood === 4 || neighborhood === 8, `tileset ${id}: autotileGroups[${index}] neighborhood invalid`);
      }
      for (const tileId of requireArray(`tileset ${id}.autotileGroups[${index}].memberTileIds`, record.memberTileIds)) {
        requireNumber(`tileset ${id}.autotileGroups[${index}].memberTileIds[]`, tileId);
      }
      if (record.connectTileIds !== undefined) {
        for (const tileId of requireArray(`tileset ${id}.autotileGroups[${index}].connectTileIds`, record.connectTileIds)) {
          requireNumber(`tileset ${id}.autotileGroups[${index}].connectTileIds[]`, tileId);
        }
      }
      if (record.triggerTileIds !== undefined) {
        for (const tileId of requireArray(`tileset ${id}.autotileGroups[${index}].triggerTileIds`, record.triggerTileIds)) {
          requireNumber(`tileset ${id}.autotileGroups[${index}].triggerTileIds[]`, tileId);
        }
      }
      if (record.layer !== undefined) {
        assert(
          record.layer === "lower" || record.layer === "lowerOverlay" || record.layer === "upper",
          `tileset ${id}: autotileGroups[${index}] layer invalid`,
        );
      }
      if (record.outsideConnects !== undefined) {
        assert(typeof record.outsideConnects === "boolean", `tileset ${id}: autotileGroups[${index}] outsideConnects invalid`);
      }
      const variantMap = requireRecord(`tileset ${id}.autotileGroups[${index}].variantMap`, record.variantMap);
      for (const [mask, variant] of Object.entries(variantMap)) {
        requireNumber(`tileset ${id}.autotileGroups[${index}].variantMap[${mask}]`, variant);
      }
      if (record.edgeConnects !== undefined) requireBoolean(`tileset ${id}.autotileGroups[${index}].edgeConnects`, record.edgeConnects);
      if (record.phaseVariants !== undefined) {
        const phase = requireRecord(`tileset ${id}.autotileGroups[${index}].phaseVariants`, record.phaseVariants);
        requireNumber(`tileset ${id}.autotileGroups[${index}].phaseVariants.w`, phase.w);
        requireNumber(`tileset ${id}.autotileGroups[${index}].phaseVariants.h`, phase.h);
        for (const [p, table] of requireArray(`tileset ${id}.autotileGroups[${index}].phaseVariants.maps`, phase.maps).entries()) {
          for (const [mask, tileId] of Object.entries(requireRecord(`tileset ${id}.autotileGroups[${index}].phaseVariants.maps[${p}]`, table))) {
            requireNumber(`tileset ${id}.autotileGroups[${index}].phaseVariants.maps[${p}][${mask}]`, tileId);
          }
        }
      }
      if (record.composer !== undefined) {
        const at = `tileset ${id}.autotileGroups[${index}].composer`;
        const cp = requireRecord(at, record.composer);
        requireString(`${at}.kind`, cp.kind);
        for (const layer of requireArray(`${at}.layers`, cp.layers)) requireNumber(`${at}.layers[]`, layer);
        // overhangOnGroups 는 사람이 읽는 이름일 뿐(엔진은 overhangOnTiles 만 본다) — 공방 지형 팩은 빼고 보낸다.
        if (cp.overhangOnGroups !== undefined) {
          for (const name of requireArray(`${at}.overhangOnGroups`, cp.overhangOnGroups)) requireString(`${at}.overhangOnGroups[]`, name);
        }
        if (cp.overhangOnTiles !== undefined) {
          for (const t of requireArray(`${at}.overhangOnTiles`, cp.overhangOnTiles)) requireNumber(`${at}.overhangOnTiles[]`, t);
        }
        if (cp.ground !== undefined) {
          const gr = requireRecord(`${at}.ground`, cp.ground);
          for (const t of requireArray(`${at}.ground.floorTiles`, gr.floorTiles)) requireNumber(`${at}.ground.floorTiles[]`, t);
          for (const t of requireArray(`${at}.ground.apronTiles`, gr.apronTiles)) requireNumber(`${at}.ground.apronTiles[]`, t);
          for (const t of requireArray(`${at}.ground.apronBases`, gr.apronBases)) requireNumber(`${at}.ground.apronBases[]`, t);
          requireNumber(`${at}.ground.apronLayer`, gr.apronLayer);
        }
        for (const [n, sprite] of requireArray(`${at}.sprites`, cp.sprites).entries()) {
          const sp = requireRecord(`${at}.sprites[${n}]`, sprite);
          requireNumber(`${at}.sprites[${n}].w`, sp.w);
          requireNumber(`${at}.sprites[${n}].h`, sp.h);
          for (const tileId of requireArray(`${at}.sprites[${n}].tiles`, sp.tiles)) requireNumber(`${at}.sprites[${n}].tiles[]`, tileId);
          for (const c of requireArray(`${at}.sprites[${n}].cover`, sp.cover)) requireNumber(`${at}.sprites[${n}].cover[]`, c);
        }
      }
      if (record.interiorVariants !== undefined) {
        for (const [depth, tier] of requireArray(`tileset ${id}.autotileGroups[${index}].interiorVariants`, record.interiorVariants).entries()) {
          for (const tileId of requireArray(`tileset ${id}.autotileGroups[${index}].interiorVariants[${depth}]`, tier)) {
            requireNumber(`tileset ${id}.autotileGroups[${index}].interiorVariants[${depth}][]`, tileId);
          }
        }
      }
      if (record.interiorMode !== undefined && record.interiorMode !== "grid" && record.interiorMode !== "hash") {
        throw new Error(`tileset ${id}.autotileGroups[${index}].interiorMode must be "grid" or "hash"`);
      }
    }
  }
  if (tileset.interiorRoomKinds !== undefined) {
    for (const [index, kind] of requireArray(`tileset ${id}.interiorRoomKinds`, tileset.interiorRoomKinds).entries()) {
      const record = requireRecord(`tileset ${id}.interiorRoomKinds[${index}]`, kind);
      requireString(`tileset ${id}.interiorRoomKinds[${index}].id`, record.id);
      requireString(`tileset ${id}.interiorRoomKinds[${index}].label`, record.label);
      for (const role of requireArray(`tileset ${id}.interiorRoomKinds[${index}].requiredRoles`, record.requiredRoles)) {
        requireString(`tileset ${id}.interiorRoomKinds[${index}].requiredRoles[]`, role);
      }
      if (record.suggestedModifiers !== undefined) {
        for (const modifier of requireArray(
          `tileset ${id}.interiorRoomKinds[${index}].suggestedModifiers`,
          record.suggestedModifiers,
        )) {
          requireString(`tileset ${id}.interiorRoomKinds[${index}].suggestedModifiers[]`, modifier);
        }
      }
      if (record.walkway !== undefined) {
        requireBoolean(`tileset ${id}.interiorRoomKinds[${index}].walkway`, record.walkway);
      }
    }
  }
  if (tileset.scratchConceptBundles !== undefined) {
    for (const [index, bundle] of requireArray(`tileset ${id}.scratchConceptBundles`, tileset.scratchConceptBundles).entries()) {
      const record = requireRecord(`tileset ${id}.scratchConceptBundles[${index}]`, bundle);
      requireString(`tileset ${id}.scratchConceptBundles[${index}].id`, record.id);
      requireString(`tileset ${id}.scratchConceptBundles[${index}].label`, record.label);
      for (const [facilityIndex, facility] of requireArray(
        `tileset ${id}.scratchConceptBundles[${index}].facilities`,
        record.facilities,
      ).entries()) {
        const entry = requireRecord(`tileset ${id}.scratchConceptBundles[${index}].facilities[${facilityIndex}]`, facility);
        requireString(`tileset ${id}.scratchConceptBundles[${index}].facilities[${facilityIndex}].id`, entry.id);
        requireString(`tileset ${id}.scratchConceptBundles[${index}].facilities[${facilityIndex}].label`, entry.label);
        if (entry.wall !== undefined) {
          const wall = requireString(`tileset ${id}.scratchConceptBundles[${index}].facilities[${facilityIndex}].wall`, entry.wall);
          assert(isConceptWallMaterial(wall), `tileset ${id}.scratchConceptBundles[${index}].facilities[${facilityIndex}].wall unknown wall: ${wall}`);
        }
        for (const placeId of requireArray(
          `tileset ${id}.scratchConceptBundles[${index}].facilities[${facilityIndex}].placeIds`,
          entry.placeIds,
        )) {
          requireString(`tileset ${id}.scratchConceptBundles[${index}].facilities[${facilityIndex}].placeIds[]`, placeId);
        }
      }
      for (const [placeIndex, place] of requireArray(
        `tileset ${id}.scratchConceptBundles[${index}].places`,
        record.places,
      ).entries()) {
        const entry = requireRecord(`tileset ${id}.scratchConceptBundles[${index}].places[${placeIndex}]`, place);
        const placePath = `tileset ${id}.scratchConceptBundles[${index}].places[${placeIndex}]`;
        requireString(`${placePath}.id`, entry.id);
        requireString(`${placePath}.label`, entry.label);
        if (entry.role !== undefined) {
          const role = requireString(`${placePath}.role`, entry.role);
          assert(isConceptPlaceRole(role), `${placePath}.role unknown role: ${role}`);
        }
        if (entry.shape !== undefined) assert(isInteriorRoomShape(entry.shape), `${placePath}.shape unknown shape`);
        if (entry.size !== undefined) {
          const size = requireString(`${placePath}.size`, entry.size);
          assert(isConceptPlaceSize(size), `${placePath}.size unknown size: ${size}`);
        }
        if (entry.count !== undefined) {
          assert(
            typeof entry.count === "number" && Number.isInteger(entry.count) && entry.count >= 1 && entry.count <= CONCEPT_PLACE_COUNT_MAX,
            `${placePath}.count must be an integer 1..${CONCEPT_PLACE_COUNT_MAX}`,
          );
        }
        if (entry.floor !== undefined) {
          const floor = requireString(`${placePath}.floor`, entry.floor);
          assert(isConceptFloorMaterial(floor), `${placePath}.floor unknown floor: ${floor}`);
        }
        if (entry.level !== undefined) {
          const level = requireNumber(`${placePath}.level`, entry.level);
          assert(isConceptPlaceLevel(level), `${placePath}.level must be an integer 1..${CONCEPT_PLACE_LEVEL_MAX}`);
        }
      }
      for (const [thingIndex, thing] of requireArray(
        `tileset ${id}.scratchConceptBundles[${index}].things`,
        record.things,
      ).entries()) {
        const entry = requireRecord(`tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}]`, thing);
        requireString(`tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].id`, entry.id);
        requireString(`tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].label`, entry.label);
        requireString(`tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].objectId`, entry.objectId);
        for (const placeId of requireArray(
          `tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].placeIds`,
          entry.placeIds,
        )) {
          requireString(`tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].placeIds[]`, placeId);
        }
        for (const chip of requireArray(
          `tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].chips`,
          entry.chips,
        )) {
          const chipPath = `tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].chips[]`;
          const chipId = requireString(chipPath, chip);
          const validated = validateConceptChipId(chipId);
          assert(validated.ok, validated.ok ? chipPath : `${chipPath} ${validated.error}`);
        }
        if (entry.required !== undefined) {
          requireBoolean(`tileset ${id}.scratchConceptBundles[${index}].things[${thingIndex}].required`, entry.required);
        }
      }
    }
  }
  if (tileset.animationStrips !== undefined) {
    for (const [index, strip] of requireArray(`tileset ${id}.animationStrips`, tileset.animationStrips).entries()) {
      const record = requireRecord(`tileset ${id}.animationStrips[${index}]`, strip);
      const baseTile = requireNumber(`tileset ${id}.animationStrips[${index}].baseTile`, record.baseTile);
      assert(baseTile >= 0 && baseTile < count, `tileset ${id}: animationStrips[${index}] baseTile out of range`);
      const frames = requireNumber(`tileset ${id}.animationStrips[${index}].frames`, record.frames);
      assert(frames >= 1, `tileset ${id}: animationStrips[${index}] frames must be >= 1`);
      if (record.tailTile !== undefined) {
        const tailTile = requireNumber(`tileset ${id}.animationStrips[${index}].tailTile`, record.tailTile);
        assert(Number.isInteger(tailTile) && tailTile >= 0 && tailTile + Math.max(0, frames - 2) < count, `tileset ${id}: animationStrips[${index}] tailTile must be an integer in range`);
      }
      const fps = requireNumber(`tileset ${id}.animationStrips[${index}].fps`, record.fps);
      assert(fps > 0, `tileset ${id}: animationStrips[${index}] fps must be > 0`);
    }
  }
}

export function validateSwitches(value: unknown): void {
  for (const [index, entry] of requireArray("switches", value).entries()) {
    const record = requireRecord(`switches[${index}]`, entry);
    requireString(`switches[${index}].id`, record.id);
    requireString(`switches[${index}].name`, record.name);
  }
}

export function validateVariables(value: unknown): void {
  for (const [index, entry] of requireArray("variables", value).entries()) {
    const record = requireRecord(`variables[${index}]`, entry);
    requireString(`variables[${index}].id`, record.id);
    requireString(`variables[${index}].name`, record.name);
  }
}
