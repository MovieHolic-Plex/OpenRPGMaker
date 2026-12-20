import { stateBadgeLabel } from "@/player/battleStatusLabel";
import { enemyHidesHp } from "@/project/enemyHpVisibility";
import { withInlineAsset } from "@/assets/inlineAssetStore";
import { STAT_STAGE_ABBREVIATIONS, STAT_STAGE_KEYS, STAT_STAGE_LABELS } from "@/battle/statStages";
import { beginEnemyCollapse, markEnemyCollapsed } from "@/player/battleEnemyCollapse";
import { WEATHER_GLYPHS, WEATHER_LABELS } from "@/battle/weather";
import type { SkillWeatherKind } from "@/project/types";
import { opaqueBounds, snapshotSprite } from "@/player/battleSpriteSnapshot";
import { charsetBattler, partyWalkChipBattler, resolvePartyBattleCharset, retroFallbackPartyBattler } from "@/assets/charsetBattlers";
import { appendWalkChipBattler, paintWalkChipBattler } from "@/player/battleWalkChipBattler";
import { resolveBattlerAuras } from "@/assets/battleStateAuras";
import { retroCastFrameFor, retroMotionPose, retroPartyPixelCell, retroPixelEnemyCell } from "@/player/battleRetroMotion";
import { isExtendedPixelGrid } from "@/assets/pixelEnemyGrid";
import { stateBehavior } from "@/battle/battleStates";
import { pixelEnemyBackgroundPosition, pixelEnemySheet, pixelEnemySheetUrl, projectPixelEnemySheet } from "@/assets/pixelEnemySheets";
import { partyPixelBackgroundPosition, partyPixelSheet, partyPixelSheetUrl, type PartyPixelSheet } from "@/assets/partyPixelSheets";
import { battleTypeBadges } from "@/player/battleTypeBadges";
import { monsterExpBarProgress } from "@/player/battleExpBar";
import type { BattleActionBeat } from "@/player/battleActionBeats";
import { bigSheetSeat, fitBattleEnemy } from "@/player/battleEnemyFit";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import {
  battlerIdleAnimation,
  battlerIdleAnimationDurationMs,
  battlerIdleAnimationUrl,
  type BattlerIdleAnimation,
} from "@/assets/battlerIdleAnimations";
import { getLatestCaptureMeta, type BattleBattlerSnapshot, type BattleSnapshot } from "@/battle/runtime";
import type { ExtendedBattleBattlerSnapshot, ExtendedBattleTimelineEntry, HeldItemTriggerMeta } from "@/battle/trainerAi";
import { CAST_SHEET_ROWS, EXTENDED_POSE_FRAME, castFrame, type ExtendedBattlerPose, POSE_FRAME, VICTORY_POSE_FRAME } from "@/battle/battlePose";
import { skinPartySpriteUrl } from "@/battle/partySpriteResources";
import { getBattleSkin, resolveSkinId } from "@/battle/skins/registry";
import { resolveSceneryBiome } from "@/assets/battleSceneryCatalog";
import type { BattleSkin } from "@/battle/skins/types";
import {
  BATTLER_PLACEMENTS,
  resolveSkinEnemyPosition,
  resolveSkinEnemyPositions,
  spreadEnemyFormation,
  type FormationBox,
} from "@/battle/battlerPlacements";
import { battleContactBounds } from "@/battle/battleContactGeometry";
export {
  BATTLER_PLACEMENTS,
  CANONICAL_SIDEVIEW_ANCHOR_X,
  MANUAL_FRONTAL_DAMPING,
  resolveManualFrontalRow,
  resolveSkinEnemyPosition,
  resolveSkinEnemyPositions,
  type BattlerPartyFacing,
} from "@/battle/battlerPlacements";
import type { DamageFeedback } from "@/player/battleSequencer";
import type { BattlePresentationLedger } from "@/player/battlePresentation";
import { BATTLE_ASSET_PIXEL_SCALE } from "@/player/battleStageScale";
import { battlerHiresSheet, battlerHiresSheetUrl } from "@/assets/battlerHiresSheets";
import { onFieldEnemyPoint, onFieldPartyPoint, onFieldPointToAuthored, type OnFieldAnchors } from "@/player/battleOnField";
import { defaultActorFaceResourceId } from "@/project/actorFaceDefaults";
import { store } from "@/project/store";
import { resolveTerms } from "@/project/terms";
import { playMonsterSfxNow } from "@/player/monsterSfx";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { scheduleBattleTimer } from "@/player/battleTimerScope";
import { LIMIT_GAUGE_MAX, limitGaugeConfig, partyGaugeConfig, partyGaugeMax, resource2Config, resource2Max } from "@/battle/battleGauges";
import { applyBattleBackdropMotion, clearBattleBackdropMotion } from "@/player/battleBackdropMotion";
import { syncBattleBackdropLayers } from "@/player/battleBackdropLayersDom";
import { pokemonBattleBackdropId } from "@/battle/battleBackdrop";
import { DEFAULT_BATTLE_FIELD_BACKGROUND_ID, normalizeBattleFieldBackgroundId } from "@/project/databaseEnemyTroopRecordModel";
import type { RollingHpMeter } from "@/player/rollingHp";
import { bindIntegerArtScale } from "@/player/monsterArtScale";

/** 같은 이름이 둘 이상이면 1-base 순번을 붙여 구분한다("초원 슬라임 1/2").
 *  필드 이름표·대상 목록·전투 로그가 **같은 문자열**을 쓰도록 이 함수 하나만 쓴다 —
 *  이름표만 원본 이름을 쓰던 시절엔 동명 2마리가 화면에서 전혀 구분되지 않았다(실상). */
export function disambiguatedBattlerName(
  battler: BattleBattlerSnapshot,
  peers: readonly BattleBattlerSnapshot[],
): string {
  const duplicates = peers.filter((peer) => peer.name === battler.name);
  if (duplicates.length < 2) return battler.name;
  const index = duplicates.findIndex((peer) => peer.id === battler.id);
  return `${battler.name} ${Math.max(0, index) + 1}`;
}

/** targetId(적 id·아군 배틀러 id·recordId)를 실제 DOM 노드로 해석한다.
 *  아군 노드 testid는 `battle-actor-<recordId>`라 직접 조회가 실패하던 버그의 단일 수정 지점. */
export function findBattlerNode(scope: HTMLElement | Document, targetId: string): HTMLElement | null {
  // recordId 조회는 **살아 있는** 노드를 먼저 고른다 — 같은 종족 둘 중 1번이 죽은 뒤 2번이
  // 공격하면 죽은 1번에 예고·전진 모션이 붙고 2번은 미동도 없던 결함(2026-09-14 실측).
  return scope.querySelector<HTMLElement>(`[data-testid="${targetId}"]`)
    ?? scope.querySelector<HTMLElement>(`[data-testid="battle-actor-${targetId}"]`)
    ?? scope.querySelector<HTMLElement>(`.battle-enemy[data-record-id="${targetId}"]:not(.defeated)`)
    ?? scope.querySelector<HTMLElement>(`.battle-enemy[data-record-id="${targetId}"]`)
    // 파티 몬스터는 런타임 id(`mon:<instanceId>`)로 맞고, 노드 testid 는 recordId(instanceId)로 붙는다.
    // 이 줄이 없으면 적이 내 몬스터를 때릴 때 넉백·흰 실루엣·깜빡임이 하나도 안 붙었다(2026-10-02 실측).
    ?? scope.querySelector<HTMLElement>(`.battle-actor[data-battler-id="${targetId}"]`);
}

/**
 * 배틀러 노드에서 **그림이 실제로 그려지는 자식**을 고른다.
 *
 * 노드를 그대로 재면 안 된다 — 아군 노드는 `.battle-actor-group .battle-actor { width: 176px;
 * height: 192px }` 로 고정된 그리드 박스라 노드 중심과 스프라이트 중심이 다르다. 몬스터
 * 배틀러도 `battle-actor-image battle-monster-image battle-monster-back` 로 첫 클래스를
 * 공유하므로 이 목록에 걸린다.
 *
 * 데미지 팝업과 애니메이션 앵커가 **같은 목록**을 쓰게 하려고 export 한다. 두 곳이 각자
 * 선택자를 들고 있으면 한쪽만 고쳐졌을 때 숫자와 이펙트가 서로 다른 높이에 뜬다.
 */
export function battlerSpriteNode(node: HTMLElement): HTMLElement {
  return node.querySelector<HTMLElement>(
    ".battle-enemy-image, .battle-actor-image, .battle-actor-sprite"
  ) ?? node;
}

/** 현재 프로젝트 설정에서 활성 전투 스킨을 해석한다. */
function activeSkin(): BattleSkin {
  return getBattleSkin(resolveSkinId(store.getCurrent().system.battleUiStyle));
}

/** 정면 스킨(드퀘·마더·rm2000)은 아군 필드 노드를 만들지 않는다 — 그때 파티 상태 행이
 *  아군 상태 배지의 유일한 살림터다. 필드 노드가 있는 스킨에도 행에 달면 같은 testid 가
 *  두 번 생기므로 이 조건으로만 단다. */
function partyStatusRowsCarryIcons(): boolean {
  // retro2003 은 필드에 아군을 그리지만 배지는 파티 창 이름 옆에 단다(FF6·크로노 트리거 관례).
  // 필드 노드 머리 위 배지는 이웃 배우 사이에 떠서 누구 것인지 읽히지 않았다(2026-09-29 실측).
  // 에메랄드는 배지가 HP 상자 안(이름 아래 HP 바 왼쪽)이다 — 몬스터 머리 위 허공에 「PSN」이 떠 있었다(2026-10-07).
  return BATTLER_PLACEMENTS[activeSkin().id].partyFacing === "hidden" || activeSkin().motionStyle === "retro" || isEmeraldMonsterStyle(store.getCurrent());
}

/** retro2003 은 적 chrome(이름·HUD)을 대상 선택 때만 펼친다 — 그 안의 배지도 함께 숨었다.
 *  이 스킨에서는 배지를 적 노드 직계로 달아 스프라이트 위에 늘 보이게 한다. */
function enemyIconsOutsideChrome(): boolean {
  return activeSkin().motionStyle === "retro";
}

/** 스킨 전용 적 스프라이트(bskin-enemy-<id>)를 우선 사용. 없으면 null. */
function skinEnemySpriteUrl(): string | null {
  return resolveAssetResourceUrl(`bskin-enemy-${activeSkin().id}`, { project: store.getCurrent() });
}

/**
 * 등록된 idle 애니메이션을 `<img>` 배틀러에 얹는다.
 *
 * 엘리먼트는 `<img>` 그대로 두고 `src` 도 정적 원본을 유지한다 — 스킨별 width/height
 * `!important` 규칙이 intrinsic 크기를 전제로 걸려 있고, rect 프로브와 `naturalWidth` 대기,
 * `src` 계약이 모두 이 엘리먼트를 본다. CSS 는 내용 이미지를 상자 밖으로 밀고 배경 스트립을
 * 그린다(`src/styles/runtime/battle-skins/_battlers.css` 의 배틀러 idle 애니메이션 절).
 * 카탈로그에 없으면 아무것도 하지 않는다 = 지금까지의 정적 렌더.
 */
function applyIdleAnimationToImage(image: HTMLImageElement, resourceId: string | undefined): void {
  const anim = battlerIdleAnimation(resourceId);
  if (!anim || anim.tier !== "image-strip") return;
  const url = battlerIdleAnimationUrl(anim);
  image.dataset.battlerAnim = anim.resourceId;
  image.style.setProperty("--battler-anim-url", `url("${url}")`);
  image.style.setProperty("--battler-anim-frames", String(anim.frameCount));
  image.style.setProperty("--battler-anim-duration", `${battlerIdleAnimationDurationMs(anim)}ms`);
  // 스트립을 못 불러오면 배경이 비고, 내용 이미지는 상자 밖에 있으므로 **빈 상자**가 된다.
  // 그때는 애니메이션 표시를 걷어 정적 `src` 가 다시 보이게 한다 — 주석이 약속한 폴백이
  // 에셋 실패에도 성립해야 한다. 프리로드는 CSS 배경 요청과 같은 URL 이라 캐시에서 합쳐진다.
  const probe = new Image();
  probe.addEventListener("error", () => {
    delete image.dataset.battlerAnim;
    image.style.removeProperty("--battler-anim-url");
    image.style.removeProperty("--battler-anim-frames");
    image.style.removeProperty("--battler-anim-duration");
  });
  probe.src = url;
  // 스킨 CSS 가 배경을 지워(`background: none`) 스트립이 안 그려지면 내용 이미지는 상자 밖이라 **투명한 적**이 된다(2026-10-15 포켓몬 스킨 실측).
  // 붙은 직후 계산된 배경이 비어 있으면 표시를 걷어 정적 `src` 가 보이게 한다 — 새 스킨이 같은 함정을 만들어도 조용히 사라지지 않는다.
  requestAnimationFrame(() => {
    if (!image.isConnected || image.dataset.battlerAnim === undefined) return;
    if (getComputedStyle(image).backgroundImage !== "none") return;
    delete image.dataset.battlerAnim;
  });
}

/**
 * 도트 측면 전투의 적 도트 시트(pixelEnemySheets.ts)를 `<img>` 에 얹는다.
 * idle 스트립과 같은 방식으로 내용 이미지를 상자 밖으로 밀고 배경으로 3×3 칸을 그린다(27-retro-motion.css).
 * 칸 선택은 applyBattlerPose → retroPixelEnemyCell 이 맡는다. 대기 칸은 CSS 루프가 돈다.
 */
function applyPixelEnemySheet(node: HTMLElement, image: HTMLImageElement, resourceId: string | undefined): void {
  // A project upload owns its pixels even when it reuses a bundled resource ID — unless that upload is
  // itself an authored 9-cell sheet portrait (도트 몬스터 공방), which animates exactly like a bundled sheet.
  const project = store.getCurrent();
  const authored = projectPixelEnemySheet(resourceId, project);
  if (!authored && resourceId && Object.hasOwn(project.assets.uploaded, resourceId)) return;
  const sheet = authored ?? pixelEnemySheet(resourceId);
  if (!sheet) return;
  const url = pixelEnemySheetUrl(sheet);
  const cell = sheet.cell ?? 48;
  const dimensions = ["--battle-enemy-base-width", "--battle-enemy-base-height"] as const;
  const previousDimensions = dimensions.map((key) => image.style.getPropertyValue(key));
  node.dataset.pixelEnemy = sheet.motion;
  node.dataset.pixelEnemyCell = String(cell);
  for (const key of dimensions) image.style.setProperty(key, `${cell * 2}px`);
  image.dataset.pixelSheet = sheet.resourceId;
  // 16칸(4×4) 시트: 배경 400%, 대기 루프는 한 칸이 33.3% 인 키프레임(27-retro-motion.css). 3×3 은 표식 없음 = 예전 그대로.
  if (isExtendedPixelGrid(sheet.grid)) node.dataset.pixelGrid = sheet.grid;
  else delete node.dataset.pixelGrid;
  image.style.setProperty("--pixel-enemy-url", `url("${url}")`);
  image.style.setProperty("--pixel-enemy-idle-ms", `${sheet.idleFrameMs * 4}ms`);
  const probe = new Image();
  probe.addEventListener("error", () => {
    delete node.dataset.pixelEnemy;
    delete node.dataset.pixelEnemyCell;
    delete node.dataset.pixelGrid;
    dimensions.forEach((key, index) => {
      const previous = previousDimensions[index];
      if (previous) image.style.setProperty(key, previous);
      else image.style.removeProperty(key);
    });
    delete image.dataset.pixelSheet;
    image.style.removeProperty("--pixel-enemy-url");
    image.style.removeProperty("--pixel-enemy-idle-ms");
  });
  // 상태 배지를 그림 머리 바로 위에 두려면 칸 위쪽 빈 줄 비율이 필요하다 — 슬라임은 칸 아래쪽만 칠해져
  // 노드 상자 위에 달면 배지가 90px 위 박쥐 옆에 떠 박쥐 것으로 읽혔다(2026-09-29 프레임 실측).
  probe.addEventListener("load", () => {
    const pad = pixelSheetTopPad.get(url) ?? measureTopPad(probe, cell);
    pixelSheetTopPad.set(url, pad);
    node.style.setProperty("--battle-sprite-top-pad", `${Math.round(pad * 1000) / 10}%`);
  });
  probe.src = url;
}

const pixelSheetTopPad = new Map<string, number>();

/**
 * 전투 진입 준비 문(battleReadiness)이 이미지를 다 읽은 직후, 첫 그림 전에 `--battle-sprite-top-pad` 를 채운다.
 * 비동기 probe 의 load 를 기다리면 첫 프레임 뒤에 배지 위치가 튀므로, 이미 디코드된 이미지에서 같은 값을 동기로 계산한다.
 */
export function settleBattleTopPads(root: HTMLElement, decoded: (url: string) => HTMLImageElement | undefined): void {
  const apply = (node: HTMLElement, rawUrl: string | undefined, cell: number): void => {
    if (!rawUrl) return;
    let pad = pixelSheetTopPad.get(rawUrl);
    if (pad === undefined) {
      let href = rawUrl;
      try { href = new URL(rawUrl, document.baseURI).href; } catch { /* keep raw */ }
      const image = decoded(href) ?? decoded(rawUrl);
      if (!image) return;
      pad = measureTopPad(image, cell);
      pixelSheetTopPad.set(rawUrl, pad);
    }
    node.style.setProperty("--battle-sprite-top-pad", `${Math.round(pad * 1000) / 10}%`);
  };
  root.querySelectorAll<HTMLElement>("[data-pixel-enemy-cell]").forEach((node) => {
    const image = node.querySelector<HTMLElement>("[data-pixel-sheet]");
    const raw = image?.style.getPropertyValue("--pixel-enemy-url").match(/url\(\s*["']?([^"')]+)["']?\s*\)/)?.[1];
    apply(node, raw, Number(node.dataset.pixelEnemyCell) || 48);
  });
  root.querySelectorAll<HTMLElement>("[data-charset-enemy]").forEach((node) => {
    apply(node, node.querySelector<HTMLElement>("[data-battler-sheet-url]")?.dataset.battlerSheetUrl, BATTLE_SHEET_CELL);
  });
}

/** 시트 첫 칸(대기 0번)에서 불투명 픽셀이 시작되는 줄의 비율(0~1). 읽지 못하면 0. */
function measureTopPad(image: HTMLImageElement, cell: number): number {
  try {
    const canvas = document.createElement("canvas");
    canvas.width = cell;
    canvas.height = cell;
    const context = canvas.getContext("2d");
    if (!context) return 0;
    context.drawImage(image, 0, 0, cell, cell, 0, 0, cell, cell);
    const alpha = context.getImageData(0, 0, cell, cell).data;
    for (let y = 0; y < cell; y += 1) {
      for (let x = 0; x < cell; x += 1) if (alpha[(y * cell + x) * 4 + 3] > 16) return y / cell;
    }
    return 0;
  } catch {
    return 0;
  }
}

/**
 * 48px 전투 캐릭터셋 스프라이트를 idle 스트립으로 바꾼다.
 * 세로(포즈 행)는 인라인으로 남기고 가로만 CSS 애니메이션이 굴린다 — 롱핸드가 달라서
 * 애니메이션이 인라인 포즈 오프셋을 덮지 않는다.
 */
function applyIdleAnimationToSheetSprite(sprite: HTMLElement, anim: BattlerIdleAnimation, frameW: number): void {
  // 이미 같은 스트립을 돌리는 중이면 아무것도 다시 쓰지 않는다. `backgroundImage` 를 매번
  // 재대입하면 브라우저에 따라 애니메이션 루프가 처음으로 되감긴다.
  if (sprite.dataset.battlerAnim === anim.resourceId) return;
  // 시트 셀(48px)과 화면 프레임 폭(96px = 셀 × BATTLE_ASSET_PIXEL_SCALE)의 배율.
  const scale = frameW / anim.cellWidth;
  sprite.dataset.battlerAnim = anim.resourceId;
  sprite.style.setProperty("--battler-anim-frames", String(anim.frameCount));
  sprite.style.setProperty("--battler-anim-duration", `${battlerIdleAnimationDurationMs(anim)}ms`);
  sprite.style.backgroundImage = `url("${battlerIdleAnimationUrl(anim)}")`;
  sprite.style.backgroundSize = `${anim.frameCount * anim.cellWidth * scale}px ${anim.cellHeight * scale}px`;
  sprite.style.backgroundPositionX = "0px";
  sprite.style.backgroundPositionY = "0px";
}

/** idle 스트립을 걷고 정적 시트로 되돌린다. 되돌릴 원본은 생성 시점에 노드에 적어 둔다. */
function clearIdleAnimationOnSheetSprite(sprite: HTMLElement): void {
  // 가드는 "복원 스킵" 이 아니라 **한 번도 애니메이션을 켠 적 없는 스프라이트** 용이다.
  // apply 는 항상 `dataset.battlerAnim` 을 먼저 쓰므로, 켠 적이 있으면 여기로 들어온다.
  if (!sprite.dataset.battlerAnim) return;
  delete sprite.dataset.battlerAnim;
  sprite.style.removeProperty("--battler-anim-frames");
  sprite.style.removeProperty("--battler-anim-duration");
  // apply 가 심은 롱핸드를 직접 지운다. 지금은 호출자가 곧바로 숏핸드 `background-position` 을
  // 쓰지만, 그 순서에 복원을 기대면 조용히 깨진다.
  sprite.style.removeProperty("background-position-x");
  sprite.style.removeProperty("background-position-y");
  const sheetUrl = sprite.dataset.battlerSheetUrl;
  const sheetSize = sprite.dataset.battlerSheetSize;
  if (sheetUrl) sprite.style.backgroundImage = `url("${sheetUrl}")`;
  if (sheetSize) sprite.style.backgroundSize = sheetSize;
}


export function battleField(snapshot: BattleSnapshot): HTMLElement {
  const field = document.createElement("div");
  field.className = "battle-field";
  field.dataset.testid = "battle-field";
  const backdrop = battleBackdrop(snapshot.backdropResourceId);
  field.append(
    backdrop,
    battleTitle(snapshot.troopId),
    enemyGroup(snapshot.enemies, snapshot),
    actorSpriteGroup(snapshot.actors)
  );
  const project = store.getCurrent();
  if (activeSkin().scenery === "layered") {
    if (project.system.battleBackdrop !== "field" && project.system.battlePresentation !== "onField") {
      // 새 스킨만 모듈을 읽는다. 다른 스킨의 배경 DOM·물결 경로는 그대로 둔다.
      void import("@/player/battleScenery").then(({ syncBattleScenery }) => {
        if (backdrop.isConnected) syncBattleScenery(backdrop, project, backdrop.dataset.backdropResourceId);
      });
    }
  } else applyBattleBackdropMotion(backdrop, troopBackdropAnimation(snapshot.troopId));
  // 배경 겹(안개·구름·비 …)은 스킨과 무관하게 깐다 — 겹 배경 스킨에서도 지형 카메라 위(z 1)에 놓인다.
  const troop = project.database.troops.find((entry) => entry.id === snapshot.troopId);
  syncBattleBackdropLayers(field, troop?.backdropLayers, project);
  return field;
}

/** 트룹이 저작한 배경 움직임(스크롤·물결·색 순환). 없으면 정지 배경. */
function troopBackdropAnimation(troopId: string) {
  return store.getCurrent().database.troops.find((troop) => troop.id === troopId)?.backdropAnimation;
}

export interface BattleFieldPresentation {
  readonly ledger?: BattlePresentationLedger;
  /** Keep outgoing targets available until queued hit/capture beats finish. */
  readonly retainDepartedEnemies?: boolean;
  /** 시퀀스가 돌지 않는 화면(명령/타깃 선택)에서 지난 액션의 attack/hit pose 잔류를 걷는다. */
  readonly calm?: boolean;
  /** 지금 impact 비트로 맞고 있는 배틀러 — 이 배틀러만 hit pose 를 보여준다. */
  readonly hitTargetId?: string;
  /** 광역기 착탄에서 함께 맞는 배틀러들 — 모두 hit pose 를 보여준다. */
  readonly hitTargetIds?: readonly string[];
  /** 필드 위 전투(battlePresentation onField): 배틀러가 필드 스프라이트 자리에 선다(battleOnField.ts). */
  readonly onField?: OnFieldAnchors;
  /** system.battleRollingHp: 아군 HP 표시가 이 미터를 따라 굴러간다(rollingHp.ts). 없으면 즉시 표시. */
  readonly rollingHp?: RollingHpMeter;
  /** 연출이 아직 재생하지 않은 상태 부여·해제를 되돌린 상태 목록. 스냅샷은 명령 즉시 해결돼
   *  「…에 걸렸다!」 비트 전에 배지가 먼저 붙었다(2026-09-29 실측). 없으면 스냅샷 그대로. */
  readonly stateView?: (battlerId: string, stateIds: readonly string[]) => readonly string[];
  /** 아직 재생하지 않은 능력치 단계 변화를 되감은 단계(stateView 와 같은 장부). 없으면 스냅샷 그대로. */
  readonly stageView?: (battlerId: string, stages: BattleBattlerSnapshot["statStages"]) => BattleBattlerSnapshot["statStages"];
  /** 결과 문장이 나오는 단계. 이때부터 EXP 바가 승리 보상만큼 찬다. */
  readonly resultShown?: boolean;
  /** 재생 시점에 맞춘 날씨(null = 날씨 없음). undefined 면 스냅샷의 weather. 스냅샷은 명령 즉시 해결돼 날씨 문장보다 배지가 먼저 바뀐다. */
  readonly weather?: { readonly kind: SkillWeatherKind; readonly turnsLeft: number } | null;
}

function presentedStateIds(battler: BattleBattlerSnapshot, presentation: BattleFieldPresentation | undefined): readonly string[] {
  return presentation?.stateView ? presentation.stateView(battler.id, battler.stateIds) : battler.stateIds;
}

/** 지금 보여 줄 능력치 단계. 상태 배지와 같은 장부를 따라 「…이 올랐다!」 줄에서 알약이 바뀐다. */
function presentedStatStages(battler: BattleBattlerSnapshot, presentation: BattleFieldPresentation | undefined): BattleBattlerSnapshot["statStages"] {
  return presentation?.stageView ? presentation.stageView(battler.id, battler.statStages) : battler.statStages;
}

/** 지금 보여 줄 변신 그림. 상태 표시와 같은 장부(stateView)를 따라 「…에 걸렸다!」 줄에서 바뀌고 「풀렸다」 줄에서 돌아온다. */
function presentedForm(battler: BattleBattlerSnapshot, presentation: BattleFieldPresentation | undefined): string | undefined {
  if (!presentation?.stateView) return battler.transformResourceId;
  let form: string | undefined;
  const states = store.getCurrent().database.states;
  for (const stateId of presentedStateIds(battler, presentation)) {
    const id = states.find((state) => state.id === stateId)?.runtimeEffects?.transformResourceId?.trim();
    if (id) form = id;
  }
  return form ?? battler.gimmicks?.find((status) => status.kind === "transform")?.resourceId;
}

/** 롤링 미터가 있으면 아군 HP 표시값과 「쓰러지는 중」 여부를 미터에서 얻는다. */
function rollingVitals(
  actor: BattleBattlerSnapshot,
  presented: { hp: number; defeated: boolean },
  presentation: BattleFieldPresentation | undefined,
): { hp: number; defeated: boolean; dying: boolean } {
  const meter = presentation?.rollingHp;
  if (!meter) return { hp: presented.hp, defeated: presented.defeated, dying: false };
  const hp = meter.setTarget(actor.recordId, presented.hp, actor.maxHp);
  // 결과 화면에서 멈춘 미터에 HP 가 남았으면 살아남은 것이다 — 「쓰러지는 중」 표식도 걷는다.
  const dying = meter.isDying(actor.recordId) && !meter.frozen;
  return { hp, defeated: presented.defeated && hp <= 0, dying };
}

const seenTimelineJuice = new WeakMap<HTMLElement, Set<number>>();
const prevBattlerStages = new WeakMap<HTMLElement, Record<string, number>>();

/** HP 변동량에 비례하는 드레인 시간(260ms ~ 850ms)과 색상 구간(high/mid/low)을 동기화한다. */
function syncHpBarMetrics(bar: HTMLElement, pct: number): void {
  const prevPct = bar.dataset.hpPrevPct !== undefined ? Number(bar.dataset.hpPrevPct) : pct;
  if (Number.isFinite(prevPct) && prevPct !== pct) {
    const deltaPct = Math.abs(prevPct - pct) / 100;
    const drainMs = Math.round(Math.max(260, Math.min(850, deltaPct * 900)));
    bar.style.setProperty("--battle-hp-drain-ms", `${drainMs}ms`);
  }
  bar.dataset.hpPrevPct = String(pct);
  bar.style.setProperty("--battle-stat", `${pct}%`);
  bar.dataset.hpState = hpBarState(pct);
}

/** 능력치 단계 변화(상승=빨강 위 셰브론 스윕, 하락=파랑 아래 셰브론 스윕) VFX 를 1회 재생한다. */
function checkStatStageSweep(node: HTMLElement, stages: BattleBattlerSnapshot["statStages"], defeated: boolean): void {
  const next: Record<string, number> = {};
  if (!defeated && stages) {
    for (const key of STAT_STAGE_KEYS) {
      const value = stages[key] ?? 0;
      if (value !== 0) next[key] = value;
    }
  }
  const prev = prevBattlerStages.get(node);
  prevBattlerStages.set(node, next);
  if (!prev || defeated) return;
  let delta = 0;
  for (const key of STAT_STAGE_KEYS) {
    const diff = (next[key] ?? 0) - (prev[key] ?? 0);
    if (diff !== 0) {
      delta = diff;
      break;
    }
  }
  if (delta === 0) return;
  node.querySelector(":scope > .battle-stage-sweep")?.remove();
  const sweep = document.createElement("span");
  sweep.className = "battle-stage-sweep";
  sweep.dataset.testid = "battle-stage-sweep";
  sweep.dataset.direction = delta > 0 ? "up" : "down";
  sweep.setAttribute("aria-hidden", "true");
  node.append(sweep);
  scheduleBattleTimer(() => sweep.remove(), 720);
}

/** 지닌 도구 발동 팝업 배지 + 링 VFX. */
function spawnHeldItemTriggerFx(field: HTMLElement, targetId: string, trigger: HeldItemTriggerMeta): void {
  const host = findBattlerNode(field, targetId)
    ?? field.parentElement?.querySelector<HTMLElement>(`.battle-party .battle-actor-status[data-record-id="${targetId}"]`);
  if (!host) return;
  host.querySelector(":scope > .battle-held-trigger-fx")?.remove();
  const fx = document.createElement("span");
  fx.className = "battle-held-trigger-fx";
  fx.dataset.testid = "battle-held-trigger-fx";
  fx.dataset.effectKind = trigger.effectKind;
  fx.setAttribute("aria-hidden", "true");
  const ringNode = document.createElement("span");
  ringNode.className = "battle-held-trigger-ring";
  const label = document.createElement("span");
  label.className = "battle-held-trigger-label";
  label.textContent = `◆ ${trigger.itemName}`;
  fx.append(ringNode, label);
  host.append(fx);
  scheduleBattleTimer(() => fx.remove(), 1200);
}

/** 보스 에이스 아스트랄 공명 각성 충격파 VFX. */
function spawnAstralResonanceBurst(node: HTMLElement, auraLabel?: string): void {
  node.querySelector(":scope > .battle-astral-burst")?.remove();
  const burst = document.createElement("span");
  burst.className = "battle-astral-burst";
  burst.dataset.testid = "battle-astral-burst";
  burst.setAttribute("aria-hidden", "true");
  if (auraLabel) {
    const tag = document.createElement("span");
    tag.className = "battle-astral-burst-label";
    tag.textContent = auraLabel;
    burst.append(tag);
  }
  node.append(burst);
  scheduleBattleTimer(() => burst.remove(), 1100);
}

/** 타임라인의 지닌 도구 발동(`heldItemTrigger`) 및 보스 에이스 공명(`acePhaseTrigger`) VFX 를 1회씩 재생한다. */
function syncTimelineSpecialJuice(field: HTMLElement, snapshot: BattleSnapshot): void {
  let seen = seenTimelineJuice.get(field);
  if (!seen) {
    seen = new Set<number>();
    seenTimelineJuice.set(field, seen);
  }
  for (const raw of snapshot.timeline) {
    const entry = raw as ExtendedBattleTimelineEntry;
    if (seen.has(entry.sequence)) continue;
    if (entry.heldItemTrigger && entry.targetId) {
      seen.add(entry.sequence);
      spawnHeldItemTriggerFx(field, entry.targetId, entry.heldItemTrigger);
    } else if (entry.acePhaseTrigger) {
      seen.add(entry.sequence);
      const target = findBattlerNode(field, entry.acePhaseTrigger.enemyId);
      if (target) {
        target.classList.add("is-astral-resonance");
        spawnAstralResonanceBurst(target, entry.acePhaseTrigger.auraLabel);
      }
    }
  }
}

export function syncBattleField(
  field: HTMLElement,
  snapshot: BattleSnapshot,
  feedback?: DamageFeedback,
  presentation?: BattleFieldPresentation,
): void {
  syncBackdrop(field, snapshot.backdropResourceId);
  syncWeatherBadge(field, presentation?.weather !== undefined ? presentation.weather ?? undefined : snapshot.weather);
  syncEnemyGroup(field, snapshot, presentation);
  syncActorGroup(field, snapshot, presentation);
  syncTimelineSpecialJuice(field, snapshot);
  if (feedback) showDamageFeedback(field, feedback);
}

/** 날씨 배지(쾌청·비·모래바람·싸라기눈 + 남은 차례)와 무대 날씨 VFX 오버레이(.battle-weather-stage-fx). 날씨가 없으면 걷는다. */
function syncWeatherBadge(field: HTMLElement, weather: { readonly kind: SkillWeatherKind; readonly turnsLeft: number } | undefined): void {
  const existing = field.querySelector<HTMLElement>(".battle-weather-badge");
  const existingFx = field.querySelector<HTMLElement>(".battle-weather-stage-fx");
  if (!weather) {
    existing?.remove();
    existingFx?.remove();
    return;
  }
  const badge = existing ?? document.createElement("span");
  if (!existing) {
    badge.className = "battle-weather-badge";
    badge.dataset.testid = "battle-weather-badge";
    badge.setAttribute("role", "status");
    field.append(badge);
  }
  badge.dataset.weather = weather.kind;
  badge.dataset.turnsLeft = String(weather.turnsLeft);
  badge.textContent = `${WEATHER_GLYPHS[weather.kind]} ${WEATHER_LABELS[weather.kind]} ${weather.turnsLeft}`;
  badge.setAttribute("aria-label", `날씨: ${WEATHER_LABELS[weather.kind]}, ${weather.turnsLeft}차례 남음`);

  const stageFx = existingFx ?? document.createElement("div");
  if (!existingFx) {
    stageFx.className = "battle-weather-stage-fx";
    stageFx.dataset.testid = "battle-weather-stage-fx";
    stageFx.setAttribute("aria-hidden", "true");
    field.append(stageFx);
  }
  stageFx.dataset.weather = weather.kind;
}

/** 원장이 있으면 원장의 HP/사망을, 없으면 스냅샷 값을 쓴다. 연출이 상태를 앞지르지 않게
 *  하는 단일 지점 — pose 도 원장 기준으로 보정한다(아직 안 죽었으면 dead 를 보여주지 않는다).
 *  calm(명령 화면)에서는 지난 액션의 attack/hit pose 를 idle/defend 로 되돌린다 —
 *  런타임의 lastActionResult 는 라운드가 끝나도 남기 때문(적 pose=attack 박제 결함). */
function presentedState(
  battler: BattleBattlerSnapshot,
  presentation: BattleFieldPresentation | undefined,
): { hp: number; defeated: boolean; pose: BattleBattlerSnapshot["pose"] } {
  const ledger = presentation?.ledger;
  const vitals = ledger?.vitalsFor(battler.id) ?? ledger?.vitalsFor(battler.recordId);
  let pose = battler.pose;
  if (presentation?.calm && (pose === "attack" || pose === "hit")) {
    pose = battler.defending ? "defend" : "idle";
  }
  // 스냅샷 pose 는 라운드 "마지막" 액션 기준이라 비트 중에는 엉뚱한 배틀러가 hit 로
  // 보일 수 있다 — 지금 재생 중인 impact 의 대상에게만 hit 를 준다.
  const beingHit = (presentation?.hitTargetId !== undefined
    && (presentation.hitTargetId === battler.id || presentation.hitTargetId === battler.recordId))
    || Boolean(presentation?.hitTargetIds?.some((id) => id === battler.id || id === battler.recordId));
  if (!vitals) {
    if (beingHit && !battler.defeated) pose = "hit";
    return { hp: battler.hp, defeated: battler.defeated, pose };
  }
  const defeated = vitals.defeated;
  if (!defeated && (pose === "dead" || beingHit)) pose = beingHit ? "hit" : "idle";
  if (defeated) pose = "dead";
  return { hp: vitals.hp, defeated, pose };
}

export function battlePartyStatus(snapshot: BattleSnapshot): HTMLElement {
  const group = partyStatusGroup(snapshot.actors, snapshot.battleFlow);
  syncPartyGaugeNode(group, snapshot);
  return group;
}

/** EXP 바: 평소엔 전투 시작 때 진행률. 결과 단계에서 승리 보상만큼 차고, 레벨이 오르면 끝까지 찬 뒤(바 전이 시간만큼 기다려)
 *  새 레벨과 그 구간 진행률로 바꾼다(전이 없이 즉시 — 3세대처럼 바가 비었다가 다시 차오른다). */
function syncExpBar(row: HTMLElement, actor: BattleBattlerSnapshot, snapshot: BattleSnapshot, presentation: BattleFieldPresentation | undefined): void {
  const bar = row.querySelector<HTMLElement>(".battle-actor-exp");
  if (!bar || !actor.monsterInstanceId) return;
  const progress = monsterExpBarProgress(snapshot, actor.monsterInstanceId);
  if (!progress) return;
  const filled = presentation?.resultShown === true && snapshot.result === "victory";
  if (!filled) {
    bar.style.setProperty("--battle-exp", `${progress.fromPct}%`);
    return;
  }
  if (row.dataset.expFilled === "true") return;
  row.dataset.expFilled = "true";
  bar.style.setProperty("--battle-exp", `${progress.toPct}%`);
  if (!progress.levelUp) return;
  scheduleBattleTimer(() => {
    row.dataset.expRolledLevel = String(progress.afterLevel);
    const level = row.querySelector(".battle-actor-level .battle-vital-value");
    if (level) level.textContent = isEmeraldMonsterStyle(store.getCurrent()) ? `${progress.afterLevel}` : ` ${progress.afterLevel}`;
    bar.dataset.expReset = "true";
    bar.style.setProperty("--battle-exp", "0%");
    void bar.offsetWidth;
    delete bar.dataset.expReset;
    bar.style.setProperty("--battle-exp", `${progress.afterPct}%`);
  }, 1300);
}

export function syncBattleParty(party: HTMLElement, snapshot: BattleSnapshot, presentation?: BattleFieldPresentation): void {
  // 파티 패널은 마운트 시 한 번만 만들어지고 호출자가 요소 참조를 쥐고 있다. 교대(멤버 교체)로
  // 스냅샷의 액터 집합과 DOM 행 집합이 어긋나면, 새로 들어온 액터의 행은 없어 스킵되고 빠져나간
  // 액터의 행은 마지막 클래스를 그대로 유지한다. 그 액터가 교대 직전 활성 액터였다면 파티에 없는
  // 셀에 `is-active-actor`(▼)가 박혀 있고 HP/MP 도 옛 값으로 굳는다. 그래서 집합이 다를 때만
  // partyStatusGroup 으로 행을 통째로 다시 만들어 갈아끼운다(battleFlow 는 스냅샷에서 얻는다).
  // 재구성 후 아래 갱신 루프가 activeActorId 하나에만 ▼ 를 붙이므로 활성 표식은 항상 하나다.
  // 집합이 같을 때는 절대 재생성하지 않는다 — 얼굴 노드의 Image 프로브가 매 틱 다시 돌면
  // 초상이 깜빡이고 프로브 요청이 폭증하기 때문이다.
  if (!partyRowsMatchSnapshot(party, snapshot)) {
    const rebuilt = partyStatusGroup(snapshot.actors, snapshot.battleFlow);
    party.replaceChildren(...Array.from(rebuilt.childNodes));
  }
  syncPartyGaugeNode(party, snapshot);
  syncPlayerPartyBalls(party, snapshot);
  for (const actor of snapshot.actors) {
    const row = party.querySelector<HTMLElement>(`.battle-actor-status[data-record-id="${actor.recordId}"]`);
    if (!row) continue;
    const level = row.querySelector(".battle-actor-level .battle-vital-value");
    // 에메랄드 상자는 「Lv9」 붙여 쓰기(actorStatusRow 와 같게) — 여기서 앞 공백을 다시 넣어 아군만 「Lv 9」로 상대 상자와 달랐다(아스트라 2026-10-23 VQA).
    if (level && actor.level !== undefined && !row.dataset.expRolledLevel) level.textContent = isEmeraldMonsterStyle(store.getCurrent()) ? `${actor.level}` : ` ${actor.level}`;
    syncExpBar(row, actor, snapshot, presentation);
    const presented = rollingVitals(actor, presentedState(actor, presentation), presentation);
    // 롤링 미터: 치명타를 맞고 미터가 아직 0 에 닿지 않은 아군. 스킨이 붉게 깜빡이게 그릴 수 있다.
    if (presented.dying) row.dataset.rollingHpDying = "true";
    else delete row.dataset.rollingHpDying;
    const hp = row.querySelector(".battle-actor-hp");
    if (hp) setVitalNode(hp, "hp", presented.hp, actor.maxHp);
    const mp = row.querySelector(".battle-actor-mp");
    if (mp) setVitalNode(mp, "mp", actor.mp, actor.maxMp);
    // 참조의 ▼ 표식 — 지금 명령을 입력받는 액터의 셀 위에 붙는다(실제 스냅샷 값).
    row.classList.toggle("is-active-actor", Boolean(snapshot.activeActorId) && actor.recordId === snapshot.activeActorId);
    const hpBar = row.querySelector<HTMLElement>(".battle-stat-bar-hp");
    if (hpBar) {
      const pct = hpPercent(presented.hp, actor.maxHp);
      syncHpBarMetrics(hpBar, pct);
      // 링 게이지 HUD(_glass-variants.css)는 얼굴 둘레를 HP 로 채운다 — 원은 행 단위 변수를 읽는다.
      row.style.setProperty("--battle-hp-pct", String(pct));
      row.dataset.hpState = hpBarState(pct);
    }
    const mpBar = row.querySelector<HTMLElement>(".battle-stat-bar-mp");
    if (mpBar) mpBar.style.setProperty("--battle-stat", `${hpPercent(actor.mp, actor.maxMp)}%`);
    const gaugePct = Math.max(0, Math.min(100, Math.round(actor.gauge)));
    const atbBar = row.querySelector<HTMLElement>(".battle-atb-bar");
    if (atbBar) atbBar.style.setProperty("--battle-atb", `${gaugePct}%`);
    row.style.setProperty("--battle-atb-pct", String(gaugePct));
    const atbValueNode = row.querySelector<HTMLElement>(".battle-atb-value");
    if (atbValueNode) atbValueNode.textContent = `${gaugePct}%`;
    syncResourceGauge(row, "limit", actor.limitGauge, LIMIT_GAUGE_MAX);
    syncResourceGauge(row, "resource2", actor.resource2, resource2MaxForHud());
    if (partyStatusRowsCarryIcons()) {
      // 이름 셀 안에 넣으면 rm2000 계열의 overflow:hidden + 고정 폭 열에 잘린다(실측:
      // 배지가 2px 조각으로만 보임) — 행의 직계 자식으로 달고 배치는 스킨 CSS 가 한다.
      syncStatusIcons(row, { ...actor, defeated: presented.defeated, stateIds: presentedStateIds(actor, presentation), statStages: presentedStatStages(actor, presentation) });
    }
    let strictOrder = row.querySelector<HTMLElement>(".battle-strict-order");
    if (snapshot.battleFlow === "strict") {
      if (!strictOrder) {
        strictOrder = document.createElement("span");
        strictOrder.className = "battle-strict-order";
        row.append(strictOrder);
      }
      const pendingIndex = snapshot.strictPendingActorIds.indexOf(actor.recordId);
      strictOrder.textContent = snapshot.strictQueuedActorIds.includes(actor.recordId)
        ? "입력 완료"
        : pendingIndex >= 0 ? `대기 ${pendingIndex + 1}` : "행동 불가";
    } else {
      strictOrder?.remove();
    }
    row.classList.toggle("defeated", presented.defeated);
  }
}

/** 포켓몬식 아군 6볼 파티 표시줄 — 현재 출전 + 대기 동료의 건강/상태/기절/빈칸 상태를 한눈에 보여준다. */
function syncPlayerPartyBalls(party: HTMLElement, snapshot: BattleSnapshot): void {
  const project = store.getCurrent();
  const existing = party.querySelector<HTMLElement>(":scope > .battle-player-balls");
  if (project.system.battleUiStyle !== "pokemon" || project.system.monsterCollection !== true) {
    existing?.remove();
    return;
  }
  const allMembers = [...snapshot.actors, ...snapshot.reserveActors].slice(0, 6);
  const states: string[] = [];
  for (let i = 0; i < 6; i++) {
    const member = allMembers[i];
    if (!member) states.push("empty");
    else if (member.defeated || member.hp <= 0) states.push("fainted");
    else if (member.stateIds.length > 0) states.push("status");
    else states.push("alive");
  }
  const strip = existing ?? document.createElement("div");
  if (!existing) {
    strip.className = "battle-party-balls battle-player-balls";
    strip.dataset.testid = "battle-player-balls";
    strip.setAttribute("aria-label", "내 파티 상태");
    party.append(strip);
  }
  const sig = states.join(",");
  if (strip.dataset.ballSig === sig) return;
  strip.dataset.ballSig = sig;
  strip.replaceChildren(
    ...states.map((state) => {
      const orb = document.createElement("span");
      orb.className = "battle-party-ball";
      orb.dataset.ballState = state;
      return orb;
    }),
  );
}

/** 스냅샷의 액터 recordId 집합과 현재 DOM 행의 recordId 집합이 같은지 비교한다.
 *  다르면 교대 등으로 파티 구성이 바뀐 것이므로 파티 패널을 재구성해야 한다. */
function partyRowsMatchSnapshot(party: HTMLElement, snapshot: BattleSnapshot): boolean {
  const snapshotIds = new Set(snapshot.actors.map((actor) => actor.recordId));
  const rows = party.querySelectorAll<HTMLElement>(".battle-actor-status[data-record-id]");
  if (rows.length !== snapshotIds.size) return false;
  for (const row of rows) {
    if (!snapshotIds.has(row.dataset.recordId ?? "")) return false;
  }
  return true;
}

/** 트룹/시스템에서 지정한 배경을 스킨 기본 배경보다 우선한다.
 *  트룹 배경이 없으면 스킨 기본 배경으로 폴백한다. */
function effectiveBackdropId(resourceId: string | undefined): string | undefined {
  // 옛 배경 id(은퇴 스킨·숲 레퍼런스·EasyRPG 하늘)는 도트 겹 배경으로, 포켓몬은 GBA 줄무늬 바닥으로 돌린다.
  const id = normalizeBattleFieldBackgroundId(resourceId) ?? activeSkin().defaultBackdropResourceId;
  return id && activeSkin().id === "pokemon" ? pokemonBattleBackdropId(id) : id;
}

function syncBackdrop(field: HTMLElement, resourceId: string | undefined): void {
  const backdrop = field.querySelector<HTMLElement>("[data-testid='battle-backdrop']");
  if (!backdrop) return;
  // 필드 스냅샷 배경은 전투 이벤트가 배경을 바꾸기(changeBattleback) 전까지 유지한다.
  if (backdrop.dataset.backdropSource === "field") {
    if ((resourceId ?? "") === (backdrop.dataset.fieldBaseResourceId ?? "")) return;
    delete backdrop.dataset.backdropSource;
    delete backdrop.dataset.backdropResourceId;
  }
  const effectiveId = effectiveBackdropId(resourceId);
  if (effectiveId && backdrop.dataset.backdropResourceId !== effectiveId) {
    backdrop.dataset.backdropResourceId = effectiveId;
    const url = resolveAssetResourceUrl(effectiveId, { project: store.getCurrent() });
    paintBackdropImage(backdrop, effectiveId, url);
    syncSceneBackdropVar(field);
    if (activeSkin().scenery === "layered") {
      const project = store.getCurrent();
      void import("@/player/battleScenery").then(({ syncBattleScenery }) => {
        if (backdrop.isConnected) syncBattleScenery(backdrop, project, backdrop.dataset.backdropResourceId);
      });
    }
  }
}

/** 전투 배경을 필드 화면 스냅샷(system.battleBackdrop === "field")으로 갈아끼운다. 스킨 그라데이션은 얻지 않는다 —
 *  같은 화면이 그대로 이어져야 제자리 전투로 읽힌다. baseResourceId 는 런타임이 고른 배경(바뀌면 이벤트가 바꾼 것). */
export function applyFieldBackdrop(field: HTMLElement, url: string, baseResourceId: string | undefined): void {
  const backdrop = field.querySelector<HTMLElement>("[data-testid='battle-backdrop']");
  if (!backdrop) return;
  backdrop.dataset.backdropSource = "field";
  backdrop.dataset.fieldBaseResourceId = baseResourceId ?? "";
  // 필드 스냅샷은 지금 보이던 화면 그대로다 — 트룹 배경 움직임을 얹지 않는다.
  clearBattleBackdropMotion(backdrop);
  delete backdrop.dataset.backdropFallback;
  backdrop.style.backgroundImage = `url("${url}")`;
  backdrop.style.backgroundSize = "cover";
  backdrop.style.backgroundPosition = "center";
  syncSceneBackdropVar(field);
}

/** 필드의 배경 그림을 씬 루트(.battle-scene)에 `--battle-backdrop-url` 로 비춘다.
 *  스킨 CSS 가 HUD 띠 뒤에 같은 그림을 흐리게 이어 그릴 수 있게(rm2000: `.battle-scene::before`).
 *  필드는 1행만 차지하고 overflow:hidden 이라 필드 안의 요소로는 HUD 띠까지 닿을 수 없고,
 *  형제(카드)들은 필드의 인라인 스타일을 읽을 수 없다 — 루트 변수가 유일한 통로다.
 *  아직 루트에 붙지 않은 필드(생성 직후)면 아무것도 하지 않으므로 마운트 뒤 한 번 더 부른다. */
export function syncSceneBackdropVar(field: HTMLElement): void {
  const scene = field.parentElement;
  if (!scene || !scene.classList.contains("battle-scene")) return;
  const image = field.querySelector<HTMLElement>("[data-testid='battle-backdrop']")?.style.backgroundImage ?? "";
  if (image && image !== "none") scene.style.setProperty("--battle-backdrop-url", image);
  else scene.style.removeProperty("--battle-backdrop-url");
}

function syncEnemyGroup(field: HTMLElement, snapshot: BattleSnapshot, presentation?: BattleFieldPresentation): void {
  const group = field.querySelector(".battle-enemy-group");
  if (!group) return;
  if (!presentation?.retainDepartedEnemies) {
    const currentIds = new Set(snapshot.enemies.map((enemy) => enemy.id));
    for (const node of group.querySelectorAll<HTMLElement>(":scope > .battle-enemy")) {
      if (!currentIds.has(node.dataset.testid ?? "")) node.remove();
    }
  }
  // 위치를 재기 전에 단다 — 큰 보스 전투는 무대 위 여백(--battle-stage-inset-top)이 바뀌어 적 무리 상자 위끝이 달라진다.
  syncBigBossScene(field, group as HTMLElement, Boolean(presentation?.onField));
  const onFieldPositions = onFieldEnemyPositions(group as HTMLElement, snapshot, presentation?.onField);
  // 쓰기 전에 한 번에 읽는다(적마다 읽고 쓰면 레이아웃을 적 수만큼 다시 계산한다).
  const persistentPlates = hasPersistentEnemyPlates(field);
  const plateFloors = presentation?.onField || !persistentPlates ? undefined : enemyPlateFloors(field, group as HTMLElement, snapshot);
  const seated = onFieldPositions
    ? undefined
    : bigSheetSeats(field, group as HTMLElement, snapshot, resolveEnemyRowPositions(snapshot, snapshot.enemies), plateFloors).map((pos, index) => {
      const floor = plateFloors?.get(snapshot.enemies[index]!.id);
      return floor !== undefined && pos.y > floor ? { x: pos.x, y: floor } : pos;
    });
  const positions = onFieldPositions ?? spreadRetroEnemyRow(group as HTMLElement, snapshot, seated!, persistentPlates);
  for (const [index, enemy] of snapshot.enemies.entries()) {
    let node = group.querySelector<HTMLElement>(`[data-testid="${enemy.id}"]`);
    const form = presentedForm(enemy, presentation);
    if (node && (node.dataset.battleForm ?? "") !== (form ?? "")) {
      // 변신: 그림이 바뀌면 이 적 노드만 새로 만든다.
      const next = enemyButton({ ...enemy, transformResourceId: form }, snapshot, index, positions[index]);
      next.classList.add("battle-enemy-transformed");
      node.replaceWith(next);
      node = next;
    }
    if (!node) {
      group.append(enemyButton(enemy, snapshot, index, positions[index]));
      node = group.querySelector<HTMLElement>(`[data-testid="${enemy.id}"]`);
    }
    if (!node) continue;
    syncEnemyNode(node, enemy, snapshot, presentation);
    // 필드 위 전투는 심볼 발밑이 곧 자리다 — 큰 적을 전장 안으로 밀어 넣는 보정을 하지 않는다.
    // 이름·HP 이름표가 전장 아래(명령 창 뒤)로 잘리지 않게 그만큼 적을 올린다. 큰 시트의 맞춤도 이 바닥을 넘지 않는다.
    const floor = plateFloors?.get(enemy.id);
    const fitted = presentation?.onField ? positions[index]! : fitBattleEnemy(field, node, positions[index], floor);
    const position = floor !== undefined && fitted.y > floor ? { x: fitted.x, y: floor } : fitted;
    if (presentation?.onField) fitNodeToFieldSprite(node, ".battle-enemy-image", presentation.onField, index);
    // 옮겨진 적: 새 좌표로 미끄러지게 이동 시간을 노드에 싣는다(01-scene-base.css 의 left/top 트랜지션).
    if (enemy.moved && node.dataset.battleMoveSequence !== String(enemy.moved.sequence)) {
      node.dataset.battleMoveSequence = String(enemy.moved.sequence);
      node.style.setProperty("--battle-move-ms", `${enemy.moved.durationMs}ms`);
    }
    positionBattleNode(node, position.x, position.y);
    node.style.setProperty("--battle-depth", String(1 + Math.round(position.y / 16)));
  }
}

/**
 * 도트 측면: 진형 자리를 실제 그림 상자로 벌린다(battle-feel r3, battlerPlacements.spreadEnemyFormation).
 * 상자 = 시트 칸의 대기 포즈 불투명 범위(battleContactBounds) × 그림의 레이아웃 크기. 화면 px 를 저작 단위(320×160)로
 * 옮기는 비율은 그룹 상자에서 잰다 — 무대 폭·정수 zoom 이 무엇이든 같은 식이다. 레이아웃 크기(offsetWidth)만 읽어
 * 피격·숨쉬기 애니메이션에 흔들리지 않고, 같은 적·같은 그룹 크기면 그룹에 적어 둔 값을 다시 쓴다.
 * 그림이 아직 없는 적(새로 생긴 노드)은 다음 동기화에서 잰다. 옮겨진 적(moved)은 손대지 않는다.
 */
/** 전투 꾸미기가 적 이름표·HP 를 상시 표시하는지(대상 고르기 일시 툴팁은 진형 계산에서 제외한다). */
function hasPersistentEnemyPlates(scope: HTMLElement): boolean {
  const scene = scope.closest<HTMLElement>(".battle-scene");
  return scene?.dataset.lookNames === "on" || scene?.dataset.lookEnemyHp === "on";
}

/** 아군 첫째 자리(x=222) 왼쪽 경계 — 화면 폭·zoom 이 작아도 적 상자가 아군 스프라이트를 덮지 않는 최대 x. */
function retroEnemyMaxX(unitX: number): number {
  return Math.max(164, Math.min(206, Math.round(222 - 40 / unitX)));
}

/** 적 이름표(.battle-enemy-chrome)의 아래끝이 발 기준점에서 몇 저작 단위(160 = 전장 높이) 아래인가. 노드마다 한 번 재고 적어 둔다. */
function enemyPlateDrop(node: HTMLElement, unitY: number): number | undefined {
  const cached = node.dataset.plateDropPx;
  if (cached !== undefined) return Number(cached) / unitY;
  const chrome = node.querySelector<HTMLElement>(".battle-enemy-chrome");
  const height = node.offsetHeight;
  if (!chrome || chrome.offsetParent !== node || !(chrome.offsetHeight > 0) || !(height > 0)) return undefined;
  const dropPx = chrome.offsetTop + chrome.offsetHeight - height;
  node.dataset.plateDropPx = String(dropPx);
  return dropPx / unitY;
}

/**
 * 적마다 발 기준점 y 의 상한(저작 단위). 이름표 아래끝이 전장의 보이는 아래끝 4px 위에 오게 한다.
 * 진형이 아래쪽 줄에 둔 적은 이름·HP 가 명령 창 뒤로 잘렸다(이세계 고딩 첫인상 리뷰 2026-10-30, 「매운 슬라임」 HP).
 * 이름표가 없거나 아직 그려지지 않은 적은 다음 동기화에서 잰다.
 */
function enemyPlateFloors(field: HTMLElement, group: HTMLElement, snapshot: BattleSnapshot): Map<string, number> | undefined {
  const groupRect = group.getBoundingClientRect();
  const fieldRect = field.getBoundingClientRect();
  if (!(groupRect.height > 0 && fieldRect.height > 0)) return undefined;
  const unitY = group.offsetHeight / 160;
  if (!(unitY > 0)) return undefined;
  const scale = groupRect.height / group.offsetHeight;
  const visibleBottom = (Math.min(fieldRect.bottom, groupRect.bottom) - groupRect.top) / scale / unitY;
  const floors = new Map<string, number>();
  for (const enemy of snapshot.enemies) {
    const node = group.querySelector<HTMLElement>(`[data-testid="${enemy.id}"]`);
    const drop = node ? enemyPlateDrop(node, unitY) : undefined;
    if (drop === undefined) continue;
    floors.set(enemy.id, visibleBottom - drop - 4 / unitY);
  }
  return floors;
}

/** 큰 보스 전투의 기준: 도트 시트 칸이 이 값 이상인 적이 하나라도 있으면 씬에 `data-battle-big-boss` 를 단다. */
export const BIG_BOSS_PIXEL_CELL = 128;

/**
 * 큰 보스 전투 표식. 칸 128 이상 시트의 보스는 윗창 아래에 맞추면 131 무대 px 안팎으로 눌리고 머리가 창 뒤로 들어갔다
 * (1440×900 실측, 숯덩이 골렘 공격·달빛의 용 대기). 표식이 있으면 _retro2003.css 가 무대 위 여백을 윗창 자리까지 줄이고,
 * 윗창은 예전처럼 필드 위에 떠서 글이 있을 때만 보인다. 필드 위 전투(onField)는 심볼 자리에 서므로 달지 않는다.
 */
function syncBigBossScene(field: HTMLElement, group: HTMLElement, onField: boolean): void {
  const scene = field.closest<HTMLElement>(".battle-scene");
  if (!scene) return;
  const big = !onField && [...group.querySelectorAll<HTMLElement>(":scope > .battle-enemy[data-pixel-enemy-cell]")]
    .some((node) => Number(node.dataset.pixelEnemyCell) >= BIG_BOSS_PIXEL_CELL);
  if (big) {
    if (scene.dataset.battleBigBoss !== "true") scene.dataset.battleBigBoss = "true";
  } else if (scene.dataset.battleBigBoss !== undefined) delete scene.dataset.battleBigBoss;
}

/**
 * 큰 도트 시트 적(칸 128 이상)만 진형 전에 맞춤 뒤 자리로 옮긴다(battleEnemyFit.bigSheetSeat). 다른 적이 함께 있으면 큰 적은 뒷줄 왼쪽 끝에 서고,
 * 나머지는 진형 모양 그대로 함께 오른쪽으로 밀어 큰 상자를 비킨다 — 진형 벌리기(spreadEnemyFormation)는 무게중심을 지키려다
 * 보스를 작은 적 사이에 끼워 겹치고 슬라임을 전장 밖으로 밀었다(1440×900 실측). 큰 적이 없으면 자리를 그대로 돌려준다.
 */
function bigSheetSeats(field: HTMLElement, group: HTMLElement, snapshot: BattleSnapshot, positions: readonly { x: number; y: number }[], plateFloors: Map<string, number> | undefined): readonly { x: number; y: number }[] {
  const nodes = snapshot.enemies.map((enemy) => group.querySelector<HTMLElement>(`[data-testid="${enemy.id}"]`));
  const big = snapshot.enemies.map((enemy, index) => {
    const node = nodes[index], seat = positions[index];
    return node && seat && !enemy.moved ? bigSheetSeat(field, node, seat, plateFloors?.get(enemy.id)) : undefined;
  });
  if (!big.some(Boolean)) return positions;
  const next = positions.map((p, index) => { const placed = big[index]; return placed ? { x: placed.x, y: placed.y } : { ...p }; });
  const others = next.map((_, index) => index).filter((index) => !big[index] && nodes[index] && !snapshot.enemies[index]!.moved);
  if (others.length === 0) return next;
  const unitX = group.offsetWidth / 320;
  if (!(unitX > 0)) return next;
  let wall = -Infinity;
  for (const [index, placed] of big.entries()) {
    if (!placed) continue;
    next[index]!.x = placed.leftmost;
    wall = Math.max(wall, placed.leftmost + placed.half);
  }
  const halves = others.map((index) => (nodes[index]!.querySelector<HTMLElement>(".battle-enemy-image")?.offsetWidth ?? 0) / 2 / unitX);
  const lo = Math.min(...others.map((index, k) => next[index]!.x - halves[k]!));
  const hi = Math.max(...others.map((index, k) => next[index]!.x + halves[k]!));
  // 진형 벌리기의 오른쪽 한계(아군 앞)를 넘지 않는 만큼만 민다. 모자라면 남은 겹침은 진형 벌리기가 푼다.
  const shift = Math.max(0, Math.min(wall + 2 - lo, retroEnemyMaxX(unitX) - hi));
  for (const index of others) next[index]!.x += shift;
  return next;
}

function spreadRetroEnemyRow(
  group: HTMLElement,
  snapshot: BattleSnapshot,
  positions: readonly { x: number; y: number }[],
  persistentPlates = hasPersistentEnemyPlates(group),
): readonly { x: number; y: number }[] {
  if (activeSkin().motionStyle !== "retro" || positions.length < 2 || snapshot.enemies.some((enemy) => enemy.moved)) return positions;
  const width = group.offsetWidth;
  const height = group.offsetHeight;
  if (!(width > 0 && height > 0)) return positions;
  const unitX = width / 320;
  const unitY = height / 160;
  const maxX = retroEnemyMaxX(unitX);
  const key = `${width}x${height}|${persistentPlates ? 1 : 0}|${maxX}|${snapshot.enemies.map((enemy, i) => `${enemy.id}@${positions[i]?.x},${positions[i]?.y}`).join(";")}`;
  if (group.dataset.formationKey === key && group.dataset.formation) {
    try { return JSON.parse(group.dataset.formation) as { x: number; y: number }[]; } catch { /* 다시 잰다 */ }
  }
  let complete = true;
  const boxes = snapshot.enemies.map((enemy): FormationBox | undefined => {
    const image = group.querySelector<HTMLElement>(`[data-testid="${enemy.id}"] .battle-enemy-image`);
    const w = image?.offsetWidth ?? 0;
    const h = image?.offsetHeight ?? 0;
    if (!image || !(w > 0 && h > 0)) { complete = false; return undefined; }
    const url = image.style.getPropertyValue("--pixel-enemy-url") || image.getAttribute("src") || undefined;
    // 등록되지 않은 그림(업로드)은 칸 전체를 상자로 본다.
    const [l, t, r, b] = battleContactBounds(url, "idle") ?? [0, 0, 1, 1];
    const sprite = { left: (l - 0.5) * w / unitX, right: (r - 0.5) * w / unitX, top: -(1 - t) * h / unitY, bottom: -(1 - b) * h / unitY };
    if (!persistentPlates) return sprite;
    // 이름표도 상자에 넣는다 — 뒷줄 적의 이름표가 앞줄 적 그림 위에 얹혔다(이세계 고딩 첫인상 리뷰 2026-10-30, 「말랑 슬라임 1」).
    const node = image.closest<HTMLElement>(".battle-enemy");
    const chrome = node?.querySelector<HTMLElement>(".battle-enemy-chrome");
    const drop = node ? enemyPlateDrop(node, unitY) : undefined;
    // 이름표 높이를 아직 못 쟀으면(drop 미정) 그림 상자만으로 벌린 결과를 굳히지 않는다 — 그 자리가 캐시에 남아 이름표 모서리가
    // 서로 겹친 채 굳었다(1.36 VQA #29, 1.35 #24).
    if (chrome && drop === undefined) complete = false;
    if (!chrome || drop === undefined) return sprite;
    // 이름표는 scale(필드 위 전투 최대 2.2배)이 걸릴 수 있어 offsetWidth 만으로는 좁게 잰다.
    const plateScale = Number.parseFloat(chrome.style.scale) || 1;
    const half = (chrome.offsetWidth * plateScale) / 2 / unitX;
    return { left: Math.min(sprite.left, -half), right: Math.max(sprite.right, half), top: sprite.top, bottom: Math.max(sprite.bottom, drop) };
  });
  // 이름표가 상자에 들어가면 같은 줄 겹침 허용폭을 없앤다 — 그림은 가장자리가 투명해 조금 겹쳐도 되지만 이름표 판은 모서리째 겹쳐 보인다.
  const withPlates = persistentPlates && snapshot.enemies.some((enemy) => group.querySelector<HTMLElement>(`[data-testid="${enemy.id}"]`)?.dataset.plateDropPx !== undefined);
  const spread = spreadEnemyFormation(positions, boxes, withPlates ? { maxX, allowed: 0 } : { maxX });
  if (complete) {
    group.dataset.formationKey = key;
    group.dataset.formation = JSON.stringify(spread);
  }
  return spread;
}

/* 옛 `alignEnemyFeetToAuthoredY` 가 여기 있었다.
 *
 * 저작 y 를 스프라이트의 **발**로 읽히게 하려고 (node.bottom − image.bottom) 을 실측해
 * 노드 top 에 더했다. 전제는 "노드 높이는 불변" 이었는데, 적 HUD 를 펼치고 접을 때마다
 * 높이가 변해서 전제가 깨졌다 — 그래서 몬스터가 흰 HUD 박스에 따라 눈에 보이게 튀었다.
 * 이제 이름·HUD 를 `.battle-enemy-chrome` 으로 흐름에서 빼내 노드 높이 = 스프라이트 높이가
 * 되므로, 실측 보정 자체가 필요 없다. CSS 의 `--battle-enemy-label-drop` 도 함께 지웠다. */

function syncActorGroup(field: HTMLElement, snapshot: BattleSnapshot, presentation?: BattleFieldPresentation): void {
  const group = field.querySelector<HTMLElement>(".battle-actor-group");
  if (!group) return;
  // 전열이 바뀌면(포켓몬식 교체) 스프라이트 집합을 다시 만든다. 예전엔 마운트 때 1회만
  // 만들고 기존 노드만 갱신해서, 교체 뒤에도 필드에는 이전 몬스터가 서 있었다(2026-09-14 실측).
  if (group.dataset.hidden !== "true") {
    const place = BATTLER_PLACEMENTS[activeSkin().id];
    const shown = place.partyMax ? snapshot.actors.slice(0, place.partyMax) : snapshot.actors;
    const wanted = shown.map((actor) => `battle-actor-${actor.recordId}`);
    const present = [...group.querySelectorAll<HTMLElement>(".battle-actor")].map((node) => node.dataset.testid ?? "");
    if (wanted.join("|") !== present.join("|")) {
      const rebuilt = actorSpriteGroup(snapshot.actors);
      group.replaceChildren(...rebuilt.childNodes);
      for (const node of group.querySelectorAll<HTMLElement>(".battle-actor")) node.classList.add("battle-actor-switched-in");
    }
  }
  if (presentation?.onField) placeOnFieldActors(group, presentation.onField);
  for (const [index, actor] of snapshot.actors.entries()) {
    let node = group.querySelector<HTMLElement>(`[data-testid="battle-actor-${actor.recordId}"]`);
    if (!node) continue;
    // 변신(transformResourceId)이 바뀌면 그 배우 노드만 새 그림으로 다시 만든다(연기 펑 클래스).
    // 무기를 바꿔 전투 시트가 달라졌을 때도(battleWeaponSheet.ts — 창을 들면 창 시트) 그 배우 노드만 다시 만든다. 다음 자세부터 새 그림이다.
    const form = presentedForm(actor, presentation);
    const formChanged = (node.dataset.battleForm ?? "") !== (form ?? "");
    if (formChanged || (node.dataset.battleSheet ?? "") !== (actor.battleCharacterResourceId ?? "")) {
      const shownCount = group.querySelectorAll(".battle-actor").length;
      const next = actorNode({ ...actor, transformResourceId: form }, index, shownCount);
      if (formChanged) next.classList.add("battle-actor-transformed");
      node.replaceWith(next);
      node = next;
    }
    const targetable = snapshot.targetSelection?.side === "actor" && snapshot.targetSelection.targetIds.some((id) => id === actor.id || id === actor.recordId);
    const selected = snapshot.targetSelection?.side === "actor" && (snapshot.targetSelection.selectedTargetId === actor.id || snapshot.targetSelection.selectedTargetId === actor.recordId);
    node.classList.toggle("battle-target-candidate", targetable);
    node.classList.toggle("battle-target-selected", selected);
    node.classList.toggle("is-active-actor", Boolean(snapshot.activeActorId) && actor.recordId === snapshot.activeActorId);
    node.dataset.battleTargetable = targetable ? "true" : "false";
    if (targetable) {
      const targetId = snapshot.targetSelection?.targetIds.find((id) => id === actor.id || id === actor.recordId);
      if (targetId) node.dataset.battleTargetId = targetId;
    } else {
      delete node.dataset.battleTargetId;
    }
    node.setAttribute("aria-selected", selected ? "true" : "false");
    const brackets = node.querySelector<HTMLElement>(".battle-target-brackets");
    if (selected && !brackets) {
      const next = document.createElement("span");
      next.className = "battle-target-brackets";
      next.dataset.testid = "battle-target-brackets";
      next.setAttribute("aria-hidden", "true");
      node.append(next);
    } else if (!selected) {
      brackets?.remove();
    }
    const ledgerState = presentedState(actor, presentation);
    const presented = { ...ledgerState, defeated: rollingVitals(actor, ledgerState, presentation).defeated };
    // 쓰러지는 중인 아군은 아직 dead 포즈로 눕지 않는다.
    if (!presented.defeated && presented.pose === "dead") presented.pose = "hit";
    node.classList.toggle("defeated", presented.defeated);
    node.dataset.battlerWeak = String(presented.hp > 0 && presented.hp <= actor.maxHp / 4);
    node.dataset.battlerDefending = String(actor.defending);
    applyBattlerPose(node, presented.pose);
    // KO 배지는 연출 원장(presented)을 따른다 — 스냅샷은 명령 즉시 해결돼 타격 연출 전에 이미 죽어 있다.
    const actorStages = presentedStatStages(actor, presentation);
    syncStatusIcons(node, { ...actor, defeated: presented.defeated, stateIds: presentedStateIds(actor, presentation), statStages: actorStages });
    checkStatStageSweep(node, actorStages, presented.defeated);
    syncBattleAura(node, presented.defeated ? [] : presentedStateIds(actor, presentation));
    syncChargeMark(node, presented.defeated ? undefined : actor.charging);
    syncGimmickMarks(node,presented.defeated?[]:actor.gimmicks??[]);
  }
}

function syncEnemyNode(node: HTMLElement, enemy: BattleBattlerSnapshot, snapshot: BattleSnapshot, presentation?: BattleFieldPresentation): void {
  const presented = presentedState(enemy, presentation);
  const targetable = snapshot.targetSelection?.side === "enemy" && snapshot.targetSelection.targetIds.includes(enemy.id);
  const selected = snapshot.targetSelection?.side === "enemy" && snapshot.targetSelection.selectedTargetId === enemy.id;
  node.classList.toggle("battle-target-candidate", targetable);
  node.classList.toggle("battle-target-selected", selected);
  // 쓰러지는 순간(살아 있음 → 격파) 조각을 한 번 뿌린다. 이후 동기화에서는 다시 뿌리지 않는다.
  // 저작한 쓰러짐 연출(collapseEffect)이 있으면 그것이 조각을 대신한다. 도트 측면 스킨은 막타 순간에 이미
  // defeated 를 달아 두므로(retroDamage) 클래스가 있어도 연출 시작은 다시 묻는다 — 한 번만 시작한다.
  if (presented.defeated) {
    const authored = beginEnemyCollapse(node);
    if (!authored && !node.classList.contains("defeated")) spawnDeathShards(node);
  }
  node.classList.toggle("defeated", presented.defeated);
  // 결투 항복(TroopDuelRules.yieldAtPercent): 걷기 칩은 정면 가운데 칸으로 무릎 꿇고(paintWalkChipBattler), 그림 적은 멈추고 살짝 어두워진다.
  const yielded = enemy.yielded === true && !presented.defeated;
  if (yielded) node.dataset.battleYielded = "true";
  else delete node.dataset.battleYielded;
  // 16칸 도트 시트의 weak(HP 25% 이하 대기)·guard(방어 중) 칸이 읽는다(retroPixelEnemyCell). 아군 노드와 같은 이름·문턱.
  node.dataset.battlerWeak = String(presented.hp > 0 && presented.hp <= enemy.maxHp / 4);
  node.dataset.battlerDefending = String(enemy.defending);
  // 막기(16칸 guard 칸으로 맞기): 방어 명령 중이거나 방어를 올리는 상태(단단해지기류)가 걸려 있을 때. 적은 방어 명령이 없어 상태가 주 경로다.
  const states = store.getCurrent().database.states;
  const shownStateIds = presentedStateIds(enemy, presentation);
  node.dataset.battlerGuarded = String(enemy.defending || shownStateIds
    .some((id) => (states.find((state) => state.id === id)?.runtimeEffects?.defenseMultiplier ?? 1) > 1));
  // 20칸(5×4) 시트의 stunned 칸: 행동을 막거나 게이지를 얼리는 상태(battleStates.canBattlerAct 와 같은 기준)가 걸려 있을 때. 이름·id 로 판단하지 않는다.
  node.dataset.battlerRestricted = String(shownStateIds.some((id) => {
    const record = states.find((state) => state.id === id);
    if (!record) return false;
    const behavior = stateBehavior(record);
    return behavior.restrictsAction === true || behavior.freezesGauge === true;
  }));
  node.dataset.battlerEnraged = String(presented.hp > 0 && presented.hp <= enemy.maxHp / 2);
  applyBattlerPose(node, presented.pose);
  if (!node.dataset.walkChipBattler) {
    const image = node.querySelector<HTMLElement>(".battle-enemy-image");
    if (image) {
      image.style.animationPlayState = yielded ? "paused" : "";
      image.style.filter = yielded ? "brightness(0.82)" : "";
    }
  }
  node.dataset.battleTargetable = targetable ? "true" : "false";
  if (targetable) node.dataset.battleTargetId = enemy.id;
  else delete node.dataset.battleTargetId;
  if (node instanceof HTMLButtonElement) {
    node.disabled = enemy.defeated || !targetable;
  }
  const existingBrackets = node.querySelector<HTMLElement>(".battle-target-brackets");
  if (selected && !existingBrackets) {
    const brackets = document.createElement("span");
    brackets.className = "battle-target-brackets";
    brackets.dataset.testid = "battle-target-brackets";
    brackets.setAttribute("aria-hidden", "true");
    node.append(brackets);
  } else if (!selected) {
    existingBrackets?.remove();
  }
  if (!node.querySelector(".battle-enemy-hud")) {
    // chrome 겹 안에 넣는다 — 노드 직계로 붙이면 흐름 높이가 늘어 발 위치가 흔들린다.
    (node.querySelector<HTMLElement>(".battle-enemy-chrome") ?? node).append(enemyHpHud(enemy));
  }
  // 보스 HP 숨김(EnemyRecord.hideHp): HP·MP 막대와 숫자를 아예 떼어 낸다 — 스킨·룩 CSS 가 무엇을 펼치든 보이지 않는다.
  const hideHp = enemyHidesHp(store.getCurrent(), enemy.recordId);
  if (hideHp) {
    node.dataset.hideHp = "true";
    for (const part of node.querySelectorAll(".battle-enemy-hp-bar, .battle-enemy-mp-bar, .battle-enemy-hp-text")) part.remove();
  }
  // 한 번이라도 피해를 입은 적은 HP 를 계속 보여준다.
  //
  // rm2000 스킨은 원작 고증을 이유로 적 HUD 를 targetSelect 중 선택된 적에게만 펼쳤다.
  // 그 결과 "한 방 더면 죽는다" 는 판단이 구조적으로 불가능해 모든 턴이 같은 무게가
  // 됐다. 아직 안 때린 적은 그대로 감추고(정보 수집도 플레이다), 때린 순간부터 남은
  // 체력을 노출한다. CSS 가 [data-battle-hp-revealed="true"] 로 HUD 를 펼친다.
  node.dataset.battleHpRevealed = !hideHp && (presented.hp < enemy.maxHp || enemy.scanned) ? "true" : "false";
  const hpText = node.querySelector<HTMLElement>(".battle-enemy-hp-text");
  if (hpText) hpText.textContent = `${presented.hp}/${enemy.maxHp}`;
  const hpBar = node.querySelector<HTMLElement>(".battle-enemy-hp-bar");
  if (hpBar) syncHpBarMetrics(hpBar, hpPercent(presented.hp, enemy.maxHp));
  const mpBar = node.querySelector<HTMLElement>(".battle-enemy-mp-bar");
  if (mpBar) mpBar.style.setProperty("--battle-stat", `${hpPercent(enemy.mp, enemy.maxMp)}%`);
  const atbBar = node.querySelector<HTMLElement>(".battle-enemy-atb-bar");
  if (atbBar) atbBar.style.setProperty("--battle-stat", `${clampGauge(enemy.gauge)}%`);
  // 보스 에이스 아스트랄 공명 오라 클래스 유지
  const extEnemy = enemy as ExtendedBattleBattlerSnapshot;
  const hasAceResonance = !presented.defeated && Boolean(
    extEnemy.astralResonance
    || snapshot.timeline.some((raw) => (raw as ExtendedBattleTimelineEntry).acePhaseTrigger?.enemyId === enemy.id),
  );
  node.classList.toggle("is-astral-resonance", hasAceResonance);
  // KO 배지는 연출 원장(presented)을 따른다 — 스냅샷은 명령 즉시 해결돼 타격 연출 전에 이미 죽어 있다
  // (실측: 불꽃이 닿기 전 「KO 74/144」 가 떴다).
  const enemyStages = presentedStatStages(enemy, presentation);
  syncStatusIcons(node, { ...enemy, defeated: presented.defeated, stateIds: presentedStateIds(enemy, presentation), statStages: enemyStages });
  checkStatStageSweep(node, enemyStages, presented.defeated);
  syncBattleAura(node, presented.defeated ? [] : presentedStateIds(enemy, presentation));
  syncChargeMark(node, presented.defeated ? undefined : enemy.charging);
  syncGimmickMarks(node,presented.defeated?[]:enemy.gimmicks??[]);
}

/**
 * 테스트 전용 진입점 — `test/battlerPoseFrame.test.ts` 가 backgroundPosition 산식을 잰다.
 * 전투 스냅샷 하나를 굴리지 않고 포즈만 바꿔볼 수 있어야 회귀가 산식 단위에서 잡힌다.
 */
export function applyBattlerPoseForTest(node: HTMLElement, pose: BattleBattlerSnapshot["pose"]): void {
  applyBattlerPose(node, pose);
}

function applyBattlerPose(node: HTMLElement, pose: ExtendedBattlerPose): void {
  if (activeSkin().motionStyle === "retro") pose = retroMotionPose(node, pose, applyBattlerPose);
  // 의미 포즈는 기존 CSS 계약을 유지하고 실제 칸은 별도 계측 속성에 남긴다.
  const logicalPose = pose === "victory_b" ? "victory" : pose === "guard_hit" ? "hit" : pose === "dying" ? "hit" : pose;
  node.dataset.battlePose = logicalPose;
  node.classList.toggle("battle-pose-idle", pose === "idle");
  node.classList.toggle("battle-pose-attack", pose === "attack");
  node.classList.toggle("battle-pose-hit", pose === "hit");
  node.classList.toggle("battle-pose-defend", pose === "defend");
  node.classList.toggle("battle-pose-dead", pose === "dead");
  node.classList.toggle("battle-pose-victory", logicalPose === "victory");
  const sprite = node.querySelector<HTMLElement>(".battle-actor-sprite, .battle-enemy-image, .battle-actor-image");
  if (pose !== "victory") delete node.dataset.battlePoseFrame;
  if (node.dataset.pixelEnemy && sprite?.classList.contains("battle-enemy-image")) {
    const cell = retroPixelEnemyCell(node);
    sprite.dataset.pixelCell = cell;
    node.dataset.battlePoseFrame = cell;
    if (cell === "idle") sprite.style.removeProperty("background-position");
    else {
      sprite.style.backgroundPosition = pixelEnemyBackgroundPosition(pixelEnemySheet(sprite.dataset.pixelSheet), cell);
    }
    return;
  }
  if (node.dataset.walkChipBattler && sprite?.classList.contains("battle-actor-sprite")) {
    // 전투 시트 없는 파티원의 걷기 칩(battleWalkChipBattler.ts). 전투 시트 좌표(POSE_FRAME)를 쓰면 엉뚱한 칸이 나온다.
    paintWalkChipBattler(node, sprite, pose);
    return;
  }
  if (node.dataset.pixelParty && sprite?.classList.contains("battle-actor-sprite")) {
    // 파티원 몬스터 9칸 시트(partyPixelSheets.ts). 적 도트와 같은 칸 배치, 대기 칸만 CSS 루프가 돈다.
    const cell = retroPartyPixelCell(node, pose);
    sprite.dataset.pixelCell = cell;
    node.dataset.battlePoseFrame = cell;
    if (cell === "idle") sprite.style.removeProperty("background-position");
    else {
      const sheet = partyPixelSheet(sprite.dataset.pixelSheet);
      sprite.style.backgroundPosition = partyPixelBackgroundPosition(sheet ?? { rows: 3 }, cell);
    }
    return;
  }
  if (sprite?.classList.contains("battle-actor-sprite")) {
    // 생성 전투 시트는 5포즈가 (열, 행) 좌표를 갖는다 — POSE_FRAME 이 정본이다.
    // 2026-08-29 까지는 X 만 움직여 defend 가 idle 칸을, dead 가 hit 칸을 돌려 썼다.
    // 프레임 크기는 actorBattleImage 가 심은 인라인 커스텀 프로퍼티와 같아야 한다
    // (BATTLE_SHEET_CELL × BATTLE_ASSET_PIXEL_SCALE).
    const fallback = BATTLE_SHEET_CELL * BATTLE_ASSET_PIXEL_SCALE;
    const frameW = Number.parseFloat(sprite.style.getPropertyValue("--battle-sprite-frame-width")) || fallback;
    const frameH = Number.parseFloat(sprite.style.getPropertyValue("--battle-sprite-frame-height")) || fallback;
    // idle 은 전투의 기본 상태다 — 카탈로그에 스트립이 있으면 숨을 심는다.
    // idle 이 아닌 포즈는 사건 연출이므로 정적 칸으로 즉시 돌아간다(POSE_FRAME 이 이긴다).
    const idleAnimation = node.dataset.battlerExtended !== "true" && pose === "idle" ? battlerIdleAnimation(sprite.dataset.battlerResourceId) : undefined;
    if (idleAnimation?.tier === "sheet-cell") {
      applyIdleAnimationToSheetSprite(sprite, idleAnimation, frameW);
      return;
    }
    clearIdleAnimationOnSheetSprite(sprite);
    const extended = node.dataset.battlerExtended === "true";
    // 마법 시전 칸: 걷기 칩 시트는 마법 종류별 시전 시트(cast/<id>.png)를 따로 갖는다. 그 칸을 그릴 때만 배경 그림을
    // 시전 시트로 바꾸고, 다른 포즈로 돌아오면 전투 시트로 되돌린다. 시트를 못 읽으면(castSheetReady false) 기존 시전 칸.
    const cast = extended ? retroCastFrameFor(node, pose) : undefined;
    const castUrl = cast ? castSheetUrl(sprite) : undefined;
    if (cast && castUrl) {
      sprite.style.backgroundImage = `url("${castUrl}")`;
      sprite.style.backgroundSize = `${frameW * BATTLE_SHEET_COLUMNS}px ${frameH * CAST_SHEET_ROWS}px`;
      node.dataset.battlePoseFrame = `cast_${cast.type}_${cast.step}`;
      const castFrameOffset = (value: number) => (value === 0 ? "0px" : `-${value}px`);
      const at = castFrame(cast.type, cast.step);
      sprite.style.backgroundPosition = `${castFrameOffset(at.col * frameW)} ${castFrameOffset(at.row * frameH)}`;
      return;
    }
    if (extended && sprite.dataset.battlerSheetUrl && !sprite.style.backgroundImage.includes(sprite.dataset.battlerSheetUrl)) {
      sprite.style.backgroundImage = `url("${sprite.dataset.battlerSheetUrl}")`;
      if (sprite.dataset.battlerSheetSize) sprite.style.backgroundSize = sprite.dataset.battlerSheetSize;
    }
    const frame = extended ? EXTENDED_POSE_FRAME[pose]
      : pose === "victory" ? victoryFrameFor(node, sprite) : POSE_FRAME[pose as keyof typeof POSE_FRAME] ?? POSE_FRAME.idle;
    if (extended) node.dataset.battlePoseFrame = pose;
    // 0 에는 음수 부호를 붙이지 않는다 — CSSOM 이 "-0px" 를 "0px" 로 정규화하므로 그대로 두면
    // 우리가 쓴 값과 읽히는 값이 달라진다(실측: happy-dom).
    const offset = (value: number) => (value === 0 ? "0px" : `-${value}px`);
    sprite.style.backgroundPosition = `${offset(frame.col * frameW)} ${offset(frame.row * frameH)}`;
  }
}

const POP_SCALE: Readonly<Record<string, number>> = { graze: 0.85, normal: 1, heavy: 1.3, crushing: 1.6 };

/**
 * 승리 칸(VICTORY_POSE_FRAME)이 그려져 있으면 그 칸, 비었거나 아직 모르면 idle 칸.
 * 기존 생성 시트는 승리 칸이 비어 있다(heroBattleSheetContract) — 빈 칸을 그리면 배틀러가 사라진다.
 * 판정은 시트 URL 당 한 번 실측하고, 결과는 data-battle-pose-frame(victory|idle)에 남는다.
 */
function victoryFrameFor(node: HTMLElement, sprite: HTMLElement): { readonly col: number; readonly row: number } {
  const url = sprite.dataset.battlerSheetUrl;
  const known = url ? victoryCellDrawn.get(url) : false;
  node.dataset.battlePoseFrame = known === true ? "victory" : "idle";
  if (url && known === undefined) {
    victoryCellDrawn.set(url, false);
    void measureVictoryCell(url, Number(sprite.dataset.battlerSheetCell) || BATTLE_SHEET_CELL).then((drawn) => {
      victoryCellDrawn.set(url, drawn);
      if (drawn && node.isConnected && node.dataset.battlePose === "victory") applyBattlerPose(node, "victory");
    });
  }
  return known === true ? VICTORY_POSE_FRAME : POSE_FRAME.idle;
}

const victoryCellDrawn = new Map<string, boolean>();

async function measureVictoryCell(url: string, cell: number): Promise<boolean> {
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    const canvas = document.createElement("canvas");
    canvas.width = cell;
    canvas.height = cell;
    const context = canvas.getContext("2d");
    if (!context) return false;
    context.drawImage(image, VICTORY_POSE_FRAME.col * cell, VICTORY_POSE_FRAME.row * cell, cell, cell, 0, 0, cell, cell);
    const alpha = context.getImageData(0, 0, cell, cell).data;
    for (let index = 3; index < alpha.length; index += 4) if (alpha[index] > 16) return true;
    return false;
  } catch {
    return false;
  }
}

function showDamageFeedback(field: HTMLElement, feedback: DamageFeedback): void {
  const layer = field.querySelector<HTMLElement>(".battle-effects-layer")
    ?? appendEffectsLayer(field);
  const popup = document.createElement("span");
  popup.className = "battle-damage-popup";
  popup.dataset.testid = "battle-damage-popup";
  popup.dataset.targetId = feedback.targetId;
  popup.classList.toggle("battle-damage-popup-critical", feedback.critical);
  popup.classList.toggle("battle-damage-popup-heal", feedback.healing);
  popup.classList.toggle("battle-damage-popup-miss", feedback.miss === true);
  // 완전 방어(명중했지만 0 피해)는 "0" 으로 분명히 보여준다. 예전에는 이 경우
  // 피드백 자체가 만들어지지 않아 화면이 조용했다.
  popup.classList.toggle("battle-damage-popup-blocked", feedback.blocked === true);
  popup.classList.toggle("battle-damage-popup-status", Boolean(feedback.label));
  popup.textContent = feedback.label
    ? feedback.label
    : feedback.miss
    ? "MISS"
    : feedback.blocked
      ? "0"
      : feedback.healing
        // MP 회복은 HP 팝업과 같은 초록 +N 으로 두면 어느 눈금이 움직였는지 알 수 없다.
        ? (feedback.resource === "mp" ? `MP +${feedback.amount}` : `+${feedback.amount}`)
        : (feedback.resource === "mp" ? `MP -${feedback.amount}`
          // battle-feel 2026-10-20: 도트 측면 전투는 FF·DQ 처럼 피해를 부호 없이 센다(「-37」의 빼기표가 숫자를 가늘게 만들었다).
          : field.closest<HTMLElement>(".battle-scene")?.dataset.battleMotion === "retro" ? String(feedback.amount) : `-${feedback.amount}`);
  // 꼬리표 — 숫자 위에 작게 「치명타!」·「약점!」·「저항」·「무기↑」를 단다. 문장만으로는 광역기에서 누가 약했는지,
  // 어느 숫자가 급소였는지 안 보였다(2026-10-24 폴른 스타). 표시 전용 글자(label)·빗나감·회복에는 달지 않는다.
  if (!feedback.label && !feedback.miss && !feedback.healing && !feedback.blocked) {
    const tags: { readonly kind: string; readonly text: string }[] = [];
    if (feedback.critical) tags.push({ kind: "critical", text: "치명타!" });
    const effectiveness = feedback.effectiveness;
    if (effectiveness !== undefined && effectiveness !== 1) {
      // 처음 알아낸 타격(weaknessDiscovery.ts)은 「약점 발견!」 — 이 순간이 플레이어가 약점을 아는 유일한 길이다(공개 전 미리보기 없음).
      const found = feedback.weaknessDiscovered ? " 발견!" : "";
      tags.push(effectiveness <= 0 ? { kind: "immune", text: found ? "무효 발견!" : "무효" } : effectiveness > 1 ? { kind: "weak", text: found ? "약점 발견!" : "약점!" } : { kind: "resist", text: found ? "저항 발견!" : "저항" });
    }
    if (feedback.weaponAffinity) tags.push({ kind: "affinity", text: "무기↑" });
    if (feedback.exploit) tags.push({ kind: "exploit", text: "공략!" });
    if (tags.length > 0) {
      const tag = document.createElement("span");
      tag.className = "battle-damage-popup-tag";
      tag.dataset.effectiveness = tags.find((row) => row.kind === "weak" || row.kind === "resist" || row.kind === "immune")?.kind ?? tags[0]!.kind;
      tag.dataset.tags = tags.map((row) => row.kind).join(" ");
      tag.textContent = tags.map((row) => row.text).join(" ");
      const effective = tags.find((row) => row.kind === "weak" || row.kind === "resist" || row.kind === "immune");
      if (effective) popup.dataset.effectiveness = effective.kind;
      if (effective && feedback.weaknessDiscovered) { popup.dataset.weaknessDiscovered = "true"; tag.dataset.weaknessDiscovered = "true"; }
      // 숫자 아래에 단다 — 위에 달면 화면 위쪽 적에서 메시지 창 뒤로 숨었다(2026-10-24 영상 실측).
      popup.append(tag);
    }
  }
  const anchor = findBattlerNode(field, feedback.targetId);
  if (anchor) {
    popup.style.setProperty("--battle-node-x", anchor.style.getPropertyValue("--battle-node-x"));
    popup.style.setProperty("--battle-node-y", anchor.style.getPropertyValue("--battle-node-y"));
    // 고정 -12% 오프셋은 스프라이트 키에 따라 몸통 한가운데(적)나 발밑(아군)으로
    // 흩어진다 — 실측한 스프라이트 상단 30% 지점(머리께)에 띄운다(9차 리뷰).
    // 상단 0% 를 쓰면 팝업 전체가 스프라이트 박스 위로 나가 높이 배치된 적에서는
    // 필드 밖(HUD 영역)까지 밀려났다.
    const sprite = battlerSpriteNode(anchor);
    const layerRect = layer.getBoundingClientRect();
    const spriteRect = sprite.getBoundingClientRect();
    if (layerRect.height > 0 && spriteRect.height > 0) {
      // 도트 시트는 칸 위가 비어 있을 수 있다(슬라임) — 그림 머리보다 위로 뜨지 않게 빈 줄 비율을 하한으로.
      const topPad = (Number.parseFloat(anchor.style.getPropertyValue("--battle-sprite-top-pad")) || 0) / 100;
      // 상태 이름(label)은 머리 위 배지 줄과 겹치지 않게 몸통 쪽으로 조금 내린다.
      let topPx = spriteRect.top - layerRect.top + spriteRect.height * (Math.max(0.3, topPad) + (feedback.label ? 0.12 : 0));
      const headTopPx = topPx;
      // 행동 중에는 로그 배너가 필드 위에 떠 있다(z 12). 배너보다 위로 튀면 숫자가 배너 뒤로 숨는다 —
      // 2026-09-27 프레임 실측: 슬라임 머리 위 -68 이 착탄 +80~+160ms 내내 윗줄이 잘렸다.
      // 팝업은 자기 높이의 ~1.4배만큼 위로 튀므로(22-hit-feel.css bounce 정점) 그만큼 배너 아래에 둔다.
      const banner = field.closest(".battle-scene")?.querySelector<HTMLElement>(".battle-message-window");
      const bannerRect = banner?.getBoundingClientRect();
      // 효과 레이어가 배너 아래에서 시작해도(무대 윗여백 --battle-stage-inset-top, 폴른 스타 1280×720: 레이어 153 · 배너 아래변 144)
      // 숫자는 튀면서 레이어 위로 나간다 — 레이어가 배너 아래에 있다는 이유로 이 보정을 건너뛰면 「약점 발견!」 두 줄 숫자가
      // 튀는 내내 배너 뒤로 숨었다(fs-defect-sweep C2: 53부대 중 14부대). 배너가 필드 위쪽 절반에 떠 있으면 늘 맞춘다.
      if (bannerRect && bannerRect.height > 0 && bannerRect.bottom < layerRect.top + layerRect.height / 2) {
        // 64 는 레이어 안 px 다 — 화면 px(rect)로 옮긴다. 무대 배율·필드 정수 zoom 이 곱해져 있다(battle-feel r2:
        // zoom 1.33 에서 큰 적 머리 위 숫자가 배너 뒤로 잘렸다).
        const layerScale = layer.offsetHeight > 0 ? layerRect.height / layer.offsetHeight : 1;
        // 꼬리표(「약점 발견!」·「치명타!」)가 붙으면 숫자가 두 줄(높이 ~55px)이라 튀는 정점이 ~1.4배 위다 — 한 줄 기준 64 로는 윗줄이 걸렸다.
        const lines = popup.querySelector(".battle-damage-popup-tag") ? 84 : 64;
        const clearance = lines * layerScale * (POP_SCALE[anchor.dataset.hitIntensity ?? ""] ?? 1);
        topPx = Math.max(topPx, bannerRect.bottom - layerRect.top + clearance);
      }
      if (topPx > headTopPx) popup.dataset.underBanner = "true";
      popup.style.top = `${(topPx / layerRect.height) * 100}%`;
    }
    // 막타 팝업(900ms)이 기절 페이드(550~620ms)보다 오래 남아 빈 자리에 떠 있었다 —
    // 사망 대상의 팝업은 페이드와 함께 끝낸다(9차 리뷰).
    if (anchor.classList.contains("defeated")) popup.classList.add("battle-damage-popup-final");
    // 숫자 크기가 위력을 말한다 — 7 과 700 이 같은 28px 이던 때는 숫자를 읽어야만 셌다.
    // 세기는 battleDom 이 이 동기화 직전에 노드에 심는다(applyHitIntensity).
    const popScale = POP_SCALE[anchor.dataset.hitIntensity ?? ""];
    if (popScale && !feedback.healing && !feedback.miss && !feedback.label) popup.style.setProperty("--pop-scale", String(popScale));
    // 다단 타격은 같은 대상에 숫자가 0.1초 간격으로 겹쳐 뜬다 — 아직 떠 있는 숫자만큼 위로 한 줄씩 쌓는다.
    // 쌓인 숫자는 튀지 않는다(dataset.stacked) — 튀는 32px 가 윗줄 숫자를 덮었다(2026-10-01 실측, 플레슈 5타).
    const earlier = [...layer.querySelectorAll<HTMLElement>(".battle-damage-popup")]
      .filter((node) => node.dataset.targetId === feedback.targetId && node.classList.contains("battle-damage-popup-status") === Boolean(feedback.label));
    if (earlier.length > 0) {
      // 배너 아래로 내린 숫자(머리가 배너에 가까운 적)는 아래로 쌓는다 — 위로 쌓으면 둘째 줄부터 배너 뒤·전장 밖으로 나갔다
      // (fs-defect-sweep C2: 굶은 들개 「163 약점 발견!」이 전장 위로 32px).
      const below = popup.dataset.underBanner === "true";
      popup.style.marginTop = `${(below ? 1 : -1) * Math.min(4, earlier.length) * 26}px`;
      popup.dataset.stacked = "true";
      for (const node of earlier) node.dataset.stacked = "true";
    }
    layer.append(popup);
  } else if (!showPartyRowDamage(field, feedback, popup)) {
    layer.append(popup);
  }
  window.setTimeout(() => popup.remove(), 900);
}

/** 아군 스프라이트를 그리지 않는 정면 스킨(rm2000 등)에는 필드에 아군 노드가 없어 팝업이 앵커를
 *  잃는다 — 그러면 `--battle-node-x/y` 없이 효과 레이어 원점(필드 좌상단)에 떠서 누가 얼마나 맞았는지
 *  읽을 수 없었다(실측: 적 턴의 피해가 화면 왼쪽 위에 "-31" 로만 떴다). 파티 카드의 해당 행,
 *  HP 수치 자리에 띄우고 행에 `is-hit` 를 잠깐 붙여 스킨이 흔들림·붉은 기운을 그릴 수 있게 한다.
 *  카드나 행을 못 찾으면 false — 호출자가 예전처럼 효과 레이어에 붙인다. */
function showPartyRowDamage(field: HTMLElement, feedback: DamageFeedback, popup: HTMLElement): boolean {
  const party = field.parentElement?.querySelector<HTMLElement>(".battle-party");
  const row = party?.querySelector<HTMLElement>(`.battle-actor-status[data-record-id="${feedback.targetId}"]`);
  if (!party || !row || typeof party.getBoundingClientRect !== "function") return false;
  const target = row.querySelector<HTMLElement>(".battle-actor-hp") ?? row;
  const partyRect = party.getBoundingClientRect();
  const rect = target.getBoundingClientRect();
  if (!(partyRect.width > 0) || !(partyRect.height > 0) || !(rect.width > 0)) return false;
  // 카드가 팝업의 containing block 이어야 백분율 좌표가 맞다. rm2000 CSS 는 카드를 relative 로 두지만
  // 다른 정면 스킨은 그렇지 않을 수 있으니 여기서 보장한다.
  if (typeof getComputedStyle === "function" && getComputedStyle(party).position === "static") party.style.position = "relative";
  popup.classList.add("battle-damage-popup-party");
  popup.style.left = `${((rect.left + rect.width / 2 - partyRect.left) / partyRect.width) * 100}%`;
  popup.style.top = `${((rect.top - partyRect.top) / partyRect.height) * 100}%`;
  party.append(popup);
  row.classList.remove("is-hit");
  void row.offsetWidth; // 같은 프레임에 떼고 다시 붙이면 애니메이션이 재시작하지 않는다 — 리플로우로 끊는다.
  row.classList.add("is-hit");
  window.setTimeout(() => row.classList.remove("is-hit"), 480);
  return true;
}

function appendEffectsLayer(field: HTMLElement): HTMLElement {
  const layer = document.createElement("div");
  layer.className = "battle-effects-layer";
  layer.dataset.testid = "battle-effects-layer";
  field.append(layer);
  return layer;
}

/** 전투 배경 그림 위에 옅은 스크림을 얹는다(정면 유리 스킨 예외는 2026-10-02 스킨과 함께 지웠다). */
function battleBackdropImage(url: string): string {
  return `linear-gradient(rgba(4, 10, 24, 0.12), rgba(2, 6, 14, 0.28)), url("${url}")`;
}

/** 겹 배경(retro2003 layered)이 이 전투 배경을 맡는가. 맡으면 단일 그림은 칠하지 않는다 — 전투 배경은 하나다.
 *  단일 그림은 겹 배경을 못 읽었을 때의 대체로만 쓴다(battleScenery.ts, data-backdrop-fallback-url).
 *  저작자가 고른 임의 그림(지형 판정 불가)은 겹 배경을 쓰지 않으므로 그대로 칠한다. */
function layeredSceneryOwnsBackdrop(effectiveId: string | undefined): boolean {
  const project = store.getCurrent();
  return activeSkin().scenery === "layered"
    && project.system.battleBackdrop !== "field" && project.system.battlePresentation !== "onField"
    && resolveSceneryBiome(project, { backdropResourceId: effectiveId }) !== undefined;
}

/** 단일 그림을 칠하거나, 겹 배경이 맡으면 비워 두고 대체 url 만 적어 둔다. */
function paintBackdropImage(backdrop: HTMLElement, effectiveId: string | undefined, url: string | null | undefined): void {
  if (layeredSceneryOwnsBackdrop(effectiveId)) {
    backdrop.style.backgroundImage = "";
    if (url) backdrop.dataset.backdropFallbackUrl = url;
    else delete backdrop.dataset.backdropFallbackUrl;
    return;
  }
  delete backdrop.dataset.backdropFallbackUrl;
  backdrop.style.backgroundImage = url ? battleBackdropImage(url) : "";
}

function battleBackdrop(resourceId: string | undefined): HTMLElement {
  const backdrop = document.createElement("div");
  backdrop.className = "battle-backdrop";
  backdrop.dataset.testid = "battle-backdrop";
  // 활성 스킨의 전용 배경이 전투장을 결정한다. 없으면 troop/system 배경,
  // 그것도 없으면 도트 숲 겹 배경으로 폴백한다.
  const effectiveId = effectiveBackdropId(resourceId);
  const resolvedId = effectiveId || DEFAULT_BATTLE_FIELD_BACKGROUND_ID;
  const url = resolveAssetResourceUrl(resolvedId, { project: store.getCurrent() });
  if (effectiveId) backdrop.dataset.backdropResourceId = effectiveId;
  else backdrop.dataset.backdropFallback = "forest";
  backdrop.setAttribute("aria-label", "전투 배경");
  paintBackdropImage(backdrop, effectiveId, url);
  return backdrop;
}

function battleTitle(troopId: string): HTMLElement {
  const title = document.createElement("div");
  title.className = "battle-title";
  title.textContent = store.getCurrent().database.troops.find((troop) => troop.id === troopId)?.name ?? troopId;
  return title;
}

function enemyGroup(enemies: readonly BattleBattlerSnapshot[], snapshot: BattleSnapshot): HTMLElement {
  const group = document.createElement("div");
  group.className = "battle-enemy-group";
  const positions = resolveEnemyRowPositions(snapshot, enemies);
  for (const [index, enemy] of enemies.entries()) {
    group.append(enemyButton(enemy, snapshot, index, positions[index]));
  }
  return group;
}

/** 필드 위 전투: 적은 심볼 자리(여럿이면 한 칸 간격 가로줄). 좌표를 못 재면 undefined → 스킨 배치. */
function onFieldEnemyPositions(
  group: HTMLElement,
  snapshot: BattleSnapshot,
  anchors: OnFieldAnchors | undefined,
): readonly { x: number; y: number }[] | undefined {
  if (!anchors) return undefined;
  const positions = snapshot.enemies.map((_, index) =>
    onFieldPointToAuthored(onFieldEnemyPoint(anchors, index, snapshot.enemies.length, snapshot.enemies.map((enemy) => ({ x: enemy.authoredX, y: enemy.authoredY }))), anchors.canvas, group));
  return positions.every((position) => position !== undefined) ? positions as { x: number; y: number }[] : undefined;
}

/** 필드 위 전투: 아군 노드를 주인공·동료 스프라이트 자리로 옮긴다(스킨 배치를 덮어쓴다). */
function placeOnFieldActors(group: HTMLElement, anchors: OnFieldAnchors): void {
  for (const [index, node] of [...group.querySelectorAll<HTMLElement>(":scope > .battle-actor")].entries()) {
    const position = onFieldPointToAuthored(onFieldPartyPoint(anchors, index), anchors.canvas, group);
    if (!position) continue;
    if (index > 0 && node.dataset.onfieldFanout !== "true") {
      node.dataset.onfieldFanout = "true";
    }
    positionBattleNode(node, position.x, position.y);
    node.style.setProperty("--battle-depth", String(1 + Math.round(position.y / 16)));
    fitNodeToFieldSprite(node, ".battle-actor-sprite", anchors);
  }
}

/** 필드 위 전투에서 인간형 배틀러(24×32 charset)가 서 있는 기본 타일 키. */
const ON_FIELD_SPRITE_TILES = 1.5;

function resolveOnFieldTargetTiles(node: HTMLElement, anchors: OnFieldAnchors, enemyIndex?: number): number {
  if (enemyIndex === undefined) return ON_FIELD_SPRITE_TILES;
  const scaleVar = Number(node.style.getPropertyValue("--battle-enemy-scale")) || 1;
  // 주 심볼(단일 보스 또는 첫 적)에 필드 실측 체급(3×3=3, 3×9=9, 10×10=10)이 있으면 1:1 픽셀 비례를 그대로 보존한다.
  if (enemyIndex === 0 && anchors.enemySpriteTiles && anchors.enemySpriteTiles > ON_FIELD_SPRITE_TILES) {
    return anchors.enemySpriteTiles * Math.max(1, scaleVar);
  }
  const pixelCell = Number(node.dataset.pixelEnemyCell) || 0;
  const baseTiles = pixelCell >= 192 ? 4.5 : pixelCell >= 128 ? 3.0 : ON_FIELD_SPRITE_TILES;
  return baseTiles * Math.max(0.5, scaleVar);
}

/**
 * 필드 위 전투: 인간형·소형 배틀러는 필드 캐릭터 크기(1.5칸)에 맞추고, 다중 타일 거대 몬스터(3×3 · 3×9 · 10×10)는
 * 필드 스프라이트 실측 체급(enemySpriteTiles)을 그대로 보존해 강제 축소하지 않는다.
 * 노드의 독립 CSS `scale` 을 발끝 앵커(0 0) 기준으로 걸어 어느 스킨에서든 발끝이 타일에 정확히 닿는다.
 */
function fitNodeToFieldSprite(node: HTMLElement, spriteSelector: string, anchors: OnFieldAnchors, enemyIndex?: number): void {
  if (node.dataset.onFieldFitted === "true") return;
  const sprite = node.querySelector<HTMLElement>(spriteSelector);
  const canvas = anchors.canvas.getBoundingClientRect();
  const height = sprite?.getBoundingClientRect().height ?? 0;
  if (!(height > 0) || !(canvas.height > 0)) return;
  const targetTiles = resolveOnFieldTargetTiles(node, anchors, enemyIndex);
  const target = anchors.tileFy * canvas.height * targetTiles;
  const maxScale = targetTiles > ON_FIELD_SPRITE_TILES ? 4 : 1;
  const scaleVal = Number(Math.min(maxScale, target / height).toFixed(4));
  node.style.transformOrigin = "0 0";
  node.style.scale = String(scaleVal);
  const chrome = node.querySelector<HTMLElement>(".battle-enemy-chrome");
  if (chrome && scaleVal > 0 && scaleVal !== 1) {
    chrome.style.transformOrigin = "50% 100%";
    chrome.style.scale = String(Number(Math.max(0.45, Math.min(2.2, 1 / scaleVal)).toFixed(4)));
  }
  node.dataset.onFieldFitted = "true";
}

function resolveEnemyRowPositions(
  snapshot: BattleSnapshot,
  enemies: readonly BattleBattlerSnapshot[],
): readonly { x: number; y: number }[] {
  const skinId = activeSkin().id;
  const autoAlign =
    store.getCurrent().database.troops.find((troop) => troop.id === snapshot.troopId)?.autoAlign ?? true;
  const positions = resolveSkinEnemyPositions(
    skinId,
    enemies.map((enemy) => ({ x: enemy.authoredX, y: enemy.authoredY })),
    autoAlign,
  );
  // 전투 중 옮겨진 적은 자동 진형·충돌 회피를 건너뛰고 옮긴 좌표에 선다 — 위치 범위기가 보는 좌표와 같아야 한다.
  return positions.map((position, index) => {
    const enemy = enemies[index];
    if (!enemy?.moved) return position;
    return resolveSkinEnemyPosition(skinId, { x: enemy.authoredX, y: enemy.authoredY }, index, enemies.length, false);
  });
}

function enemyButton(
  enemy: BattleBattlerSnapshot,
  snapshot: BattleSnapshot,
  index = 0,
  position: { readonly x: number; readonly y: number },
): HTMLButtonElement {
  const enemyNode = document.createElement("button");
  enemyNode.type = "button";
  enemyNode.className = "battle-enemy";
  const ep = position;
  positionBattleNode(enemyNode, ep.x, ep.y);
  // 겹칠 때 화면 아래(가까운) 적이 앞에 오도록 — z 는 CSS 변수로만 소비해
  // 모션 클래스(z-index 상승)가 인라인에 눌리지 않게 한다.
  enemyNode.style.setProperty("--battle-depth", String(1 + Math.round(ep.y / 16)));
  // 인트로 등장 스태거(_rm2000.css `--enemy-index`)가 읽는 순번. 없으면 다수 적이 한 덩이로 슬라이드인.
  enemyNode.style.setProperty("--enemy-index", String(index));
  enemyNode.dataset.testid = enemy.id;
  enemyNode.dataset.recordId = enemy.recordId;
  enemyNode.dataset.facing = "right";
  if (snapshot.targetSelection?.side === "enemy" && snapshot.targetSelection.targetIds.includes(enemy.id)) {
    enemyNode.dataset.battleTargetable = "true";
    enemyNode.classList.add("battle-target-candidate");
  }
  if (snapshot.targetSelection?.side === "enemy" && snapshot.targetSelection.selectedTargetId === enemy.id) {
    enemyNode.classList.add("battle-target-selected");
  }
  // 각 적 레코드의 고유 몬스터 이미지를 우선 사용. 없으면 스킨 공용 스프라이트로 대체.
  const record = store.getCurrent().database.enemies.find((entry) => entry.id === enemy.recordId);
  // 변신 상태면 그 그림이 레코드 그림보다 먼저다.
  const resourceId = enemy.transformResourceId ?? record?.monsterResourceId;
  if (enemy.transformResourceId) enemyNode.dataset.battleForm = enemy.transformResourceId;
  // 이미지 치수만 배율 적용: 노드의 이동/피격 transform과 이미지의 숨쉬기 scale은 그대로 둔다.
  enemyNode.style.setProperty("--battle-enemy-scale", String((record?.battleScalePercent ?? 100) / 100));
  const perEnemyUrl = resourceId ? resolveAssetResourceUrl(resourceId, { project: store.getCurrent() }) : null;
  const skinUrl = skinEnemySpriteUrl();
  const url = perEnemyUrl ?? skinUrl;
  if (resourceId) enemyNode.dataset.monsterResourceId = resourceId;
  if (record?.collapseEffect) enemyNode.dataset.collapse = record.collapseEffect;
  // 사람 적(보스·인간형): 아군과 같은 걷기 칩 전투 시트(charset-battler-*)를 고르면 아군 배우와 같은 그리기 경로
  // (actorBattleImage·24칸 포즈·시전 시트)를 탄다. 노드는 적이고, 그림 클래스는 HP·조준·쓰러짐 규칙이 보는 battle-enemy-image 도 단다.
  // 시트는 왼쪽(적 쪽)을 보도록 그려져 있다 — 적 진영(왼쪽)에 서면 CSS 가 좌우를 뒤집어 아군 쪽을 보게 한다.
  const charsetEnemy = perEnemyUrl && resourceId && charsetBattler(resourceId) && !Object.hasOwn(store.getCurrent().assets.uploaded, resourceId)
    ? resourceId : undefined;
  // 걷기 칩으로 서는 적(EnemyRecord.walkChip): 아군 걷기 칩 배틀러와 같은 24x32 칸 그림을 오른쪽 방향 줄로 그린다.
  // 변신 중이면 변신 그림이 우선이라 이 경로를 타지 않는다. 그림 클래스는 HP·조준·쓰러짐 규칙이 보는 battle-enemy-image 도 단다.
  const walkChip = record?.walkChip && !enemy.transformResourceId ? record.walkChip : undefined;
  const walkChipUrl = walkChip ? resolveAssetResourceUrl(walkChip.characterResourceId, { project: store.getCurrent() }) : null;
  if (walkChip && walkChipUrl) {
    const sprite = appendWalkChipBattler(enemyNode, enemy.name, walkChip.characterResourceId, walkChip.characterIndex, walkChipUrl, "right", true);
    sprite.classList.add("battle-enemy-image");
    sprite.dataset.testid = `battle-enemy-sprite-${enemy.id}`;
    sprite.style.setProperty("--breathe-delay", `-${index * 730}ms`);
  } else if (charsetEnemy && perEnemyUrl) {
    enemyNode.dataset.charsetEnemy = "true";
    enemyNode.dataset.battlerExtended = "true";
    enemyNode.dataset.battleCharsetResourceId = charsetEnemy;
    const sprite = actorBattleImage(enemy.name, charsetEnemy, perEnemyUrl);
    sprite.classList.add("battle-enemy-image");
    sprite.dataset.testid = `battle-enemy-sprite-${enemy.id}`;
    sprite.style.setProperty("--breathe-delay", `-${index * 730}ms`);
    enemyNode.append(sprite);
    // 상태 배지를 머리 바로 위에 두도록 대기 칸(0,0)의 위쪽 빈 줄 비율을 잰다 — 도트 적 시트와 같은 계약.
    const topPad = pixelSheetTopPad.get(perEnemyUrl);
    if (topPad !== undefined) enemyNode.style.setProperty("--battle-sprite-top-pad", `${Math.round(topPad * 1000) / 10}%`);
    else {
      const probe = new Image();
      probe.addEventListener("load", () => {
        const pad = measureTopPad(probe, BATTLE_SHEET_CELL);
        pixelSheetTopPad.set(perEnemyUrl, pad);
        enemyNode.style.setProperty("--battle-sprite-top-pad", `${Math.round(pad * 1000) / 10}%`);
      });
      probe.src = perEnemyUrl;
    }
  } else if (url) {
    const image = document.createElement("img");
    image.className = "battle-enemy-image";
    // 일반 스킨은 한 칸의 native 초상을, 도트 측면 스킨은 아래의 포즈 시트를 그린다.
    image.alt = `${enemy.name} 몬스터`;
    image.src = url;
    bindIntegerArtScale(image);
    // CSS 숨쉬기(_battlers.css battler-breathe)의 위상을 적마다 어긋나게 — 같이 부풀면 한 덩이로 보인다.
    image.style.setProperty("--breathe-delay", `-${index * 730}ms`);
    // 도트 측면 전투: 도트 시트가 있는 적은 시트 칸으로 그린다(대기 루프·예비동작·돌진·착탄·피격·녹음).
    // src 는 원본 그대로 두고 배경으로 칸을 그린다 — 시트를 못 읽으면 표시를 걷어 원본이 다시 보인다.
    if (activeSkin().motionStyle === "retro") applyPixelEnemySheet(enemyNode, image, resourceId);
    // 도트 시트가 없는 적은 대기 스트립이 등록돼 있으면 그것으로 숨쉰다(몬스터 수집 하네스 번들 종 그림). 미등록이면 아무 일도 없다.
    if (!image.dataset.pixelSheet) applyIdleAnimationToImage(image, resourceId);
    enemyNode.append(image);
  }
  applyBattlerPose(enemyNode, enemy.pose);
  const name = document.createElement("span");
  name.className = "battle-enemy-name";
  name.textContent = disambiguatedBattlerName(enemy, snapshot.enemies);
  // 이름표는 스킨에 따라 숨는다 — 버튼 이름은 그와 무관하게 적 이름이다(이름 없는 대상 단추, HIG C-96).
  enemyNode.setAttribute("aria-label", name.textContent);
  // 이름·순번·상태·HP 는 스프라이트 **아래에 겹쳐** 놓는다(.battle-enemy-chrome 이 절대 배치).
  // 흐름에 두면 HUD 를 펼칠 때 노드 높이가 변하고, 그 높이로 스프라이트 top 을 보정하던
  // 옛 코드(alignEnemyFeetToAuthoredY) 때문에 몬스터가 눈에 보이게 튀었다.
  if (enemyIconsOutsideChrome()) {
    enemyNode.append(enemyChrome(name, enemyIndexBadge(index), enemyHpHud(enemy)), statusIconCluster(enemy));
  } else {
    enemyNode.append(enemyChrome(name, enemyIndexBadge(index), statusIconCluster(enemy), enemyHpHud(enemy)));
  }
  if (snapshot.targetSelection?.side === "enemy" && snapshot.targetSelection.selectedTargetId === enemy.id) {
    const brackets = document.createElement("span");
    brackets.className = "battle-target-brackets";
    brackets.dataset.testid = "battle-target-brackets";
    brackets.setAttribute("aria-hidden", "true");
    enemyNode.append(brackets);
  }
  if (enemy.defeated) {
    enemyNode.classList.add("defeated");
    markEnemyCollapsed(enemyNode);
  }
  enemyNode.disabled = enemy.defeated || snapshot.targetSelection?.side !== "enemy" || !snapshot.targetSelection.targetIds.includes(enemy.id);
  return enemyNode;
}

/**
 * 적 스프라이트 아래에 붙는 UI 를 한 겹으로 묶는다.
 *
 * 이 겹이 있어야 `.battle-enemy` 의 높이가 **스프라이트 높이와 같게** 유지된다.
 * 노드는 `translate(-50%, -100%)` 로 아래쪽 앵커를 쓰므로, 높이가 곧 발 위치다.
 * 겹이 없던 시절에는 HUD 를 펼칠 때마다 노드가 자라 발 위치가 흔들렸다.
 *
 * flex 열로 두는 이유: 스킨이 자식에 걸어둔 `order`(vxace 배지 1 / HUD 2)가
 * 계속 먹어야 한다. 흐름 순서를 그대로 보존한다.
 */
function enemyChrome(...children: HTMLElement[]): HTMLElement {
  const chrome = document.createElement("span");
  chrome.className = "battle-enemy-chrome";
  chrome.append(...children);
  return chrome;
}

/** 적 스프라이트 위의 순번 배지(1-base). 기본은 CSS 로 숨기고 vxace 스킨에서만 노출한다. */
function enemyIndexBadge(index: number): HTMLElement {
  const badge = document.createElement("span");
  badge.className = "battle-enemy-index-badge";
  badge.dataset.enemyIndex = String(index + 1);
  badge.setAttribute("aria-hidden", "true");
  badge.textContent = String(index + 1);
  return badge;
}

function enemyHpHud(enemy: BattleBattlerSnapshot): HTMLElement {
  const hud = document.createElement("span");
  hud.className = "battle-enemy-hud";
  hud.dataset.testid = `battle-enemy-hud-${enemy.id}`;
  const bar = document.createElement("span");
  bar.className = "battle-enemy-hp-bar battle-stat-bar battle-stat-bar-hp";
  const initialPct = hpPercent(enemy.hp, enemy.maxHp);
  bar.style.setProperty("--battle-stat", `${initialPct}%`);
  bar.dataset.hpState = hpBarState(initialPct);
  bar.dataset.hpPrevPct = String(initialPct);
  const text = document.createElement("span");
  text.className = "battle-enemy-hp-text";
  text.dataset.testid = `battle-enemy-hp-${enemy.id}`;
  text.textContent = `${enemy.hp}/${enemy.maxHp}`;
  const mpBar = document.createElement("span");
  mpBar.className = "battle-enemy-mp-bar battle-stat-bar battle-stat-bar-mp";
  mpBar.style.setProperty("--battle-stat", `${hpPercent(enemy.mp, enemy.maxMp)}%`);
  // 참조 스크린샷의 2단 게이지 아래줄은 **보라색 = 행동 게이지**다(HP 바보다 넓고 더 왼쪽에서 시작).
  // 실제 스냅샷의 gauge 값을 쓴다. 기본 숨김, vxace 에서만 노출한다.
  const atbBar = document.createElement("span");
  atbBar.className = "battle-enemy-atb-bar battle-stat-bar";
  atbBar.style.setProperty("--battle-stat", `${clampGauge(enemy.gauge)}%`);
  hud.append(bar, mpBar, atbBar, text);
  return hud;
}

function actorSpriteGroup(actors: readonly BattleBattlerSnapshot[]): HTMLElement {
  const group = document.createElement("div");
  group.className = "battle-actor-group";
  group.dataset.testid = "battle-actor-sprites";
  const place = BATTLER_PLACEMENTS[activeSkin().id];
  group.dataset.partyFacing = place.partyFacing;
  // 1인칭/프론트뷰 스킨(드퀘·마더·rm2000)은 아군 스프라이트를 그리지 않는다.
  if (place.partyFacing === "hidden") {
    group.dataset.hidden = "true";
    return group;
  }
  // 포켓몬은 선두 1마리(몬스터 뒷모습)만 필드에 세운다.
  const shown = place.partyMax ? actors.slice(0, place.partyMax) : actors;
  for (const [index, actor] of shown.entries()) {
    group.append(actorNode(actor, index, shown.length));
  }
  return group;
}

function partyStatusGroup(actors: readonly BattleBattlerSnapshot[], battleFlow: BattleSnapshot["battleFlow"]): HTMLElement {
  const group = document.createElement("div");
  group.className = "battle-party";
  group.dataset.testid = "battle-party";
  for (const actor of actors) {
    group.append(actorStatusRow(actor, battleFlow));
  }
  return group;
}

function actorNode(view: BattleBattlerSnapshot, index = 0, count = 4): HTMLElement {
  // 변신 중이면 전투 그림만 변신 그림으로 갈아 끼운다(이름·HP·상태는 그대로).
  const actor = view.transformResourceId ? { ...view, battleCharacterResourceId: view.transformResourceId } : view;
  const node = document.createElement("div");
  node.className = "battle-actor";
  const place = BATTLER_PLACEMENTS[activeSkin().id];
  const ap = place.party(index, count);
  positionBattleNode(node, ap.x, ap.y);
  if (place.partyScale) node.style.setProperty("--battle-actor-scale", String(place.partyScale));
  node.style.setProperty("--actor-index", String(index));
  node.dataset.partyFacing = place.partyFacing;
  node.dataset.testid = `battle-actor-${actor.recordId}`;
  node.dataset.recordId = actor.recordId;
  node.dataset.battlerId = actor.id;
  node.dataset.facing = "left";
  if (actor.transformResourceId) node.dataset.battleForm = actor.transformResourceId;
  // 변신과 별개로, 이 노드를 만들 때의 전투 시트(무기 계열로 고른 것) — 달라지면 갱신 쪽이 노드를 다시 만든다.
  node.dataset.battleSheet = view.battleCharacterResourceId ?? "";
  node.dataset.battlerWeak = String(actor.hp > 0 && actor.hp <= actor.maxHp / 4);
  node.dataset.battlerDefending = String(actor.defending);
  node.setAttribute("aria-label", actor.name);
  // SC13/L5: 파티 몬스터가 필드에 나선 경우 종족 그래픽을 아군측(back) 스프라이트로
  // 렌더한다. 스킨 전용 파티 스프라이트보다 우선한다(몬스터는 종족 그래픽이 필수).
  const speciesGraphic = actor.speciesId
    ? store.getCurrent().database.monsterSpecies?.find((species) => species.id === actor.speciesId)?.graphic
    : undefined;
  const backResource = place.partyFacing === "back" ? speciesGraphic?.backResourceId : undefined;
  const monsterResource = backResource ?? speciesGraphic?.monsterResourceId;
  if (actor.speciesId) {
    node.dataset.monsterBattler = "true";
    if (monsterResource) {
      const url = resolveAssetResourceUrl(monsterResource, { project: store.getCurrent() });
      if (url) {
        const image = document.createElement("img");
        image.className = "battle-actor-image battle-monster-image battle-monster-back";
        if (backResource) image.classList.add("battle-monster-authored-back");
        applyIdleAnimationToImage(image, monsterResource);
        image.alt = `${actor.name} 몬스터`;
        image.src = url;
        bindIntegerArtScale(image);
        node.append(image);
      }
    }
    applyBattlerPose(node, actor.pose);
    node.append(statusIconCluster(actor));
    if (actor.defeated) node.classList.add("defeated");
    const platform = document.createElement("span");
    platform.className = "battle-actor-platform";
    node.append(platform);
    return node;
  }
  // 정면 사이드뷰에서는 배우가 저작한 전투 시트를 최우선으로 쓴다. 스킨 공용 전사/마법사를
  // 먼저 쓰면 모든 짝수 배우와 홀수 배우가 각각 같은 사람으로 보이고 faceset과도 어긋난다.
  const retroParty = activeSkin().motionStyle === "retro";
  const currentProject = store.getCurrent();
  const rawResolvedSheet = place.partyFacing === "front" ? resolvePartyBattleCharset(actor, retroParty) : undefined;
  // 업로드된 다인 걷기 시트(kind==="charset")가 battleCharacterResourceId 에 잘못 들어가도 전체 시트 <img> 출력을 막고
  // 정식 대응 전투 시트 또는 걷기 칩 한 칸으로 폴백한다.
  const rejectedUploadedWalkSheet = Boolean(rawResolvedSheet && currentProject.assets.uploaded[rawResolvedSheet]?.kind === "charset");
  const actorForWalkChip = rejectedUploadedWalkSheet ? { ...actor, battleCharacterResourceId: undefined } : actor;
  const resolvedSheet = rejectedUploadedWalkSheet
    ? (place.partyFacing === "front" ? resolvePartyBattleCharset(actorForWalkChip, retroParty) : undefined)
    : rawResolvedSheet;
  // 전투 시트도 칩 대응도 없으면 기본 도트(낯선 검사) 대신 그 배우의 걷기 칩을 그대로 세운다(battleWalkChipBattler.ts).
  // 걷기 칩 주소를 못 풀면 예전처럼 자리 순서의 기본 도트로 물러난다.
  const walkChip = place.partyFacing === "front" && retroParty && !resolvedSheet ? partyWalkChipBattler(actorForWalkChip, retroParty) : undefined;
  const walkChipUrl = walkChip ? resolveAssetResourceUrl(walkChip.characterResourceId, { project: currentProject }) : null;
  if (walkChip && walkChipUrl) {
    appendWalkChipBattler(node, actor.name, walkChip.characterResourceId, walkChip.characterIndex, walkChipUrl);
    applyBattlerPose(node, actor.pose);
    node.append(statusIconCluster(actor));
    if (actor.defeated) node.classList.add("defeated");
    const walkChipPlatform = document.createElement("span");
    walkChipPlatform.className = "battle-actor-platform";
    node.append(walkChipPlatform);
    return node;
  }
  const resourceId = place.partyFacing === "front"
    ? resolvedSheet ?? (retroParty ? retroFallbackPartyBattler(index) : undefined)
    : undefined;
  if (resourceId) {
    node.dataset.authoredBattler = "true";
    node.dataset.battleCharsetResourceId = resourceId;
    let pixelParty = Object.hasOwn(store.getCurrent().assets.uploaded, resourceId) ? undefined : partyPixelSheet(resourceId);
    if (pixelParty) {
      // 사람형이 아닌 파티원(짐승·탈것·몬스터 칩): 24포즈 걷기 칩 시트 대신 몬스터 9칸 시트로 선다. battlerExtended 는 켜지 않는다.
      node.dataset.pixelParty = pixelParty.motion;
      node.dataset.pixelEnemyCell = String(pixelParty.cell);
      // 배우 기록의 battleScalePercent 로 상자를 키운다(마왕처럼 사람보다 큰 파티원). 시트는 배경 백분율이라 함께 커진다.
      const record = store.getCurrent().database.actors.find((entry) => entry.id === actor.recordId);
      const box = Math.round(pixelParty.box * (record?.battleScalePercent ?? 100) / 100);
      pixelParty = { ...pixelParty, box };
      node.style.setProperty("--party-pixel-box", `${pixelParty.box}px`);
      // 상자가 사람 도트(96px)보다 넓은 파티원(화면 128px)은 오른쪽 사선 열 끝(x 294)에서 무대 밖으로 잘렸다
      // (범선·비공정 녹화 실측). 넓어진 반폭만큼 왼쪽으로 당긴다(RM 논리 px = 화면 px / 2).
      if (pixelParty.box > 96) positionBattleNode(node, ap.x - (pixelParty.box - 96) / 4, ap.y);
      node.append(partyPixelSprite(actor.name, pixelParty));
      applyBattlerPose(node, actor.pose);
      node.append(statusIconCluster(actor));
      if (actor.defeated) node.classList.add("defeated");
      const pixelPlatform = document.createElement("span");
      pixelPlatform.className = "battle-actor-platform";
      node.append(pixelPlatform);
      return node;
    }
    // 올린(스토어·업로드) 전투 시트는 id 가 아니라 적어 둔 시트 모양으로 판정한다 — 3열×8행이면 24포즈 확장 시트다.
    if (charsetBattler(resourceId) || uploadedBattleSheet(resourceId)?.extended) node.dataset.battlerExtended = "true";
    const url = resolveAssetResourceUrl(resourceId, { project: store.getCurrent() });
    if (url) node.append(actorBattleImage(actor.name, resourceId, url));
    applyBattlerPose(node, actor.pose);
    node.append(statusIconCluster(actor));
    if (actor.defeated) node.classList.add("defeated");
    const authoredPlatform = document.createElement("span");
    authoredPlatform.className = "battle-actor-platform";
    node.append(authoredPlatform);
    return node;
  }
  // authored 정면 시트가 없거나 후면 구도가 필요한 스킨만 스킨 공용 파티 스프라이트로 폴백한다.
  // 후면이면 액터별 뒷모습이 먼저 잡힌다(skinPartySpriteUrl).
  const skinSprite = skinPartySpriteUrl(store.getCurrent(), activeSkin().id, index, place.partyFacing, actor);
  if (skinSprite) {
    const image = document.createElement("img");
    image.className = "battle-actor-image battle-skin-actor-image";
    applyIdleAnimationToImage(image, skinSprite.resourceId);
    image.alt = actor.name;
    image.src = skinSprite.url;
    // 액터별 뒷모습이 잡혔는지 테스트·디버깅에서 구별할 수 있게 표시한다.
    if (skinSprite.perActor) node.dataset.actorBackBattler = "true";
    node.append(image);
    applyBattlerPose(node, actor.pose);
    node.append(statusIconCluster(actor));
    if (actor.defeated) node.classList.add("defeated");
    const skinPlatform = document.createElement("span");
    skinPlatform.className = "battle-actor-platform";
    node.append(skinPlatform);
    return node;
  }
  applyBattlerPose(node, actor.pose);
  node.append(statusIconCluster(actor));
  if (actor.defeated) node.classList.add("defeated");
  const platform = document.createElement("span");
  platform.className = "battle-actor-platform";
  node.append(platform);
  return node;
}

/** 배틀러 위치. 입력 x/y 는 **0..320 × 0..160 저작 좌표계**이고 백분율로 환산해 심는다.
 *  이 320/160 은 논리 해상도(640×480)와 무관한 고정 저작 단위다 — 해상도를 바꿔도 손대지 않는다. */
function positionBattleNode(node: HTMLElement, x: number | undefined, y: number | undefined): void {
  node.style.setProperty("--battle-node-x", `${clampBattleCoordinate(x ?? 160, 0, 320) / 320 * 100}%`);
  node.style.setProperty("--battle-node-y", `${clampBattleCoordinate(y ?? 96, 0, 160) / 160 * 100}%`);
}

/** 격파 조각 수. 12개면 사방으로 흩어지는 인상이 나고 DOM 부담은 없다. */
const DEATH_SHARD_COUNT = 12;

/**
 * 격파 조각을 배틀러 노드에 뿌린다(CSS: 15-juice-capture-fx.css `.battle-death-shard`).
 * 방향·거리·지연·크기는 인덱스로 결정해 같은 격파는 항상 같은 모양이다(스크린샷 비교 가능).
 * 조각은 노드 발끝 중심 위 `--shard-rise`(몸통 높이의 절반쯤)에서 출발한다.
 */
export function spawnDeathShards(node: HTMLElement): void {
  node.querySelector(".battle-death-shards")?.remove();
  const container = document.createElement("span");
  container.className = "battle-death-shards";
  container.dataset.testid = "battle-death-shards";
  container.setAttribute("aria-hidden", "true");
  const sprite = battlerSpriteNode(node);
  // 레이아웃 px(offsetHeight)로 잰다 — getBoundingClientRect 는 무대 배율이 곱해진 CSS px 라 배율 1.5 에서
  // 출발점이 몸통 중심이 아니라 머리 위로 올라갔다(실측).
  const spriteHeight = sprite.offsetHeight > 0 ? sprite.offsetHeight : 120;
  container.style.setProperty("--shard-rise", `${Math.round(spriteHeight * 0.5)}px`);
  for (let index = 0; index < DEATH_SHARD_COUNT; index += 1) {
    const shard = document.createElement("i");
    shard.className = "battle-death-shard";
    const angle = (index / DEATH_SHARD_COUNT) * Math.PI * 2 + ((index * 7) % 5) * 0.11;
    const distance = 52 + ((index * 13) % 7) * 8;
    shard.style.setProperty("--sx", `${Math.round(Math.cos(angle) * distance)}px`);
    shard.style.setProperty("--sy", `${Math.round(Math.sin(angle) * distance * 0.8 - 18)}px`);
    shard.style.setProperty("--sd", `${(index * 37) % 120}ms`);
    shard.style.setProperty("--ss", `${10 + ((index * 5) % 3) * 4}px`);
    container.append(shard);
  }
  node.append(container);
  window.setTimeout(() => container.remove(), 900);
}

const HIT_SPARK_COUNT: Readonly<Record<string, number>> = { graze: 5, normal: 7, heavy: 10, crushing: 12 };

/**
 * 명중 파편 — 맞은 순간 몸통 한가운데서 작은 불꽃이 튄다(CSS: 22-hit-feel.css `.battle-hit-spark`).
 * 격파 조각(spawnDeathShards)과 같은 결정적 배치를 쓰되 짧고 가깝다. 수는 세기가 정한다.
 * 히트스톱 동안에는 CSS 가 멈춰 두었다가 정지가 풀리는 순간 터진다.
 */
export function spawnHitSparks(node: HTMLElement, intensity: string): void {
  node.querySelector(".battle-hit-sparks")?.remove();
  const count = HIT_SPARK_COUNT[intensity] ?? 7;
  const container = document.createElement("span");
  container.className = "battle-hit-sparks";
  container.dataset.testid = "battle-hit-sparks";
  container.setAttribute("aria-hidden", "true");
  const sprite = battlerSpriteNode(node);
  const spriteHeight = sprite.offsetHeight > 0 ? sprite.offsetHeight : 120;
  container.style.setProperty("--shard-rise", `${Math.round(spriteHeight * 0.5)}px`);
  const reach = intensity === "crushing" ? 1.5 : intensity === "heavy" ? 1.25 : 1;
  for (let index = 0; index < count; index += 1) {
    const spark = document.createElement("i");
    spark.className = "battle-hit-spark";
    const angle = (index / count) * Math.PI * 2 + ((index * 5) % 3) * 0.3;
    const distance = (26 + ((index * 11) % 5) * 7) * reach;
    spark.style.setProperty("--sx", `${Math.round(Math.cos(angle) * distance)}px`);
    spark.style.setProperty("--sy", `${Math.round(Math.sin(angle) * distance * 0.8)}px`);
    spark.style.setProperty("--ss", `${4 + ((index * 3) % 3) * 2}px`);
    container.append(spark);
  }
  node.append(container);
  scheduleBattleTimer(() => container.remove(), 700);
}

/** 피격 점멸 한 번의 길이. 세 번 꺼졌다 켜진다(드퀘·포켓몬 공통 문법). */
export const HIT_BLINK_STEP_MS = 55;

/**
 * 맞은 배틀러를 세 번 깜빡인다. `visibility` 를 클래스로 토글한다 — 스프라이트의 animation 슬롯은
 * idle·숨쉬기·기절이 쓰고 있어서 거기에 점멸을 얹으면 그 연출이 처음부터 다시 돈다.
 */
export function blinkBattlerNode(node: HTMLElement): void {
  node.classList.remove("battle-hit-blink-off");
  for (let step = 0; step < 6; step += 1) {
    scheduleBattleTimer(() => node.classList.toggle("battle-hit-blink-off", step % 2 === 0), step * HIT_BLINK_STEP_MS);
  }
  scheduleBattleTimer(() => node.classList.remove("battle-hit-blink-off"), 6 * HIT_BLINK_STEP_MS);
}

/** Side-view approach / knockback classes for the current resolve beat. */
export function applyActionMotion(field: HTMLElement, beat: BattleActionBeat | undefined): void {
  // 고전 모션은 바깥 노드 translate를 독점하고 스프라이트 피격 진동과 분리한다.
  if (activeSkin().motionStyle === "retro") return;
  for (const node of field.querySelectorAll<HTMLElement>(".battle-actor, .battle-enemy")) {
    node.classList.remove(
      "battle-motion-windup",
      "battle-motion-lunge",
      "battle-motion-return",
      "battle-motion-knockback",
      "battle-motion-user",
      "battle-motion-target",
    );
  }
  const party = field.parentElement?.querySelector<HTMLElement>(".battle-party");
  for (const row of party?.querySelectorAll<HTMLElement>(".battle-actor-status.is-acting") ?? []) row.classList.remove("is-acting");
  if (!beat) return;
  const user = beat.userId ? findBattlerNode(field, beat.userId) : null;
  if (user) {
    user.classList.add("battle-motion-user");
    if (beat.userMotion === "windup") user.classList.add("battle-motion-windup");
    else if (beat.userMotion === "lunge") user.classList.add("battle-motion-lunge");
    else if (beat.userMotion === "return") user.classList.add("battle-motion-return");
    // 예비동작 → 순간 타격(22-hit-feel.css): approach 비트의 전진은 비트 끝에 **도착**하도록
    // 늦게 출발한다. 예전엔 130ms 에 도착해 340ms 를 서 있다가 맞혔다 — 가장 느린 순간이 타격이었다.
    user.dataset.motionPhase = beat.kind;
    user.style.setProperty("--motion-beat-ms", `${Math.max(0, Math.round(beat.durationMs))}ms`);
  } else if (beat.userId && beat.userMotion !== "idle") {
    // 아군을 그리지 않는 정면 스킨: 누가 때리는지 파티 카드의 그 행이 앞으로 나와 말한다.
    party?.querySelector<HTMLElement>(`.battle-actor-status[data-record-id="${beat.userId}"]`)?.classList.add("is-acting");
  }
  if (beat.targetId) {
    const target = findBattlerNode(field, beat.targetId);
    if (target) {
      target.classList.add("battle-motion-target");
      if (beat.targetMotion === "knockback") target.classList.add("battle-motion-knockback");
    }
  }
}

function clampBattleCoordinate(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

function hpPercent(value: number, max: number): number {
  return Math.max(0, Math.min(100, Math.round(value / Math.max(1, max) * 100)));
}

function clampGauge(value: number): number {
  return Math.max(0, Math.min(100, Math.round(value)));
}

function vitalLabel(text: string): HTMLElement {
  const node = document.createElement("span");
  node.className = "battle-vital-label";
  node.textContent = text;
  return node;
}

function vitalValue(text: string): HTMLElement {
  const node = document.createElement("span");
  node.className = "battle-vital-value";
  node.textContent = text;
  return node;
}

/** HP/MP 표시. `HP`(라벨) · ` 514`(현재값) · `/514`(최대값) 세 조각으로 나눈다.
 *  vxace 스킨은 참조처럼 라벨을 작은 배지로, 현재값을 큰 숫자로 그리고 최대값은 숨긴다
 *  (비율은 게이지가 말해준다). 세 조각을 합친 textContent 는 한 노드였을 때와 **글자 단위로 동일**해서
 *  `.battle-actor-hp` 의 텍스트를 읽는 기존 테스트·측정이 그대로 통한다. */
/** HP·MP 꼬리표는 프로젝트 용어(meta.terms.hp/mp)를 따른다 — 「MP 를 기력으로」 바꾸면 전투 HUD 도 바뀐다(2026-11-16 자료집 리뷰: 엔진 꼬리표가 용어를 따른다). */
function vitalTerm(kind: "hp" | "mp"): string {
  const terms = resolveTerms(store.getCurrent());
  return (kind === "hp" ? terms.hp : terms.mp).trim() || (kind === "hp" ? "HP" : "MP");
}

function vitalNode(kind: "hp" | "mp", value: number, max: number): HTMLElement {
  const node = document.createElement("span");
  node.className = `battle-actor-${kind}`;
  const rest = document.createElement("span");
  rest.className = "battle-vital-max";
  rest.textContent = `/${max}`;
  node.append(vitalLabel(vitalTerm(kind)), vitalValue(` ${value}`), rest);
  return node;
}

/** 위 세 조각 구조를 유지하면서 값만 갈아끼운다. 구조가 없으면(구버전 DOM) textContent 로 폴백. */
function setVitalNode(node: Element, kind: "hp" | "mp", value: number, max: number): void {
  const valueNode = node.querySelector(".battle-vital-value");
  const maxNode = node.querySelector(".battle-vital-max");
  if (!valueNode || !maxNode) {
    node.textContent = `${vitalTerm(kind)} ${value}/${max}`;
    return;
  }
  maxNode.textContent = `/${max}`;
  // 포켓몬 피해 박자가 HP 숫자를 바와 같이 세는 중이면 건드리지 않는다(battleDom.countPokemonHp).
  if (kind === "hp" && (valueNode as HTMLElement).dataset?.hpCountdown) return;
  valueNode.textContent = ` ${value}`;
}

/** HP 상자 이름 글자. 별도 상자로 감싸야 긴 이름만 「…」로 줄고 옆의 Lv 는 남는다(D21). */
export function battleNameText(text: string): HTMLElement {
  const node = document.createElement("span");
  node.className = "battle-name-text";
  node.textContent = text;
  return node;
}

function actorStatusRow(actor: BattleBattlerSnapshot, battleFlow: BattleSnapshot["battleFlow"]): HTMLElement {
  const row = document.createElement("div");
  row.className = "battle-actor-status";
  row.dataset.recordId = actor.recordId;
  if (actor.defeated) row.classList.add("is-defeated");

  const name = document.createElement("span");
  name.className = "battle-actor-name";
  name.append(battleNameText(actor.name));
  if (actor.level) {
    const lv = document.createElement("span");
    lv.className = "battle-actor-level";
    // 라벨/값을 나눠 담는다 — 얼굴 카드 HUD 가 "라벨 배지 + 큰 숫자" 로 그리려면
    // 두 조각의 서식이 달라야 한다. 합친 textContent 는 "Lv 1" 로 한 노드일 때와 같다.
    const emeraldBox = isEmeraldMonsterStyle(store.getCurrent());
    lv.append(vitalLabel(emeraldBox ? "Lv" : activeSkin().id === "pokemon" ? "레벨" : "Lv"), vitalValue(emeraldBox ? `${actor.level}` : ` ${actor.level}`));
    name.append(lv);
  }

  const vitals = document.createElement("span");
  vitals.className = "battle-actor-vitals";
  const hp = vitalNode("hp", actor.hp, actor.maxHp);
  const mp = vitalNode("mp", actor.mp, actor.maxMp);
  vitals.append(hp, mp);

  const hpGauge = statBar("hp", actor.hp, actor.maxHp);
  const mpGauge = statBar("mp", actor.mp, actor.maxMp);
  // 얼굴 초상 — 유리 뼈대는 행 왼쪽 작은 초상, 얼굴 카드 HUD(boxes·ring)는 카드 머리에 크게 쓴다.
  const face = actorFaceNode(actor);
  if (face) row.append(face);
  row.append(name, vitals, hpGauge, mpGauge);
  // 3세대 내 몬스터 상자의 EXP 바(에메랄드 HUD 만 그린다). 값은 syncBattleParty 가 채운다.
  if (actor.monsterInstanceId && isEmeraldMonsterStyle(store.getCurrent())) {
    const exp = document.createElement("span");
    exp.className = "battle-actor-exp";
    exp.dataset.testid = `battle-actor-exp-${actor.recordId}`;
    const fill = document.createElement("span");
    fill.className = "battle-actor-exp-fill";
    exp.append(fill);
    row.append(exp);
  }
  const types = battleTypeBadges(actor);
  if (types) row.append(types);
  const role = actorRoleNode(actor);
  if (role) row.append(role);
  if (battleFlow === "gauge") {
    const gauge = document.createElement("span");
    gauge.className = "battle-actor-gauge";
    gauge.append(atbLabel(), atbValue(actor.gauge), atbBar(actor.gauge));
    row.append(gauge);
  }
  // 리미트·기력 게이지(battleGauges). 켠 전투의 아군만 값을 가져서 끈 프로젝트의 행은 그대로다.
  const limitNode = resourceGaugeNode("limit", actor, actor.limitGauge, LIMIT_GAUGE_MAX);
  if (limitNode) row.append(limitNode);
  const resource2Node = resourceGaugeNode("resource2", actor, actor.resource2, resource2MaxForHud());
  if (resource2Node) row.append(resource2Node);
  // 정면 스킨(필드 노드 없음)은 상태 배지를 행에 직접 단다 — 이름 셀 안은 rm2000 의
  // overflow:hidden 열에 잘린다(실측: 배지가 2px 조각으로만 보임). 배치는 스킨 CSS 책임.
  // DOM 맨 끝에 둬서 겹침 시 같은 z-index 의 다른 셀 위에 그려지게 한다.
  if (partyStatusRowsCarryIcons()) row.append(statusIconCluster(actor));
  return row;
}

/** 셀 우측의 역할 글자 한 자. 참조 스크린샷의 진형 배지(前/中/後) 자리인데 이 엔진에는
 *  진형 개념이 없다 — 대신 **실재하는** 직업명의 첫 글자를 쓴다(전사→"전"). 직업이 없으면 만들지 않는다.
 *  기본 CSS 에서 숨기고 얼굴 카드 HUD(_glass-variants.css)에서만 노출한다. */
function actorRoleNode(actor: BattleBattlerSnapshot): HTMLElement | null {
  if (!actor.classId) return null;
  const className = store.getCurrent().database.classes.find((entry) => entry.id === actor.classId)?.name;
  const initial = className?.trim().slice(0, 1);
  if (!initial) return null;
  const node = document.createElement("span");
  node.className = "battle-actor-role";
  node.dataset.testid = `battle-actor-role-${actor.recordId}`;
  node.setAttribute("aria-label", className ?? "");
  node.textContent = initial;
  return node;
}

/** 파티 행 왼쪽의 얼굴 초상. 얼굴은 낱장 파일(48×48) 한 장이라 통째로 그린다.
 *  얼굴 리소스가 없거나 URL 이 풀리지 않으면 노드를 만들지 않는다(가짜 플레이스홀더를 넣지 않는다). */
function actorFaceNode(actor: BattleBattlerSnapshot): HTMLElement | null {
  const project = store.getCurrent();
  const record = project.database.actors.find((entry) => entry.id === actor.recordId);
  if (!record) return null;
  const resourceId = actor.faceResourceId ?? record.faceResourceId ?? defaultActorFaceResourceId(record);
  if (!resourceId) return null;
  const url = resolveAssetResourceUrl(resourceId, { project });
  if (!url) return null;
  const node = document.createElement("span");
  node.className = "battle-actor-face";
  node.dataset.testid = `battle-actor-face-${actor.recordId}`;
  node.dataset.faceResourceId = resourceId;
  node.setAttribute("role", "img");
  node.setAttribute("aria-label", `${actor.name} 얼굴`);
  node.style.setProperty("--battle-face-url", `url("${url}")`);
  // 스킨 CSS(_vxace/_rm2000)는 아직 셀 크기 × 격자로 background 를 계산한다. 격자 1 · 열/행 0 이
  // "이미지 한 장을 셀 폭에 맞춰 통째로" 그리는 값이라, 스킨 CSS 를 건드리지 않고 낱장 얼굴을 그린다.
  node.style.setProperty("--battle-face-grid", "1");
  node.style.setProperty("--battle-face-col", "0");
  node.style.setProperty("--battle-face-row", "0");
  removeFaceNodeOnLoadError(node, url);
  return node;
}

/** 404 등 로드 실패 시 얼굴 노드를 DOM 에서 제거한다. 그러면 '얼굴 리소스가 없으면 노드를 만들지
 *  않는다'는 원칙이 404 에도 적용되어, vxace 스킨에서 셀 배경이 비고 테두리만 남지 않는다.
 *  vxace CSS 가 :not(:has(.battle-actor-face)) 로 열을 접으므로 레이아웃도 알아서 맞는다. */
function removeFaceNodeOnLoadError(node: HTMLElement, url: string): void {
  if (typeof Image === "undefined") return;
  const probe = new Image();
  probe.onerror = () => {
    node.remove();
  };
  probe.src = url;
}

function statBar(kind: "hp" | "mp" | "tp", value: number, max: number): HTMLElement {
  const bar = document.createElement("span");
  bar.className = `battle-stat-bar battle-stat-bar-${kind}`;
  const pct = hpPercent(value, max);
  bar.style.setProperty("--battle-stat", `${pct}%`);
  if (kind === "hp") bar.dataset.hpState = hpBarState(pct);
  return bar;
}

/** 포켓몬식 HP 바 색 구간: 초록(>50) · 노랑(21~50) · 빨강(≤20). */
export function hpBarState(pct: number): "high" | "mid" | "low" {
  return pct > 50 ? "high" : pct > 20 ? "mid" : "low";
}

type ResourceGaugeKind = "limit" | "resource2";

function resource2MaxForHud(): number {
  return resource2Max(store.getCurrent());
}

function resourceGaugeLabel(kind: ResourceGaugeKind): string {
  const project = store.getCurrent();
  return kind === "limit"
    ? limitGaugeConfig(project)?.label || "리미트"
    : resource2Config(project)?.label || "기력";
}

/** 배우 행 안의 자원 게이지 한 줄: 라벨 · 수치 · 막대. 값이 없는(끈) 자원은 만들지 않는다. */
function resourceGaugeNode(kind: ResourceGaugeKind, actor: BattleBattlerSnapshot, value: number | undefined, max: number): HTMLElement | null {
  if (value === undefined) return null;
  const label = resourceGaugeLabel(kind);
  const node = document.createElement("span");
  node.className = `battle-resource-gauge battle-resource-gauge-${kind}`;
  node.dataset.testid = `battle-${kind}-gauge-${actor.recordId}`;
  node.setAttribute("role", "meter");
  node.setAttribute("aria-label", label);
  node.setAttribute("aria-valuemin", "0");
  const labelNode = document.createElement("span");
  labelNode.className = "battle-resource-gauge-label";
  labelNode.textContent = label;
  const valueNode = document.createElement("span");
  valueNode.className = "battle-resource-gauge-value";
  const bar = document.createElement("span");
  bar.className = `battle-stat-bar battle-stat-bar-tp battle-resource-gauge-bar`;
  node.append(labelNode, valueNode, bar);
  writeResourceGauge(node, value, max);
  return node;
}

function writeResourceGauge(node: HTMLElement, value: number, max: number): void {
  const shown = Math.max(0, Math.min(max, Math.floor(value)));
  node.setAttribute("aria-valuemax", String(max));
  node.setAttribute("aria-valuenow", String(shown));
  node.classList.toggle("is-full", shown >= max);
  const valueNode = node.querySelector<HTMLElement>(".battle-resource-gauge-value");
  if (valueNode) valueNode.textContent = `${shown}/${max}`;
  node.querySelector<HTMLElement>(".battle-resource-gauge-bar")?.style.setProperty("--battle-stat", `${hpPercent(shown, max)}%`);
}

function syncResourceGauge(row: HTMLElement, kind: ResourceGaugeKind, value: number | undefined, max: number): void {
  const node = row.querySelector<HTMLElement>(`.battle-resource-gauge-${kind}`);
  if (value === undefined) {
    node?.remove();
    return;
  }
  if (node) writeResourceGauge(node, value, max);
}

/** 파티 공용 게이지. 파티 패널 맨 끝 한 줄 — 켠 전투(snapshot.partyGauge 존재)에서만 보인다. */
function syncPartyGaugeNode(party: HTMLElement, snapshot: BattleSnapshot): void {
  let node = party.querySelector<HTMLElement>(":scope > .battle-party-gauge");
  if (snapshot.partyGauge === undefined) {
    node?.remove();
    return;
  }
  const project = store.getCurrent();
  const max = partyGaugeMax(project);
  const label = partyGaugeConfig(project)?.label || "연계 게이지";
  if (!node) {
    node = document.createElement("div");
    node.className = "battle-resource-gauge battle-party-gauge";
    node.dataset.testid = "battle-party-gauge";
    node.setAttribute("role", "meter");
    node.setAttribute("aria-valuemin", "0");
    const labelNode = document.createElement("span");
    labelNode.className = "battle-resource-gauge-label";
    const valueNode = document.createElement("span");
    valueNode.className = "battle-resource-gauge-value";
    const bar = document.createElement("span");
    bar.className = "battle-stat-bar battle-stat-bar-tp battle-resource-gauge-bar";
    node.append(labelNode, valueNode, bar);
  }
  node.setAttribute("aria-label", label);
  const labelNode = node.querySelector<HTMLElement>(".battle-resource-gauge-label");
  if (labelNode) labelNode.textContent = label;
  writeResourceGauge(node, snapshot.partyGauge, max);
  // 이미 맨 끝이면 옮기지 않는다 — 매 틱 DOM 을 흔들지 않게.
  if (party.lastElementChild !== node) party.append(node);
}

function atbLabel(): HTMLElement {
  const label = document.createElement("span");
  label.className = "battle-atb-label";
  label.textContent = "ATB";
  label.setAttribute("aria-label", "ATB");
  return label;
}

/** 게이지 퍼센트 숫자(참조의 AP 수치에 대응). 기본 숨김, vxace 에서만 노출. */
function atbValue(gaugeValue: number): HTMLElement {
  const value = document.createElement("span");
  value.className = "battle-atb-value";
  value.textContent = `${Math.max(0, Math.min(100, Math.round(gaugeValue)))}%`;
  return value;
}

function atbBar(gaugeValue: number): HTMLElement {
  const bar = document.createElement("span");
  bar.className = "battle-atb-bar";
  bar.style.setProperty("--battle-atb", `${Math.max(0, Math.min(100, Math.round(gaugeValue)))}%`);
  return bar;
}

function stateIconToken(stateId: string): string {
  // 능력 증감은 `death`/`down` 검사보다 **먼저** 갈라야 한다. `state_attack_down` 은
  // "down" 을 품고 있어서 아래 폴백 순서로는 붉은 KO 배지로 렌더됐다(공격 하락 = 전투불능).
  const buff = buffIconToken(stateId);
  if (buff) return buff;
  if (stateId.includes("regen")) return "regen";
  if (stateId.includes("stop")) return "stop";
  if (stateId.includes("protect")) return "protect";
  if (stateId.includes("shell")) return "shell";
  // 변신(state_form_*) — 「바위 둔갑」 같은 id 의 stone 이 석화 배지로 떨어지지 않게 먼저 본다.
  if (stateId.includes("form_") || stateId.includes("transform")) return "transform";
  if (stateId.includes("taunt")) return "taunt";
  if (stateId.includes("berserk")) return "berserk";
  // 반응·표적 상태(2026-10-01) — 폴백(●)이면 반격·회피·리플렉·선고가 화면에서 구별되지 않는다.
  if (stateId.includes("counter")) return "counter";
  if (stateId.includes("cover")) return "cover";
  if (stateId.includes("evade") || stateId.includes("evasion")) return "evade";
  if (stateId.includes("reflect")) return "reflect";
  if (stateId.includes("reraise")) return "reraise";
  if (stateId.includes("doom")) return "doom";
  if (stateId.includes("petrify") || stateId.includes("stone")) return "petrify";
  if (stateId.includes("wet")) return "wet";
  if (stateId.includes("oil")) return "oiled";
  if (stateId.includes("toxic")) return "toxic";
  if (stateId.includes("poison")) return "poison";
  if (stateId.includes("burn")) return "burn";
  if (stateId.includes("freeze") || stateId.includes("frozen")) return "freeze";
  if (stateId.includes("sleep")) return "sleep";
  if (stateId.includes("paraly") || stateId.includes("bind")) return "paralysis";
  if (stateId.includes("blind") || stateId.includes("dark")) return "blind";
  if (stateId.includes("silence") || stateId.includes("mute")) return "silence";
  if (stateId.includes("confus") || stateId.includes("charm")) return "confuse";
  if (stateId.includes("death") || stateId.includes("down") || stateId.includes("ko")) return "death";
  return "burst";
}

/**
 * 능력 증감 상태의 배지 토큰. 저작 id 의 `attack|defense|agility|magic` + `up|down` 조합만
 * 읽는다 — 폴백(●)으로 떨어지면 공격 상승·방어 상승·재생이 화면에서 전부 같은 회색 점이 되어
 * 스크린샷으로 구별할 수 없다.
 */
function buffIconToken(stateId: string): string | null {
  const stat = stateId.includes("attack")
    ? "atk"
    : stateId.includes("defense")
      ? "def"
      : stateId.includes("agility") || stateId.includes("speed")
        ? "agi"
        : stateId.includes("magic")
          ? "mag"
          : null;
  if (!stat) return null;
  if (stateId.endsWith("_up") || stateId.includes("_up_")) return `${stat}-up`;
  if (stateId.endsWith("_down") || stateId.includes("_down_")) return `${stat}-down`;
  return null;
}

function stateIconImage(stateId: string): string | null {
  const project = store.getCurrent();
  const resourceId = project.database.states.find((state) => state.id === stateId)?.iconResourceId;
  return resourceId ? resolveAssetResourceUrl(resourceId, { project }) : null;
}

function stateName(stateId: string): string {
  return store.getCurrent().database.states.find((state) => state.id === stateId)?.name ?? stateId;
}

/**
 * 상태 지속 오라: 걸려 있는 상태의 battleAura 를 노드에 `data-battle-aura`(공백 구분)로 싣고,
 * 입자용 겹침 span 을 하나 둔다. 필터·입자 그림은 retro2003 CSS(28-retro-state-aura.css)가 소유한다.
 */
function syncBattleAura(node: HTMLElement, stateIds: readonly string[]): void {
  const auras = resolveBattlerAuras(stateIds, store.getCurrent().database.states);
  const key = auras.join(" ");
  if ((node.dataset.battleAura ?? "") === key) return;
  if (key) node.dataset.battleAura = key;
  else delete node.dataset.battleAura;
  node.querySelector(":scope > .battle-aura-layer")?.remove();
  if (!auras.length) return;
  const layer = document.createElement("span");
  layer.className = "battle-aura-layer";
  layer.setAttribute("aria-hidden", "true");
  for (const aura of auras) {
    const part = document.createElement("span");
    part.className = "battle-aura";
    part.dataset.aura = aura;
    layer.append(part);
  }
  node.append(layer);
  requestAnimationFrame(() => fitAuraLayerToSprite(node, layer));
}

/**
 * 오라 층을 노드가 아니라 **보이는 몸**(불투명 픽셀 상자)에 맞춘다. 도트 측면 스킨의 적 노드·그림 칸은 몸보다 훨씬 커서
 * (144px 칸의 아래 ⅓ 이 슬라임), 노드 기준 top 2% 에 둔 Z·말풍선이 몸에서 한 뼘 위 허공에 떴다(2026-10-02 실측).
 * 그림을 한 번 떠서 잰다 — 못 재면(배치 전·교차 출처) 노드 전체로 둔다.
 */
function fitAuraLayerToSprite(node: HTMLElement, layer: HTMLElement): void {
  const sprite = battlerSpriteNode(node);
  if (sprite === node || !layer.isConnected) return;
  void snapshotSprite(node, sprite, 1).then((snapshot) => {
    if (!snapshot || !layer.isConnected) return;
    const bounds = opaqueBounds(snapshot.source);
    if (!bounds) return;
    const { box } = snapshot;
    // 뒤집혀 그려진 그림은 가로 비율도 뒤집힌다.
    const left = snapshot.mirrored ? 1 - bounds.right : bounds.left;
    const right = snapshot.mirrored ? 1 - bounds.left : bounds.right;
    Object.assign(layer.style, {
      inset: "auto",
      left: `${box.left + box.width * left}px`,
      top: `${box.top + box.height * bounds.top}px`,
      width: `${box.width * (right - left)}px`,
      height: `${box.height * (bounds.bottom - bounds.top)}px`,
    });
  });
}

/** 힘 모으기(SkillRecord.chargeTurns) 예고 표식: 몸이 빛나고(CSS) 머리 위에 「기술 · 남은 차례」 띠가 뜬다. */
function syncGimmickMarks(node:HTMLElement,statuses:NonNullable<BattleBattlerSnapshot["gimmicks"]>):void {
  const key=JSON.stringify(statuses);if(node.dataset.gimmicks===key)return;node.dataset.gimmicks=key;
  node.querySelector(":scope > .battle-gimmick-marks")?.remove();if(!statuses.length)return;
  const host=document.createElement("span");host.className="battle-gimmick-marks";
  const labels={mark:"표식",airborne:"공중",trap:"설치",zone:"장판",summon:"지원",counter:"반격",cover:"엄호",absorb:"흡수",transform:"변신"};
  for(const s of statuses){const tag=document.createElement("span");tag.textContent=`${labels[s.kind]} ${s.kind==="mark"?s.stacks:s.kind==="absorb"?s.stored:s.turnsLeft}`;host.append(tag);
    if(s.kind==="summon"){const sheet=partyPixelSheet(s.resourceId??"party-pixel-animal-7");if(sheet){const sprite=document.createElement("span");sprite.className="battle-gimmick-summon";Object.assign(sprite.style,{backgroundImage:`url("${partyPixelSheetUrl(sheet)}")`,backgroundSize:`300% ${sheet.rows*100}%`,backgroundPosition:partyPixelBackgroundPosition(sheet,"idle_a")});host.append(sprite);}}
  }node.append(host);
}
function syncChargeMark(node: HTMLElement, charging: BattleBattlerSnapshot["charging"]): void {
  const key = charging ? `${charging.skillName} · ${charging.turnsLeft}` : "";
  if ((node.dataset.charging ?? "") === key) return;
  node.querySelector(":scope > .battle-charge-mark")?.remove();
  if (!charging) {
    delete node.dataset.charging;
    return;
  }
  node.dataset.charging = key;
  const mark = document.createElement("span");
  mark.className = "battle-charge-mark";
  mark.dataset.testid = "battle-charge-mark";
  mark.textContent = key;
  node.append(mark);
}

export function syncStatusIcons(node: HTMLElement, battler: BattleBattlerSnapshot): void {
  const existing = node.querySelector(".battle-status-icons");
  const next = statusIconCluster(battler);
  if (existing) existing.replaceWith(next);
  else node.append(next);
}

function statusIconCluster(battler: BattleBattlerSnapshot): HTMLElement {
  const cluster = document.createElement("span");
  cluster.className = "battle-status-icons";
  cluster.dataset.hasStages = battler.statStages && !battler.defeated ? "true" : "false";
  // 에메랄드 HP 상자: 쓰러진 칸에는 화상·혼란 알약을 남기지 않는다 — 「전투불능」 하나로 충분하고 알약이 빈 HP 바 앞 「HP」 글자를 덮는다(D26).
  const hideStatesWhenDefeated = battler.defeated && isEmeraldMonsterStyle(store.getCurrent());
  const states = (hideStatesWhenDefeated ? [] : battler.stateIds.slice(0, 4)).map((stateId) => ({ icon: stateIconToken(stateId), name: stateName(stateId), image: stateIconImage(stateId) }));
  const entries: { icon: string; name: string; image?: string | null }[] = battler.defeated ? [{ icon: "death", name: "전투불능" }, ...states] : states;
  // 능력치 단계 알약(ATK↑2·SPE↓1): 쓰러진 배틀러는 단계를 보이지 않는다. 상태 알약 뒤에 붙고 같은 클러스터 안이라 스킨별 배치 규칙을 그대로 탄다.
  const stagePills = battler.defeated ? [] : STAT_STAGE_KEYS.flatMap((stat) => {
    const stage = battler.statStages?.[stat] ?? 0;
    return stage === 0 ? [] : [{ stat, stage }];
  });
  for (const entry of entries) {
    const node = document.createElement("span");
    node.className = `battle-status-icon battle-status-icon-${entry.icon}`;
    // 글리프는 CSS ::before 에만 있어서 textContent 로는 잡힐 수 없다 — 상태가 실제로 화면에
    // 배지로 남았는지를 QA 가 집을 수 있도록 배틀러·토큰까지 들어있는 testid 를 단다.
    node.dataset.testid = `battle-status-${battler.id}-${entry.icon}`;
    node.dataset.statusIcon = entry.icon;
    node.dataset.statusName = entry.name;
    // 배지 글자는 저작한 상태 이름(게임의 언어)을 쓴다 — 한국어 게임에서 마비가 「PAR」로 떴다(2026-10-30).
    // 이름이 배지에 안 들어가는 영문 이름이면 CSS 의 3글자 약어(PSN·PAR…)로 남는다.
    const label = entry.icon === "death" || entry.icon.endsWith("-up") || entry.icon.endsWith("-down") ? null : stateBadgeLabel(entry.name);
    if (label) node.dataset.statusLabel = label;
    // 상태 아이콘 그림(StateRecord.iconResourceId)이 있으면 글자 배지 대신 그림을 보인다. 없으면 기존 배지 그대로.
    if (entry.image) {
      node.classList.add("battle-status-icon-image");
      node.style.backgroundImage = `url("${entry.image}")`;
    }
    node.setAttribute("role", "img");
    node.setAttribute("aria-label", entry.name);
    cluster.append(node);
  }
  // 문서 언어가 한국어면 우리말 이름 — 상태 아이콘(03-vxace-status-nodes.css 의 :lang(ko))과 같은 규칙이다.
  const stageLocale = document.documentElement.lang.toLowerCase().startsWith("ko") ? "ko" : "other";
  for (const { stat, stage } of stagePills) {
    const node = document.createElement("span");
    node.className = `battle-stage-pill battle-stage-pill-${stage > 0 ? "up" : "down"}`;
    node.dataset.testid = `battle-stage-${battler.id}-${stat}`;
    node.dataset.stageStat = stat;
    node.dataset.stage = String(stage);
    const arrows = Math.abs(stage);
    // 한국어 게임에서는 「방어↑1」처럼 우리말 이름을 쓴다 — 팝업은 「공격 하락」인데 배지만 「ATK↓」였다(HIG C-95).
    node.textContent = `${stageLocale === "ko" ? STAT_STAGE_LABELS[stat] : STAT_STAGE_ABBREVIATIONS[stat]}${stage > 0 ? "↑" : "↓"}${arrows}`;
    node.setAttribute("role", "img");
    node.setAttribute("aria-label", `${STAT_STAGE_LABELS[stat]} ${stage > 0 ? "+" : ""}${stage}단계`);
    cluster.append(node);
  }
  // 지닌 도구 알약(◆): 쓰러지지 않은 파티 몬스터가 아직 지닌 도구가 있을 때만. 열매는 쓰면 사라지므로 알약도 같이 사라진다.
  if (battler.heldItemId && !battler.defeated) {
    const held = store.getCurrent().database.items.find((item) => item.id === battler.heldItemId);
    const node = document.createElement("span");
    node.className = "battle-held-pill";
    node.dataset.testid = `battle-held-${battler.id}`;
    node.dataset.heldItemId = battler.heldItemId;
    node.textContent = "◆";
    node.title = held?.name ?? "지닌 도구";
    node.setAttribute("role", "img");
    node.setAttribute("aria-label", `지닌 도구: ${held?.name ?? battler.heldItemId}`);
    cluster.append(node);
  }
  return cluster;
}

/** 파티원 몬스터 9칸 시트 스프라이트. 상자 = 셀 × 2(적 도트와 같은 2배), 그림은 배경 300%×300%. */
function partyPixelSprite(name: string, sheet: PartyPixelSheet): HTMLElement {
  const box = sheet.box;
  const sprite = document.createElement("span");
  sprite.className = "battle-actor-sprite";
  sprite.dataset.testid = `battle-actor-sprite-${sheet.resourceId}`;
  sprite.dataset.rendering = "pixelated";
  // pixelSheet: placeOnBody·sprite() 가 발 여백을 (cell−4)/cell 로 재는 신호(적 도트 시트와 같은 규격).
  sprite.dataset.pixelSheet = sheet.resourceId;
  sprite.dataset.pixelCell = "idle";
  sprite.setAttribute("role", "img");
  sprite.setAttribute("aria-label", `${name} 전투 캐릭터`);
  const url = partyPixelSheetUrl(sheet);
  sprite.style.setProperty("--battle-sprite-frame-width", `${box}px`);
  sprite.style.setProperty("--battle-sprite-frame-height", `${box}px`);
  sprite.style.setProperty("--pixel-enemy-idle-ms", `${sheet.idleFrameMs * 4}ms`);
  sprite.style.backgroundImage = `url("${url}")`;
  sprite.style.backgroundSize = `300% ${sheet.rows * 100}%`;
  sprite.style.backgroundPosition = "0% 0%";
  // 대기 루프 키프레임(retro-pixel-enemy-idle)은 행 0 을 백분율로 옮긴다 — 행 수와 무관하게 0% 가 맨 윗줄이다.
  sprite.dataset.pixelRows = String(sheet.rows);
  return sprite;
}

function actorBattleImage(name: string, resourceId: string, url: string): HTMLElement {
  const uploadedSheet = uploadedBattleSheet(resourceId);
  if (charsetBattler(resourceId) || resourceId === "hero" || isGeneratedBattleActor(resourceId) || uploadedSheet) {
    // 생성 전투 시트는 144×384 새로 48×48 셀을 3열×8행으로 담는다(자산 계획서의 "3x8 battle sheet").
    // 48×64 로 잘리면 한 프레임에 아랫행 머리 16px 이 따라들어와 발밑에 쟘러기 스프라이트가 보인다.
    // Asset pixels are authored for the old 320×240 stage, so one source pixel maps
    // once through BATTLE_ASSET_PIXEL_SCALE into the 640×480 logical stage. Multiplying
    // by an additional 2 made each actor almost field-height after the stage migration.
    const frameW = BATTLE_SHEET_CELL * BATTLE_ASSET_PIXEL_SCALE;
    const frameH = BATTLE_SHEET_CELL * BATTLE_ASSET_PIXEL_SCALE;
    const sprite = document.createElement("span");
    sprite.className = "battle-actor-sprite";
    sprite.dataset.testid = `battle-actor-sprite-${resourceId}`;
    // 고해상도 짝(xBR 4배, 192px 셀)이 등록된 시트는 그걸 그린다. background-size 는 아래에서 논리 px 로
    // 고정되므로 화면 크기는 같고 밀도만 4배가 된다 — 몬스터(384px 원본)와 같은 급. 축소해 그리므로
    // pixelated 를 걷어야 가장자리가 계단으로 깨지지 않는다(`01-scene-base.css` 의 data-rendering 규칙).
    const hires = charsetBattler(resourceId) ? undefined : battlerHiresSheet(resourceId);
    if (charsetBattler(resourceId)) sprite.dataset.rendering = "pixelated";
    const sheetUrl = hires ? battlerHiresSheetUrl(hires) : url;
    if (hires) {
      sprite.dataset.rendering = "smooth";
      sprite.dataset.battlerSheetCell = String(hires.cellWidth);
    }
    // idle 애니메이션 조회와 정적 시트 복원에 필요한 것을 노드에 적어 둔다 — 포즈 전환은
    // 프로젝트 상태를 다시 조회하지 않고 이 값만 보아도 결정적이어야 하기 때문이다.
    sprite.dataset.battlerResourceId = resourceId;
    sprite.dataset.battlerSheetUrl = sheetUrl;
    sprite.setAttribute("role", "img");
    sprite.setAttribute("aria-label", `${name} 전투 캐릭터`);
    sprite.style.setProperty("--battle-sprite-frame-width", `${frameW}px`);
    sprite.style.setProperty("--battle-sprite-frame-height", `${frameH}px`);
    sprite.style.backgroundPosition = "0 0";
    sprite.style.backgroundSize = `${frameW * (uploadedSheet?.columns ?? BATTLE_SHEET_COLUMNS)}px ${frameH * (uploadedSheet?.rows ?? BATTLE_SHEET_ROWS)}px`;
    sprite.dataset.battlerSheetSize = sprite.style.backgroundSize;
    if (uploadedSheet) sprite.dataset.rendering = "pixelated";
    sprite.style.backgroundImage = `url("${sheetUrl}")`;
    if (charsetBattler(resourceId)) preloadCastSheet(sprite);
    return sprite;
  }
  const image = document.createElement("img");
  image.className = "battle-actor-image";
  image.alt = `${name} 전투 캐릭터`;
  image.src = url;
  return image;
}

const BATTLE_SHEET_CELL = 48;

/** 시전 시트 URL(걷기 칩 전투 시트에만 있다). 한 번 불러 보고 실패하면 기억해서 다시 쓰지 않는다. */
const castSheetState = new Map<string, "loading" | "ready" | "missing">();
function castSheetUrl(sprite: HTMLElement): string | undefined {
  const entry = charsetBattler(sprite.dataset.battlerResourceId);
  if (!entry) return undefined;
  const url = resolveAssetResourceUrl(`${entry.resourceId}-cast`, { project: store.getCurrent() });
  if (!url) return undefined;
  const state = castSheetState.get(url);
  if (state === "ready") return url;
  if (state === undefined && typeof Image !== "undefined") {
    castSheetState.set(url, "loading");
    const probe = new Image();
    probe.onload = () => castSheetState.set(url, "ready");
    probe.onerror = () => castSheetState.set(url, "missing");
    probe.src = url;
  }
  return undefined;
}

/** 시전 시트를 미리 받아 둔다 — 첫 마법 때 칸이 비지 않게(마운트 때 한 번). */
export function preloadCastSheet(sprite: HTMLElement): void {
  castSheetUrl(sprite);
}
const BATTLE_SHEET_COLUMNS = 3;
const BATTLE_SHEET_ROWS = 8;

/**
 * 프로젝트에 올린 전투 캐릭터 시트(kind battleCharset — 스토어 「파티 직업」 팩 등)의 모양. 번들 id 표(charsetBattler)에 없어도
 * 48px 칸 격자로 적힌 시트면 칸을 잘라 포즈를 그린다. 예전에는 id 로만 판정해 올린 144×384 시트가 통짜 <img> 로 서서
 * 24칸이 한 화면에 깔리고 움직이지 않았다(2026-10-31 스토어 검증). 3열×8행 = 24포즈 확장 시트(EXTENDED_POSE_FRAME),
 * 3열×2행 이상 = 5포즈 시트(POSE_FRAME). 칸 격자가 아니면 undefined(예전처럼 그림 한 장).
 */
function uploadedBattleSheet(resourceId: string): { readonly columns: number; readonly rows: number; readonly extended: boolean } | undefined {
  const asset = store.getCurrent().assets.uploaded[resourceId];
  if (!asset || asset.kind !== "battleCharset") return undefined;
  const cellW = asset.meta.frameWidth ?? BATTLE_SHEET_CELL;
  const cellH = asset.meta.frameHeight ?? BATTLE_SHEET_CELL;
  const { width, height } = asset.meta;
  if (cellW !== BATTLE_SHEET_CELL || cellH !== BATTLE_SHEET_CELL || !width || !height) return undefined;
  if (width % cellW !== 0 || height % cellH !== 0) return undefined;
  const columns = width / cellW;
  const rows = height / cellH;
  if (columns !== BATTLE_SHEET_COLUMNS || rows < 2) return undefined;
  return { columns, rows, extended: rows === BATTLE_SHEET_ROWS };
}

function isGeneratedBattleActor(resourceId: string): boolean {
  return resourceId.startsWith("generated-actor-") && resourceId.endsWith("-battle");
}


/** 던지는 사람(주인공 뒷모습) 그림 주소. 이 프로젝트의 트레이너가 이미 정한 뒷모습(troop.trainerSprite.back)을 먼저, 없으면 번들 hero_m.
 *  업로드 그림 id 면 업로드 주소. 새 그림을 만들지 않고 battle-trainers 번들만 쓴다. */
function captureThrowerUrl(): string {
  const project = store.getCurrent();
  const id = project.database.troops.find((troop) => troop.trainerSprite?.back)?.trainerSprite?.back ?? "hero_m";
  if (project.assets.uploaded[id]) return resolveAssetResourceUrl(id, { project }) ?? withInlineAsset("/assets/battle-trainers/hero_m/back.png");
  return withInlineAsset(/^[a-z][a-z0-9_]*$/u.test(id) ? `/assets/battle-trainers/${id}/back.png` : "/assets/battle-trainers/hero_m/back.png");
}

/** 던지는 사람의 던지기 시트(troop.trainerSprite.backThrow, 정사각 칸 × N, 마지막 칸 = 빈손 마무리). 없으면 undefined.
 *  뒷모습 그림이 손에 구슬을 그려 두었으면 엔진 구슬이 손을 떠날 때 마지막 칸으로 바꿔 구슬이 두 개 보이지 않게 한다. */
function captureThrowerSheetUrl(): string | undefined {
  const project = store.getCurrent();
  const id = project.database.troops.find((troop) => troop.trainerSprite?.back)?.trainerSprite?.backThrow;
  if (!id) return undefined;
  if (project.assets.uploaded[id]) return resolveAssetResourceUrl(id, { project }) ?? undefined;
  return /^[a-z][a-z0-9_]*$/u.test(id) ? withInlineAsset(`/assets/battle-trainers/${id}/throw.png`) : undefined;
}

/** 던지는 사람이 미끄러져 들어와 손을 휘두를 때까지(ms). 구슬은 이 뒤에 손에서 떠난다. */
export const CAPTURE_THROWER_LEAD_MS = 320;

/** 포획 아이템 id / captureProfile 에서 볼 시각 변종을 고른다. */
function resolveCaptureBallVariant(captureItemId: string | undefined): "standard" | "super" | "ultra" | "master" | "net" | "quick" | "timer" | "repeat" {
  if (!captureItemId) return "standard";
  const project = store.getCurrent();
  const item = project.database.items.find((record) => record.id === captureItemId);
  const condKind = item?.captureProfile?.condition?.kind;
  if (condKind === "type") return "net";
  if (condKind === "firstTurn") return "quick";
  if (condKind === "turns") return "timer";
  if (condKind === "repeat") return "repeat";
  const ballClass = item?.captureProfile?.ballClass;
  if (ballClass === "master") return "master";
  if (ballClass === "ultra") return "ultra";
  if (ballClass === "great") return "super";
  const token = `${captureItemId} ${item?.name ?? ""}`.toLowerCase();
  if (/master|마스터/.test(token)) return "master";
  if (/ultra|hyper|하이퍼|울트라/.test(token)) return "ultra";
  if (/super|great|슈퍼/.test(token)) return "super";
  if (/net|그물|네트/.test(token)) return "net";
  if (/quick|퀵/.test(token)) return "quick";
  if (/timer|타이머/.test(token)) return "timer";
  if (/repeat|리피트/.test(token)) return "repeat";
  return "standard";
}

/** 포획 구슬 시네마틱을 재생하고 총 소요 ms를 반환한다.
 *  (포켓몬 스킨) 주인공이 왼쪽에서 들어와 던진다(320ms) → 투척(480ms) → 흡수(240ms, 흰 섬광) → 흔들림(크리티컬 캡처는 1회 빠른 금속 락, 일반 성공은 3회, 실패는 0~3회, 음높이 상승 0.96+i*0.05) → 성공 반짝+3별 황금 버스트/실패 탈출(420ms).
 *  다른 스킨은 던지는 사람 없이 왼쪽 아래에서 구슬이 날아간다(옛 연출). */
export function playCaptureCinematic(
  field: HTMLElement,
  targetId: string,
  success: boolean,
  shakes?: 0 | 1 | 2 | 3,
  captureItemId?: string,
  criticalCapture?: boolean,
): number {
  const target = findBattlerNode(field, targetId);
  if (!target) return 0;
  const meta = getLatestCaptureMeta(targetId);
  const resolvedCaptureItemId = captureItemId ?? meta?.captureItemId;
  const isCritical = criticalCapture ?? meta?.criticalCapture ?? false;
  const ballVariant = resolveCaptureBallVariant(resolvedCaptureItemId);
  const rocks = isCritical ? 1 : success ? 3 : Math.max(0, Math.min(3, shakes ?? 3));
  const scene = field.closest<HTMLElement>(".battle-scene");
  // 던지는 사람은 포켓몬 스킨의 일반 전투 화면에만 선다(온필드 전투는 필드 스프라이트가 자리를 맡는다).
  const withThrower = scene?.dataset.battleUiStyle === "pokemon" && scene.dataset.battlePresentation !== "onField";
  const lead = withThrower ? CAPTURE_THROWER_LEAD_MS : 0;
  // 구슬이 날아가 앉는 곳 = 상대 몸통 한가운데(그림 상자의 발끝에서 28% 위). 발끝(--battle-node-y)에 앉으면 아군 HUD 상자에 절반이 가렸다.
  const fieldRect = field.getBoundingClientRect();
  const fieldScale = field.offsetWidth > 0 ? fieldRect.width / field.offsetWidth : 1;
  const local = (rect: DOMRect, fx: number, fy: number): { x: number; y: number } => ({
    x: (rect.left + rect.width * fx - fieldRect.left) / fieldScale,
    y: (rect.top + rect.height * fy - fieldRect.top) / fieldScale,
  });
  const targetImage = target.querySelector<HTMLElement>(".battle-enemy-image, .battle-actor-image") ?? target;
  const targetRect = targetImage.getBoundingClientRect();
  const hasGeometry = fieldRect.width > 0 && targetRect.width > 0;
  const toPoint = hasGeometry ? local(targetRect, 0.5, 0.84) : undefined;
  const toX = toPoint ? `${toPoint.x.toFixed(1)}px` : (target.style.getPropertyValue("--battle-node-x") || "70%");
  const toY = toPoint ? `${toPoint.y.toFixed(1)}px` : (target.style.getPropertyValue("--battle-node-y") || "35%");
  const at = (fn: () => void, ms: number): void => {
    scheduleBattleTimer(fn, ms);
  };
  const spawn = (className: string, life: number, setup?: (node: HTMLElement) => void): HTMLElement => {
    const node = document.createElement("span");
    node.className = className;
    node.style.setProperty("--orb-to-x", toX);
    node.style.setProperty("--orb-to-y", toY);
    setup?.(node);
    field.append(node);
    at(() => node.remove(), life);
    return node;
  };
  let thrower: HTMLImageElement | undefined;
  let orbFrom: { x: string; y: string } | undefined;
  if (withThrower) {
    thrower = document.createElement("img");
    thrower.className = "battle-capture-thrower";
    thrower.dataset.testid = "battle-capture-thrower";
    thrower.alt = "";
    thrower.src = captureThrowerUrl();
    // 내 몬스터가 서 있는 칸에 그대로 선다(그림 128px 정사각 = 몬스터 상자와 같은 크기).
    const mine = field.querySelector<HTMLElement>(".battle-actor-group .battle-actor");
    const mineRect = mine?.getBoundingClientRect();
    if (mineRect && mineRect.width > 0 && fieldRect.width > 0) {
      const box = local(mineRect, 0, 0);
      thrower.style.left = `${box.x.toFixed(1)}px`;
      thrower.style.top = `${box.y.toFixed(1)}px`;
      thrower.style.bottom = "auto";
      thrower.style.width = `${(mineRect.width / fieldScale).toFixed(1)}px`;
      // 손: 뒷모습이 들고 있는 구슬 자리(그림 상자의 0.80, 0.36) — 엔진 구슬은 여기서 떠난다.
      const hand = local(mineRect, 0.8, 0.36);
      orbFrom = { x: `${hand.x.toFixed(1)}px`, y: `${hand.y.toFixed(1)}px` };
    }
    field.append(thrower);
    // 구슬이 손을 떠나는 순간 그림 속 구슬을 지운다: 던지기 시트의 마지막 칸(빈손 마무리)으로 바꾼다. 미리 불러 두고, 못 불러오면 뒷모습 그대로 둔다.
    const sheetUrl = captureThrowerSheetUrl();
    if (sheetUrl) {
      const sheet = new Image();
      const startedAt = performance.now();
      sheet.onload = () => {
        if (sheet.naturalHeight <= 0 || sheet.naturalWidth < sheet.naturalHeight * 2) return;
        const frames = Math.max(2, Math.round(sheet.naturalWidth / sheet.naturalHeight));
        const stepMs = Math.max(55, Math.floor(lead / frames));
        for (let fi = 0; fi < frames; fi += 1) {
          const pct = frames > 1 ? (fi * 100) / (frames - 1) : 100;
          const fireAt = Math.max(0, fi * stepMs - (performance.now() - startedAt));
          at(() => {
            if (!thrower) return;
            thrower.src = sheet.src;
            thrower.style.objectFit = "cover";
            thrower.style.objectPosition = `${pct.toFixed(2)}% 100%`;
            if (fi === frames - 1) thrower.dataset.throwFrame = "last";
          }, fireAt);
        }
      };
      sheet.src = sheetUrl;
    }
    // 내 몬스터는 던지는 동안 자리를 비켜 준다(같은 자리에 주인공이 선다).
    field.classList.add("battle-capture-thrower-active");
    // 구슬이 손을 떠나 날아가는 동안 주인공이 팔을 거둬 나간다 — 흔들림 내내 서 있지 않는다.
    at(() => thrower?.classList.add("battle-capture-thrower-out"), lead + 360);
    at(() => { thrower?.remove(); field.classList.remove("battle-capture-thrower-active"); }, lead + 360 + 260);
  }
  const orb = document.createElement("span");
  orb.className = "battle-capture-orb";
  orb.dataset.testid = "battle-capture-orb";
  orb.dataset.shakes = String(rocks);
  orb.dataset.ballVariant = ballVariant;
  if (isCritical) orb.dataset.criticalCapture = "true";
  orb.style.setProperty("--orb-to-x", toX);
  orb.style.setProperty("--orb-to-y", toY);
  if (orbFrom) {
    orb.classList.add("battle-capture-orb-from-hand");
    orb.style.setProperty("--orb-from-x", orbFrom.x);
    orb.style.setProperty("--orb-from-y", orbFrom.y);
  }
  // 구슬은 던지는 손짓이 끝난 뒤에 나타난다.
  at(() => { field.append(orb); playMonsterSfxNow("ball-throw", 1, isCritical ? 1.18 : 1); }, lead);
  const ROCK_MS = isCritical ? 340 : 420;
  const REST_MS = isCritical ? 220 : 340;
  at(() => {
    target.classList.add("battle-capture-absorbed");
    spawn("battle-capture-flash", 340);
  }, lead + 460);
  let clock = lead + (isCritical ? 640 : 720);
  for (let i = 0; i < rocks; i += 1) {
    const pitchRate = isCritical ? 1.16 : 0.96 + i * 0.05;
    at(() => {
      orb.classList.remove("battle-orb-shake");
      void orb.offsetWidth;
      orb.classList.add("battle-orb-shake");
      orb.dataset.rock = String(i + 1);
      playMonsterSfxNow("ball-shake", 1, pitchRate);
    }, clock);
    clock += ROCK_MS + REST_MS;
  }
  at(() => {
    orb.classList.remove("battle-orb-shake");
    if (success) {
      orb.classList.add("battle-orb-caught");
      playMonsterSfxNow("capture-success", 1, isCritical ? 1.06 : 1);
      // 3-star golden burst fanning above the locked ball
      const starOffsets: readonly (readonly [number, number, number])[] = [
        [-26, -34, 0],
        [0, -44, 60],
        [26, -34, 120],
      ];
      for (const [dx, dy, delayMs] of starOffsets) {
        at(() => {
          spawn("battle-capture-star", 680, (node) => {
            node.dataset.testid = "battle-capture-star";
            node.style.setProperty("--star-dx", `${dx}px`);
            node.style.setProperty("--star-dy", `${dy}px`);
          });
        }, delayMs);
      }
      for (let i = 0; i < 6; i += 1) {
        const angle = (Math.PI * 2 * i) / 6 - Math.PI / 2;
        spawn("battle-capture-spark", 620, (node) => {
          node.style.setProperty("--spark-dx", `${Math.round(Math.cos(angle) * 46)}px`);
          node.style.setProperty("--spark-dy", `${Math.round(Math.sin(angle) * 46)}px`);
        });
      }
    } else {
      orb.classList.add("battle-orb-burst");
      target.classList.remove("battle-capture-absorbed");
      target.classList.add("battle-capture-escaped");
      at(() => target.classList.remove("battle-capture-escaped"), 420);
      spawn("battle-capture-flash battle-capture-flash-escape", 340);
      playMonsterSfxNow("ball-break");
    }
  }, clock);
  const total = clock + 420;
  at(() => {
    orb.remove();
    thrower?.remove();
    field.classList.remove("battle-capture-thrower-active");
    // 성공 시 런타임 스냅샷에서 적이 사라지므로 잔류 노드도 정리한다.
    if (success) target.remove();
  }, total);
  return total;
}
