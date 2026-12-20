// player/fieldCommand/fieldCommandOrdinaryKit.ts
// 에디터 기본 캐릭터(136종)·일반 몬스터(111종)·기본 스킬을 커스텀 저작 없이 그대로 투입해도
// 인배틀 정면 배틀러(pixelEnemySheet)가 아닌 **정규 필드용 4방향 걷기 칩셋(Monster1~6 · Undead1~2 · UndeadBoss1 3×3 · DawningSkybirds · Animal · fieldFoeSprite 파생 걷기 칩)** 으로
// 크로노 트리거급 현장 커맨드 전투가 작동하도록 보장하는 어댑터.

import Phaser from "phaser";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { resolveCharsetSheetCoords, type CharsetSheetGrid } from "@/assets/charsetFrameCrop";
import {
  CHARSET_FRAME_COUNT,
  CHARSET_FRAME_HEIGHT,
  CHARSET_FRAME_WIDTH,
  CHARSET_SHEET_COLUMNS,
  decodeCharsetFrameIndex,
} from "@/assets/easyrpgRtp";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import {
  findGiantBossCharsetAsset,
  GIANT_BOSS_CELL_HEIGHT,
  GIANT_BOSS_CELL_WIDTH,
  GIANT_BOSS_CHARSET_ASSETS,
  isGiantBossCharsetTextureKey,
} from "@/assets/giantBossCharsets";
import { monsterBattleMotion } from "@/assets/pixelEnemySheets";
import { applyAutoTransparencyKey } from "@/assets/transparentColorKey";
import { ensureDerivedFieldFoe } from "@/player/fieldFoeSprite";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { resolveNativeEnemyFieldCell } from "@/project/enemyFieldCharset";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import type { ActorRecord, EnemyRecord, FieldSkillElement, FieldSkillProfile, Project, SkillRecord } from "@/project/types";

export type EnemyFieldCharsetTier = "event-charset" | "giant-boss" | "native-charset" | "derived-field";

export interface EnemyFieldCharsetBinding {
  readonly textureKey: string;
  readonly characterIndex: number;
  readonly label: string;
  readonly tier: EnemyFieldCharsetTier;
  /** 48×48px 3×3 거대 보스 네이티브 1:1 도트 걷기 시트 여부 (`UndeadBoss1`). */
  readonly giantTileScale?: boolean;
  /** 파생 걷기 칩(`fieldFoeSprite`)의 정밀 배수(gain). */
  readonly derivedGain?: number;
  /** 같은 Monster1#0 슬라임 칩을 쓰는 아종(푸른·붉은·금속·암흑 점액) 색조 구분. */
  readonly baseTint?: number;
}

export type OrdinaryActorArchetype = "blade" | "shadow" | "brawler" | "archer" | "caster";

export function classifyActorArchetype(project: Project, actor: ActorRecord): OrdinaryActorArchetype {
  const cls = project.database.classes.find((c) => c.id === actor.classId);
  const hay = `${actor.id} ${actor.name} ${cls?.id ?? ""} ${cls?.name ?? ""}`.toLowerCase();
  if (/cleric|healer|mage|wizard|witch|druid|chrono|bard|sorcer|priest|성직|사제|마도|마법|마녀|드루이드|시공|음유|현자|무녀/.test(hay)) {
    return "caster";
  }
  if (/ranger|archer|gunner|sniper|궁수|사수|명사수|총사/.test(hay)) {
    return "archer";
  }
  if (/ninja|scout|rogue|thief|assassin|닌자|정찰|도적|암살|첩보/.test(hay)) {
    return "shadow";
  }
  if (/monk|guardian|brawler|tank|shield|무도|격투|수호|방패|권사/.test(hay)) {
    return "brawler";
  }
  const curves = actor.parameterCurves ?? cls?.parameterCurves;
  if ((curves?.mind?.[0] ?? 0) > (curves?.attack?.[0] ?? 0) + 6) {
    return "caster";
  }
  return "blade";
}

function derivedSourceTextureKey(resourceId: string): string {
  return `__fc_foe_src_${resourceId}`;
}

/**
 * 일반 에디터 몬스터(monsterResourceId / id / 이름) → 정규 4방향 필드용 걷기 칩셋 슬롯 매핑.
 * 전용 필드 칩이 없는 절지·연체류(박쥐·거미·전갈·말벌·게 등)만 `undefined` 를 반환해
 * OPRN 표준 필드 적 파생기(`ensureDerivedFieldFoe`, 32px 3×4 걷기 칩)로 넘긴다.
 */
interface NativeFieldCellSpec {
  readonly textureKey: string;
  readonly characterIndex: number;
  readonly label: string;
  readonly giantTileScale?: boolean;
  readonly baseTint?: number;
}

function resolveNativeFieldCell(record: EnemyRecord, isBossContext: boolean): NativeFieldCellSpec | undefined {
  const native = resolveNativeEnemyFieldCell(record, isBossContext);
  if (!native) return undefined;
  return {
    textureKey: native.textureKey,
    characterIndex: native.characterIndex,
    label: native.label,
    giantTileScale: native.giant3x3,
    baseTint: native.baseTint,
  };
}

function registerColorKeyedCharsetFromRaw(
  phaserScene: Phaser.Scene,
  rawKey: string,
  targetTextureKey: string,
  cellW: number,
  cellH: number,
  sheetGrid?: CharsetSheetGrid,
): void {
  if (phaserScene.textures.exists(targetTextureKey)) {
    if (phaserScene.textures.exists(rawKey)) phaserScene.textures.remove(rawKey);
    return;
  }
  if (!phaserScene.textures.exists(rawKey)) return;
  const src = phaserScene.textures.get(rawKey).getSourceImage() as (CanvasImageSource & { width?: number; height?: number }) | undefined;
  const w = src?.width ?? 0;
  const h = src?.height ?? 0;
  if (!src || w <= 0 || h <= 0 || typeof document === "undefined") return;
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return;
  ctx.drawImage(src, 0, 0);
  const imgData = ctx.getImageData(0, 0, w, h);
  // RM2000 Monster1~3·Actor1~4 시트의 청록(#208080)/마젠타 배경 키아웃 (알파 PNG 는 자동 보존)
  applyAutoTransparencyKey(imgData.data, w, h);
  ctx.putImageData(imgData, 0, 0);
  const tex = phaserScene.textures.addCanvas(targetTextureKey, canvas);
  if (!tex) return;
  tex.setFilter(Phaser.Textures.FilterMode.NEAREST);
  for (let frameIndex = 0; frameIndex < CHARSET_FRAME_COUNT; frameIndex += 1) {
    const coords = sheetGrid
      ? resolveCharsetSheetCoords(decodeCharsetFrameIndex(frameIndex), sheetGrid)
      : { column: frameIndex % CHARSET_SHEET_COLUMNS, row: Math.floor(frameIndex / CHARSET_SHEET_COLUMNS) };
    if ((coords.column + 1) * cellW <= w && (coords.row + 1) * cellH <= h) {
      tex.add(frameIndex, 0, coords.column * cellW, coords.row * cellH, cellW, cellH);
    }
  }
  phaserScene.textures.remove(rawKey);
}

/**
 * 파티 캐릭터칩 및 적 몬스터의 **필드용 4방향 걷기 칩셋(Monster1~6 · Undead1~2 · UndeadBoss1 · Animal · 파생 필드 칩)** 을
 * 전투 개시 직전에 누락 없이 색상키 제거 + NEAREST 필터로 Phaser 텍스처 매니저에 적재한다.
 */
export async function ensureOrdinaryBattleTexturesLoaded(
  scene: PlaySceneContext,
  project: Project,
  charsetResourceIds: readonly string[],
  enemyRecords: readonly EnemyRecord[],
): Promise<void> {
  const phaserScene = scene as unknown as Phaser.Scene;
  if (!phaserScene.textures || !phaserScene.load) return;

  const pendingCharsets: { rawKey: string; textureKey: string; url: string; cellW: number; cellH: number; sheetGrid?: CharsetSheetGrid }[] = [];
  const pendingDerivedSources: { srcKey: string; url: string }[] = [];
  const requestedCharsetIds = new Set<string>(charsetResourceIds.filter(Boolean));

  enemyRecords.forEach((enemy, idx) => {
    if (enemy.walkChip?.characterResourceId) {
      requestedCharsetIds.add(enemy.walkChip.characterResourceId);
      return;
    }
    const native = resolveNativeFieldCell(enemy, enemyRecords.length === 1 || idx === 0);
    if (native) {
      requestedCharsetIds.add(native.textureKey);
      return;
    }
    if (enemy.monsterResourceId) {
      const srcKey = derivedSourceTextureKey(enemy.monsterResourceId);
      if (!phaserScene.textures.exists(srcKey) && !phaserScene.textures.exists(enemy.monsterResourceId)) {
        const url = resolveAssetResourceUrl(enemy.monsterResourceId, { project });
        if (url && !pendingDerivedSources.some((p) => p.srcKey === srcKey)) {
          pendingDerivedSources.push({ srcKey, url });
        }
      }
    }
  });

  for (const rid of requestedCharsetIds) {
    const uploaded = project.assets?.uploaded?.[rid];
    if (uploaded?.kind === "charset") {
      if (!phaserScene.textures.exists(rid)) {
        const rawKey = `__fc_raw_${rid}`;
        pendingCharsets.push({ rawKey, textureKey: rid, url: uploadedAssetUrl(uploaded), cellW: CHARSET_FRAME_WIDTH, cellH: CHARSET_FRAME_HEIGHT });
      }
      continue;
    }
    const giant = findGiantBossCharsetAsset(rid) ?? GIANT_BOSS_CHARSET_ASSETS.find((a) => a.textureKey === rid);
    if (giant) {
      if (!phaserScene.textures.exists(giant.textureKey)) {
        const rawKey = `__fc_raw_${giant.textureKey}`;
        const url = giant.path.startsWith("/") ? giant.path : `/${giant.path}`;
        pendingCharsets.push({
          rawKey,
          textureKey: giant.textureKey,
          url,
          cellW: giant.cellWidth ?? GIANT_BOSS_CELL_WIDTH,
          cellH: giant.cellHeight ?? GIANT_BOSS_CELL_HEIGHT,
          ...(giant.sheetGrid ? { sheetGrid: giant.sheetGrid } : {}),
        });
      }
      continue;
    }
    const asset = findCharsetAsset(rid);
    if (!asset || phaserScene.textures.exists(asset.textureKey)) continue;
    const rawKey = `__fc_raw_${asset.textureKey}`;
    const url = asset.path.startsWith("/") ? asset.path : `/${asset.path}`;
    const cellMeta = asset as { readonly cellWidth?: number; readonly cellHeight?: number };
    pendingCharsets.push({
      rawKey,
      textureKey: asset.textureKey,
      url,
      cellW: cellMeta.cellWidth ?? CHARSET_FRAME_WIDTH,
      cellH: cellMeta.cellHeight ?? CHARSET_FRAME_HEIGHT,
    });
  }

  let queued = 0;
  for (const item of pendingCharsets) {
    if (!phaserScene.textures.exists(item.rawKey)) {
      phaserScene.load.image(item.rawKey, item.url);
      queued += 1;
    }
  }
  for (const item of pendingDerivedSources) {
    if (!phaserScene.textures.exists(item.srcKey)) {
      phaserScene.load.image(item.srcKey, item.url);
      queued += 1;
    }
  }

  if (queued > 0) {
    await new Promise<void>((res) => {
      const done = (): void => res();
      phaserScene.load.once("complete", done);
      phaserScene.load.once("loaderror", done);
      phaserScene.load.start();
    });
  }

  for (const item of pendingCharsets) {
    registerColorKeyedCharsetFromRaw(phaserScene, item.rawKey, item.textureKey, item.cellW, item.cellH, item.sheetGrid);
  }
}

/**
 * 적 개체 1명을 **정규 필드용 4방향 걷기 칩셋**(`Monster1~6`, `Undead1~2`, `UndeadBoss1 3×3`, `DawningSkybirds`, `Animal`,
 * 심볼 이벤트 자체 칩셋, 또는 `ensureDerivedFieldFoe` 32px 필드 걷기 칩)으로 해석한다.
 */
export function resolveEnemyFieldCharsetBinding(
  scene: PlaySceneContext,
  project: Project,
  record: EnemyRecord,
  options?: {
    readonly isBossContext?: boolean;
    readonly ownerCharset?: { readonly textureKey: string; readonly characterIndex: number };
    readonly fallbackUndeadTex?: string;
    readonly memberIndex?: number;
  },
): EnemyFieldCharsetBinding {
  const phaserScene = scene as unknown as Phaser.Scene;
  const phaserTextures = phaserScene.textures;

  // Priority 0: 맵 위에서 걸어 다니던 심볼 인카운트 이벤트가 자체 보유한 필드 걷기 칩셋 계승
  if (options?.ownerCharset && phaserTextures.exists(options.ownerCharset.textureKey)) {
    const texKey = options.ownerCharset.textureKey;
    return {
      textureKey: texKey,
      characterIndex: options.ownerCharset.characterIndex,
      label: record.name,
      tier: "event-charset",
      ...(isGiantBossCharsetTextureKey(texKey) ? { giantTileScale: true } : {}),
    };
  }

  // Priority 1: 적 DB 레코드에 명시된 walkChip (필드 걷기 칩)
  if (record.walkChip?.characterResourceId) {
    const giant = findGiantBossCharsetAsset(record.walkChip.characterResourceId);
    if (giant && phaserTextures.exists(giant.textureKey)) {
      return {
        textureKey: giant.textureKey,
        characterIndex: record.walkChip.characterIndex ?? 0,
        label: record.name,
        tier: "giant-boss",
        giantTileScale: true,
      };
    }
    const wcAsset = findCharsetAsset(record.walkChip.characterResourceId);
    const wcTex = wcAsset && phaserTextures.exists(wcAsset.textureKey)
      ? wcAsset.textureKey
      : phaserTextures.exists(record.walkChip.characterResourceId)
        ? record.walkChip.characterResourceId
        : undefined;
    if (wcTex) {
      return {
        textureKey: wcTex,
        characterIndex: record.walkChip.characterIndex ?? 0,
        label: record.name,
        tier: "native-charset",
      };
    }
  }

  // Priority 2: 정규 필드용 4방향 몬스터/언데드/거대보스/동물/조류 칩셋 (Monster1~6 · Undead1~2 · UndeadBoss1 · DawningSkybirds · Animal)
  const native = resolveNativeFieldCell(record, options?.isBossContext === true);
  if (native && phaserTextures.exists(native.textureKey)) {
    return {
      textureKey: native.textureKey,
      characterIndex: native.characterIndex,
      label: native.label,
      tier: native.giantTileScale ? "giant-boss" : "native-charset",
      ...(native.giantTileScale ? { giantTileScale: true } : {}),
      ...(native.baseTint !== undefined ? { baseTint: native.baseTint } : {}),
    };
  }

  // Priority 3: 전용 걷기 시트가 없는 절지·연체류(박쥐·거미·전갈·말벌·게 등) → OPRN 표준 필드 파생 걷기 칩(`fieldFoeSprite`, 32px 3×4 + 외곽선 + 그림자)
  if (record.monsterResourceId) {
    const srcKey = phaserTextures.exists(record.monsterResourceId)
      ? record.monsterResourceId
      : derivedSourceTextureKey(record.monsterResourceId);
    if (phaserTextures.exists(srcKey)) {
      const detail = options?.isBossContext && (record.stats?.maxHp ?? 0) >= 600 ? 2 : 1;
      const derived = ensureDerivedFieldFoe(phaserScene, srcKey, detail);
      if (derived && phaserTextures.exists(derived.key)) {
        return {
          textureKey: derived.key,
          characterIndex: 0,
          label: `${record.name} (필드 파생칩)`,
          tier: "derived-field",
          ...(derived.gain > 1 ? { derivedGain: derived.gain } : {}),
        };
      }
    }
  }

  // 최후 안전망: Monster1#0 슬라임 또는 Undead2 필드 걷기 칩
  const fallbackTex = phaserTextures.exists("tex_easyrpg_charset_monster1")
    ? "tex_easyrpg_charset_monster1"
    : (options?.fallbackUndeadTex ?? "tex_oprn_charset_undead2");
  void project;
  return {
    textureKey: fallbackTex,
    characterIndex: fallbackTex === "tex_easyrpg_charset_monster1" ? 0 : ((options?.memberIndex ?? 0) % 3) + 1,
    label: record.name,
    tier: "native-charset",
  };
}

export function isOrdinaryRangedEnemy(project: Project, record: EnemyRecord): { ranged: boolean; label: string; color: string } {
  const motion = record.monsterResourceId ? monsterBattleMotion(project, record.monsterResourceId) : undefined;
  const hay = `${record.id} ${record.name} ${(record.skillIds ?? []).join(" ")}`.toLowerCase();
  if (motion === "shoot" || /archer|gunner|arrow|궁수|사수|석궁/.test(hay)) {
    return { ranged: true, label: "관통 사격", color: "#fde047" };
  }
  if (/spit|acid|poison_sting|산성 침|독침/.test(hay)) {
    return { ranged: true, label: "산성 탄액", color: "#4ade80" };
  }
  if (/mage|ghost|eye|bolt|curse|lich|마도|망령|주술|안구|리치/.test(hay)) {
    return { ranged: true, label: "암흑 마탄", color: "#c084fc" };
  }
  return { ranged: false, label: "", color: "#fb7185" };
}

function makeSyntheticFieldSkill(spec: {
  id: string;
  name: string;
  description: string;
  mp: number;
  power: number;
  stat: "attack" | "mind";
  scope?: "enemy" | "allEnemies" | "allAllies";
  healing?: boolean;
  comboActorIds?: string[];
  fieldSkill?: FieldSkillProfile;
}): SkillRecord {
  return {
    id: spec.id,
    name: spec.name,
    description: spec.description,
    type: "normal",
    scope: spec.scope ?? "enemy",
    mpCost: { flat: spec.mp, percentMax: 0 },
    power: spec.power,
    hitRate: 100,
    successRate: 100,
    variance: 10,
    effect: spec.healing
      ? { kind: "healing", statistic: "mind", affects: "hp" }
      : { kind: "damage", statistic: spec.stat, affects: "hp" },
    stateEffects: [],
    ...(spec.comboActorIds ? { comboActorIds: spec.comboActorIds } : {}),
    ...(spec.fieldSkill ? { fieldSkill: spec.fieldSkill } : {}),
  };
}

/**
 * 레벨 1 기본 캐릭터(사무라이·닌자·무도가·정찰병·성직자·궁수·음유시인·일반 주민 등)가
 * 기본 '공격' 외에 현장 기술이 부족할 때 직업·역할에 맞는 크로노식 전술 스킬 세트를 자동 보강한다.
 */
export function synthesizeOrdinaryActorSkills(
  project: Project,
  actor: ActorRecord,
  learnedNonComboSkills: readonly SkillRecord[],
): SkillRecord[] {
  const meaningful = learnedNonComboSkills.filter((sk) => sk.id !== "skill_attack");
  if (meaningful.length >= 3) return [...meaningful];

  const arch = classifyActorArchetype(project, actor);
  const innate: SkillRecord[] = [];

  if (arch === "blade") {
    innate.push(
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_slash`,
        name: "일섬 직선베기",
        description: "시전자에서 대상까지 일직선 상의 적을 모두 관통해 베어냅니다.",
        mp: 6,
        power: 30,
        stat: "attack",
        fieldSkill: { shape: "ray", rangeTiles: 6.5, radiusTiles: 1.3, lineOfSight: "wallBlocks", element: "physical" },
      }),
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_cyclone`,
        name: "선풍 회전베기",
        description: "대상 옆으로 도약해 주변 원형 반경의 적들을 동시에 휩씁니다.",
        mp: 8,
        power: 32,
        stat: "attack",
        fieldSkill: { shape: "selfCircle", rangeTiles: 4.5, radiusTiles: 2.3, moveUser: "leapAdjacent", lineOfSight: "ignoreWalls", element: "physical" },
      }),
    );
  } else if (arch === "shadow") {
    innate.push(
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_pull`,
        name: "그림자 풍차",
        description: "회오리 인력으로 흩어진 적들을 표적 중앙으로 끌어모읍니다(합체기 연계용).",
        mp: 7,
        power: 26,
        stat: "attack",
        fieldSkill: { shape: "targetCircle", rangeTiles: 6.5, radiusTiles: 2.5, displace: "pullCenter", displaceTiles: 2, lineOfSight: "ignoreWalls", element: "physical" },
      }),
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_bolt`,
        name: "뇌둔 수리검",
        description: "직선 전격 수리검을 던져 수면 감전 연쇄와 번개 반격 파훼를 일으킵니다.",
        mp: 8,
        power: 31,
        stat: "attack",
        fieldSkill: { shape: "ray", rangeTiles: 7, radiusTiles: 1.25, lineOfSight: "wallBlocks", element: "lightning", breaksCharge: true },
      }),
    );
  } else if (arch === "brawler") {
    innate.push(
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_slam`,
        name: "파암 충격장",
        description: "전방 원뿔 충격파로 적을 밀쳐 기둥·벽 격돌 추가 피해를 입힙니다.",
        mp: 7,
        power: 31,
        stat: "attack",
        fieldSkill: { shape: "cone", rangeTiles: 5.0, radiusTiles: 2.1, displace: "knockback", displaceTiles: 2, lineOfSight: "wallBlocks", element: "physical", breaksCharge: true },
      }),
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_spin`,
        name: "기공 선풍각",
        description: "도약 착지 후 회전 발차기로 근접 원형 적들을 타격합니다.",
        mp: 8,
        power: 33,
        stat: "attack",
        fieldSkill: { shape: "selfCircle", rangeTiles: 4.5, radiusTiles: 2.2, moveUser: "leapAdjacent", lineOfSight: "ignoreWalls", element: "physical" },
      }),
    );
  } else if (arch === "archer") {
    innate.push(
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_pierce`,
        name: "관통 뇌전시",
        description: "일직선 관통 전격 화살로 다수를 꿰뚫고 수면 위 적을 감전시킵니다.",
        mp: 8,
        power: 32,
        stat: "attack",
        fieldSkill: { shape: "ray", rangeTiles: 8, radiusTiles: 1.3, lineOfSight: "wallBlocks", element: "lightning", breaksCharge: true },
      }),
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_frost`,
        name: "빙결 제압사격",
        description: "냉기 폭발 화살로 보스의 차징과 화염 반격 태세를 분쇄합니다.",
        mp: 9,
        power: 30,
        stat: "attack",
        fieldSkill: { shape: "targetCircle", rangeTiles: 7.5, radiusTiles: 2.1, lineOfSight: "wallBlocks", element: "ice", breaksCharge: true },
      }),
    );
  } else {
    innate.push(
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_nova`,
        name: "성광 심판진",
        description: "기둥 차폐를 무시하고 상공에서 비전 성광을 떨어뜨려 원형 범위를 소멸시킵니다.",
        mp: 9,
        power: 34,
        stat: "mind",
        fieldSkill: { shape: "targetCircle", rangeTiles: 7.5, radiusTiles: 2.3, lineOfSight: "ignoreWalls", element: "arcane", breaksCharge: true },
      }),
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_ice`,
        name: "서리 결계창",
        description: "직선 냉기 창으로 적들을 꿰뚫고 보스의 화염 차징·반격 태세를 해제합니다.",
        mp: 8,
        power: 30,
        stat: "mind",
        fieldSkill: { shape: "ray", rangeTiles: 7, radiusTiles: 1.25, lineOfSight: "wallBlocks", element: "ice", breaksCharge: true },
      }),
      makeSyntheticFieldSkill({
        id: `__fc_kit_${actor.id}_heal`,
        name: "공명 치유의 바람",
        description: "파티 전원의 체력을 회복하고 행동 게이지(ATB)를 가속합니다.",
        mp: 10,
        power: 32,
        stat: "mind",
        scope: "allAllies",
        healing: true,
      }),
    );
  }

  const existingNames = new Set(meaningful.map((s) => s.name));
  const merged = [...meaningful];
  for (const sk of innate) {
    if (!existingNames.has(sk.name)) merged.push(sk);
    if (merged.length >= 4) break;
  }
  return merged;
}

/**
 * 에디터 일반 캐릭터 조합에 수동 저작된 합체기(comboActorIds)가 없어도,
 * 대기(ATB >= 85) 중인 2인·3인 동료 조합에서 크로노식 Dual Tech(X-Strike · 교차탄)와 Triple Tech(삼각 결계)를 즉시 합성한다.
 */
export function synthesizeOrdinaryComboSkills(
  project: Project,
  actor: ActorRecord,
  readyMates: readonly ActorRecord[],
  explicitCombos: readonly SkillRecord[],
): SkillRecord[] {
  const out: SkillRecord[] = [...explicitCombos];
  const actorArch = classifyActorArchetype(project, actor);

  for (const mate of readyMates) {
    if (mate.id === actor.id) continue;
    const pairIds = [actor.id, mate.id].sort();
    const hasExplicitPair = out.some(
      (sk) => sk.comboActorIds?.length === 2 && sk.comboActorIds.includes(actor.id) && sk.comboActorIds.includes(mate.id),
    );
    if (hasExplicitPair) continue;

    const mateArch = classifyActorArchetype(project, mate);
    const hasCaster = actorArch === "caster" || mateArch === "caster";
    const hasRanged = actorArch === "archer" || mateArch === "archer" || actorArch === "shadow" || mateArch === "shadow";

    const element: FieldSkillElement = hasCaster ? "arcane" : hasRanged ? "lightning" : "fire";
    const useFalconLine = !hasCaster && hasRanged && (actorArch === "archer" || mateArch === "archer");
    const baseTitle = useFalconLine
      ? "매의 교차탄"
      : hasCaster
        ? "성염 십자검"
        : "십자 질풍참";
    const title = `${baseTitle} (${mate.name})`;

    out.push(
      makeSyntheticFieldSkill({
        id: `__fc_dual_${pairIds[0]}_${pairIds[1]}`,
        name: title,
        description: useFalconLine
          ? `[${actor.name}+${mate.name} 2인 연계] 두 영웅과 표적을 잇는 교차 탄막으로 일직선 적을 꿰뚫습니다!`
          : `[${actor.name}+${mate.name} 2인 X-Strike] 대각선 X자 양날로 교차 돌진해 범위 내 적과 보스 부위를 동시 절단합니다!`,
        mp: 10,
        power: 46,
        stat: hasCaster ? "mind" : "attack",
        comboActorIds: [actor.id, mate.id],
        fieldSkill: {
          shape: "targetCircle",
          rangeTiles: 8,
          radiusTiles: 2.4,
          moveUser: "leapAdjacent",
          lineOfSight: "ignoreWalls",
          comboZone: useFalconLine ? "betweenLine" : "cross",
          element,
          breaksCharge: true,
        },
      }),
    );
  }

  if (readyMates.length >= 2) {
    const trio = [actor, readyMates[0]!, readyMates[1]!];
    const trioIds = trio.map((a) => a.id);
    const hasExplicitTriple = out.some((sk) => (sk.comboActorIds?.length ?? 0) >= 3);
    if (!hasExplicitTriple) {
      out.push(
        makeSyntheticFieldSkill({
          id: `__fc_triple_${[...trioIds].sort().join("_")}`,
          name: "델타 트라이어드",
          description: `[${trio.map((a) => a.name).join("+")} 3인 삼각 결계] 세 영웅이 서 있는 실좌표 삼각형 내부를 초토화합니다!`,
          mp: 14,
          power: 62,
          stat: "mind",
          comboActorIds: trioIds,
          fieldSkill: {
            shape: "targetCircle",
            rangeTiles: 9,
            radiusTiles: 3.4,
            lineOfSight: "ignoreWalls",
            comboZone: "triangle",
            element: "arcane",
            breaksCharge: true,
          },
        }),
      );
    }
  }

  return out;
}
