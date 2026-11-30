import { battleContactBounds } from "@/battle/battleContactGeometry";
import { battleCharacterMotion, setBattleMotionContext } from "@/player/battleMotionContext";
import type { CharacterMotionProfile } from "@/battle/characterMotion";
const characterProfiles=new WeakMap<HTMLElement,CharacterMotionProfile>();
import { sampleBasicMotion } from "@/battle/battleMotionProgram";
import { beginEnemyCollapse } from "@/player/battleEnemyCollapse";
import { animateBattleItemMotion, battleItemRecordForEntry, classifyBattleItem, isThrownItemKind } from "@/player/battleItemMotion";
import { animateRetroSkillFx, battleEntrySkillRecord, clearRetroSkillFx, driveRetroClassSkill, isRetroClassSkillActor, preloadRetroClassSkillFx, preloadRetroSkillFx, retroSkillForEntry, setRetroSkillEntry, type RetroSkillRecipe } from "@/player/retroSkillChoreography";
import { CAST_TYPES, EXTENDED_POSE_FRAME, castTypeForSkill, type CastType, type ExtendedBattlerPose } from "@/battle/battlePose";
import { isExtendedPixelGrid } from "@/assets/pixelEnemyGrid";
import { pixelEnemyHasCell, pixelEnemySheet, type PartyPixelCell, type PixelEnemyExtraCell, type PixelEnemySheet, type RetroMonsterCell } from "@/assets/pixelEnemySheets";
import { store } from "@/project/store";
import { enemyLungeOwnFactor, pixelEnemyLungeProfile, resolveBattleStaging } from "@/project/battleStaging";
import { retroRosterClass } from "@/assets/retroRoster";
import type { BattleTimelineEntrySnapshot } from "@/battle/types";
import type { BattleSnapshot } from "@/battle/runtime";
import type { BattleActionBeat } from "@/player/battleActionBeats";
import type { DamageFeedback } from "@/player/battleSequencer";
import { scheduleBattleTimer } from "@/player/battleTimerScope";
import { clearEnemyStillMotion, enemyDeath, enemyHit, enemyIdle, enemyLunge, enemyRecover, enemyWindup, stillMotionOptionsFor, type EnemyStillMotionOptions } from "@/player/battleEnemyStillMotion";
import { resolveEnemyStillMotion } from "@/project/enemyStillMotion";
import { playBattleSample, preloadBattleSamples } from "@/player/battleSeSamples";

type Pose = ExtendedBattlerPose;
type PaintPose = (node: HTMLElement, pose: Pose) => void;
const actorRecipes = new WeakMap<HTMLElement, RetroSkillRecipe>();
const painters = new WeakMap<HTMLElement, PaintPose>();
const cursors = new WeakMap<HTMLElement, number>();
const currentEntries = new WeakMap<HTMLElement, BattleTimelineEntrySnapshot>();
const hitGenerations = new WeakMap<HTMLElement, number>();
const pixelEnemyHitCounts = new WeakMap<HTMLElement, number>();
const visualKinds = new Set(["action", "damage", "healing", "miss", "capture", "stateUpkeep", "stateRecovery"]);
const reduced = () => window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false;

/** 엔진 연출이 이 적 노드에 쓸 수 있는 단계 — 설정 모드(all·stillOnly·off)와 그림 소유자로 정해진다. */
function stillOptions(node: HTMLElement): EnemyStillMotionOptions {
  return stillMotionOptionsFor(node, node.querySelector<HTMLElement>(".battle-enemy-image"), resolveEnemyStillMotion(store.getCurrent()));
}

/** 포즈 원장과 별개인 짧은 연출 포즈. 기존 시트/idle 스트립 처리기를 그대로 통과한다. */
export function retroMotionPose(node: HTMLElement, pose: Pose, paint: PaintPose): Pose {
  painters.set(node, paint);
  if (node.dataset.battlerExtended === "true") return extendedMotionPose(node, pose);
  // 도트 적 시트는 칸을 retroPixelEnemyCell 이 고른다. 의미 포즈만 그대로 통과시킨다.
  if (node.dataset.pixelEnemy) return node.classList.contains("defeated") || pose === "dead" ? "dead" : "idle";
  // 파티원 몬스터 9칸 시트(2차 로스터)도 같다 — 칸은 retroPartyPixelCell 이 고른다. 승리·격파만 의미 포즈로 남긴다.
  if (node.dataset.pixelParty) return node.classList.contains("defeated") || pose === "dead" ? "dead" : pose === "victory" ? "victory" : "idle";
  if (pose === "dead") {
    if (!node.dataset.retroKo && node.classList.contains("battle-actor")) {
      node.dataset.retroKo = reduced() ? "settled" : "stagger";
      scheduleBattleTimer(() => {
        if (!node.isConnected || !node.classList.contains("defeated")) return;
        node.dataset.retroKo = "settled";
        paint(node, "dead");
      }, 160);
    }
    return node.dataset.retroKo === "stagger" ? "hit" : "dead";
  }
  delete node.dataset.retroKo;
  if (node.dataset.retroVictory === "true") return "victory";
  if (node.dataset.retroHurt === "true") return "hit";
  if (node.dataset.retroBeat) {
    if (node.dataset.retroAction === "cast" || node.dataset.retroAction === "defend") return "defend";
    return node.dataset.retroBeat === "impact" ? "attack" : "idle";
  }
  return pose;
}

function paint(node: HTMLElement, pose: Pose): void { painters.get(node)?.(node, pose); }

/** 연계기 동료(battleComboPartners)가 비트 밖에서 칸을 고른다. undefined 면 놓아 준다. */
export function setRetroPartnerFrame(node: HTMLElement, frame: Pose | undefined): void {
  if (frame) node.dataset.retroTransient = frame;
  else delete node.dataset.retroTransient;
  transientGenerations.set(node, (transientGenerations.get(node) ?? 0) + 1);
  paint(node, "idle");
}

/** 표시 계층이 이미 한 번 그린 배틀러를 현재 연출 상태로 다시 그린다. */
export function repaintRetroBattler(node: HTMLElement): void { paint(node, "idle"); }

/**
 * 지금 그릴 칸이 시전 칸(cast_charge/raise/release, skill 제외)이고 이 행동에 마법 종류가 붙어 있으면
 * 시전 시트의 (종류, 단계)를 돌려준다. 준비=1, 영창=2, 방출=3. 표시 계층(applyBattlerPose)이 시전 시트로 그린다.
 */
export function retroCastFrameFor(node: HTMLElement, pose: Pose): { readonly type: CastType; readonly step: 1 | 2 | 3 } | undefined {
  const type = node.dataset.retroCast as CastType | undefined;
  if (!type || !CAST_TYPES.includes(type) || !(node.dataset.retroBeat || node.dataset.retroClassSkill)) return undefined;
  const step = pose === "cast_charge" ? 1 : pose === "cast_raise" ? 2 : pose === "cast_release" ? 3 : undefined;
  return step ? { type, step } : undefined;
}

/** 시퀀서가 실제로 소비하는 시각 엔트리만 따라간다. 마지막 결과는 이미 다음 행동일 수 있다. */
export function initRetroMotion(field: HTMLElement, snapshot: BattleSnapshot): void {
  setBattleMotionContext(field,snapshot);
  cursors.set(field, snapshot.timeline.at(-1)?.sequence ?? -1);
  const battlers = [...snapshot.actors, ...snapshot.enemies];
  preloadRetroSkillFx(battlers);
  preloadRetroClassSkillFx(battlers);
}

export function retroActionMotion(field: HTMLElement, beat: BattleActionBeat | undefined, snapshot: BattleSnapshot): void {
  setBattleMotionContext(field,snapshot);
  if (!beat) clearRetroSkillFx(field);
  const nodes = [...field.querySelectorAll<HTMLElement>(".battle-actor, .battle-enemy")];
  const matchesUser = (node: HTMLElement) => node.dataset.recordId === beat?.userId || node.dataset.testid === beat?.userId
    || snapshot.actors.some((actor) => actor.id === beat?.userId && actor.recordId === node.dataset.recordId);
  const user = nodes.find((node) => !node.classList.contains("defeated") && matchesUser(node)) ?? nodes.find(matchesUser);
  for (const node of nodes) {
    node.classList.remove("battle-motion-knockback", "battle-motion-target");
    if (node === user && beat) continue;
    // 직업 스킬 재생기가 움직이는 배우는 재생기가 끝낼 때까지 그대로 둔다(전체기의 엔트리 사이 정리가 연출을 끊었다).
    if (isRetroClassSkillActor(node)) continue;
    if (node.dataset.retroBeat) {
      delete node.dataset.retroBeat;
      delete node.dataset.retroAction;
      delete node.dataset.retroSkill;
      delete node.dataset.retroItemThrow;
      actorRecipes.delete(node);
      delete node.dataset.retroReach;
      delete node.dataset.retroStyle;
      cancelQuietly(approachAnimations.get(node));
      approachAnimations.delete(node);
      if (node.dataset.pixelEnemy || node.dataset.pixelParty) resetPixelEnemy(node);
      beatGenerations.set(node, (beatGenerations.get(node) ?? 0) + 1);
      delete node.dataset.retroFrame;
      paint(node, node.classList.contains("defeated") ? "dead" : "idle");
      if (node.classList.contains("battle-enemy") && stillOptions(node).level !== "off" && !node.classList.contains("defeated")) enemyIdle(node, stillOptions(node));
    }
  }
  if (beat?.targetMotion === "knockback") {
    // 전투 id(enemy-2 등)가 먼저다 — 같은 종족 둘이면 recordId 로는 첫째가 맞은 것처럼 보였다.
    const target = nodes.find((node) => node.dataset.testid === beat.targetId)
      ?? nodes.find((node) => node.dataset.recordId === beat.targetId
        || snapshot.actors.some((actor) => actor.id === beat.targetId && actor.recordId === node.dataset.recordId));
    target?.classList.add("battle-motion-target", "battle-motion-knockback");
  }
  if (!beat || !user) return;
  // 직업 스킬 96종(계약 retroClassSkills)과 몬스터 스킬 42종(계약 retroMonsterSkills): 타임라인 재생기가
  // 포즈·이동·이펙트를 모두 소유한다. 몬스터는 도트 시트 칸(retroPixelCell)을 재생기가 고른다.
  {
    const entry = currentEntries.get(field);
    if (beat.kind === "approach" && entry) cursors.set(field, entry.sequence);
    if (driveRetroClassSkill(field, user, beat, entry, snapshot.timeline, (node) => paint(node, "idle"))) {
      user.dataset.retroBeat = beat.kind;
      user.dataset.retroAction = "skill";
      user.style.setProperty("--retro-beat-ms", `${Math.max(1, beat.durationMs)}ms`);
      return;
    }
  }
  if (beat.kind === "approach") {
    const entry = currentEntries.get(field) ?? snapshot.timeline.find((item) => item.sequence > (cursors.get(field) ?? -1)
      && visualKinds.has(item.kind) && (item.userRecordId === beat.userId || item.userId === beat.userId));
    if (entry) cursors.set(field, entry.sequence);
    const character=battleCharacterMotion(field,entry?.userRecordId??user.dataset.recordId);
    if(character){characterProfiles.set(user,character);user.dataset.characterMotion=character.style;}
    const skill = entry?.commandKind === "skill"
      ? battleEntrySkillRecord(entry) : undefined;
    const recipe = user.classList.contains("battle-actor") ? retroSkillForEntry(entry,field) : undefined;
    if (recipe) { actorRecipes.set(user, recipe); user.dataset.retroSkill = recipe.fx; }
    else { actorRecipes.delete(user); delete user.dataset.retroSkill; }
    user.dataset.retroFinisher = String(Boolean(skill?.limitSkill || (skill?.power ?? 0) >= 100));
    user.dataset.retroAction = user.classList.contains("battle-enemy") ? "enemy"
      : entry?.commandKind === "defend" ? "defend"
        : entry?.commandKind === "item" && user.dataset.battlerExtended === "true" ? "item"
          // 공격력으로 치는 기술(검격 등)은 걸어가서 벤다. 나머지 기술은 제자리 시전.
          : recipe ? (recipe.approach === "still" ? "cast" : "attack")
          : entry && entry.commandKind === "skill" && isMeleeEntry(entry) ? "attack"
            : entry?.commandKind === "skill" || entry?.commandKind === "item" ? "cast" : "attack";
    const itemRecord = entry?.commandKind === "item" ? battleItemRecordForEntry(entry) : undefined;
    const itemVisual = entry?.commandKind === "item" ? classifyBattleItem(itemRecord) : undefined;
    if (itemVisual && isThrownItemKind(itemVisual)) user.dataset.retroItemThrow = "true";
    else delete user.dataset.retroItemThrow;
    // 마법 종류별 시전 칸(cast 시트). 걷기 칩 시트가 아니면 기존 시전 칸으로 떨어진다.
    const castType = recipe?.cast ?? (user.dataset.retroAction === "cast" && skill ? castTypeForSkill(skill) : undefined);
    if (castType) user.dataset.retroCast = castType;
    else delete user.dataset.retroCast;
    // 이 스킨은 날아가는 투사체 애니메이션을 띄우지 않는다(battleDom). 그 소리도 함께 빠지므로 표시해 두고 방출음을 낸다.
    user.dataset.retroMuted = String(isTravellingEffect(entry?.animation));
    // 차례의 반 걸음 위치에서 출발한다. 화면 배율을 이동 거리에 다시 곱하지 않는다.
    user.style.setProperty("--retro-start", user.dataset.retroCommand === "true" ? "-16px" : "0px");
    // 근접 공격은 대상 적 앞까지 실제로 걸어간다(retroWalk 가 DOM 좌표로 잰다). 못 재면 72px.
    // 가로만 가면 뒷줄 적을 공중에서 친다 — 대상의 발 높이까지 세로로도 간다(--retro-travel-y).
    const walk = entry && user.dataset.retroAction === "attack" && user.classList.contains("battle-actor") ? retroWalk(field, entry) : undefined;
    user.style.setProperty("--retro-travel-y", `${walk?.dy ?? 0}px`);
    user.style.setProperty("--retro-travel", user.dataset.retroAction === "defend" ? "0px"
      : ["cast", "item"].includes(user.dataset.retroAction) ? "-16px"
        : `${-(walk?.distance ?? 72)}px`);
    // 근접은 직업별 접근(질주·도약·순간이동·섬광). 거리를 못 쟀으면(감속 모드 등) 예전 걷기 키프레임.
    if (walk && walk.distance!==0) user.dataset.retroStyle = recipe && recipe.approach !== "still" ? recipe.approach : character ? characterApproachStyle(character) : retroApproachStyle(entry?.userRecordId ?? user.dataset.recordId);
    else delete user.dataset.retroStyle;
    if(character?.style==="ranged"&&entry?.commandKind==="attack"&&!user.dataset.pixelParty){user.dataset.retroAction="cast";user.style.setProperty("--retro-travel","0px");}
    if (user.dataset.pixelParty && entry) {
      // 파티원 몬스터 시트: 걷기 칩용 접근 방식(질주·도약·순간이동)이 아니라 적 도트와 같은 이동(hop·swoop·stomp·dash·float)을 쓴다.
      // 대상 적 앞까지의 거리(retroWalk)를 그대로 쓰되 가로는 왼쪽 방향이다(animatePixelEnemyBeat 가 뒤집는다).
      delete user.dataset.retroStyle;
      user.dataset.retroReach = walk ? "melee" : "ranged";
      user.style.setProperty("--retro-enemy-dx", `${walk?.distance ?? 18}px`);
      user.style.setProperty("--retro-enemy-dy", `${walk?.dy ?? 0}px`);
    }
    if (user.dataset.pixelEnemy && entry) {
      // 도트 적: 근접 공격은 대상 아군 앞까지 뛰어/날아간다. 그 밖의 기술은 제자리에서 반 걸음만 나선다.
      const reach = retroEnemyReach(field, entry);
      user.dataset.retroReach = reach ? "melee" : "ranged";
      user.style.setProperty("--retro-enemy-dx", `${reach?.dx ?? 18}px`);
      user.style.setProperty("--retro-enemy-dy", `${reach?.dy ?? 0}px`);
    }
    if (user.dataset.charsetEnemy && entry) {
      // 사람 적(걷기 칩 전투 시트): 아군 배우와 같은 칸 순서(걷기·젖힘·휘두름·시전)와 같은 걸음 키프레임을 쓴다.
      // 다른 점은 방향뿐이다 — 이동량이 양수(오른쪽, 아군 쪽)다. 근접이면 대상 아군 앞까지 걷고, 기술은 반 걸음 나와 시전한다.
      const reach = retroEnemyReach(field, entry);
      const enemySkill = entry.commandKind === "enemySkill" ? battleEntrySkillRecord(entry) : undefined;
      user.dataset.retroAction = !reach && enemySkill ? "cast" : "attack";
      user.dataset.retroReach = reach ? "melee" : "ranged";
      const enemyCast = user.dataset.retroAction === "cast" && enemySkill ? castTypeForSkill(enemySkill) : undefined;
      if (enemyCast) user.dataset.retroCast = enemyCast;
      else delete user.dataset.retroCast;
      user.dataset.retroFinisher = String((enemySkill?.power ?? 0) >= 100);
      user.style.setProperty("--retro-travel", `${reach ? reach.dx : 16}px`);
      user.style.setProperty("--retro-travel-y", `${reach?.dy ?? 0}px`);
    }
  }
  animateRetroSkillFx(field, user, beat);
  animateBattleItemMotion(field, user, currentEntries.get(field), beat);
  user.dataset.retroBeat = beat.kind;
  user.style.setProperty("--retro-beat-ms", `${Math.max(1, beat.durationMs)}ms`);
  if (user.classList.contains("battle-enemy")) driveEnemyStillBeat(user, beat);
  if (user.dataset.battlerExtended === "true") animateExtendedBeat(user, beat);
  else if (user.dataset.pixelEnemy || user.dataset.pixelParty) animatePixelEnemyBeat(user, beat);
  else paint(user, "idle");
}

export function retroDamage(node: HTMLElement | null, feedback: DamageFeedback, lethal: boolean): void {
  if (!node) return;
  if (node.classList.contains("battle-enemy") && !feedback.healing && !feedback.miss && feedback.amount > 0) {
    const opts = stillOptions(node);
    if (opts.level !== "off") {
      if (lethal) enemyDeath(node, opts);
      else enemyHit(node, opts);
    }
  }
  if (node.dataset.pixelEnemy || node.dataset.pixelParty) {
    if (node.dataset.pixelParty && feedback.miss) { transientPose(node, "evade", 240); return; }
    if (feedback.healing || feedback.miss || feedback.amount <= 0) return;
    // 맞은 칸을 잠깐 보이고, 막타면 그 뒤 녹아내린 칸(dead)으로 넘어간다.
    if (lethal) {
      node.classList.add("defeated");
      if (node.classList.contains("battle-enemy")) beginEnemyCollapse(node);
    }
    // 16칸 시트가 방어 중(방어 명령·방어 상승 상태)에 맞으면: 짧게 막는 칸(guard) → 맞은 칸. 막타는 막지 못한다.
    const guarded = node.dataset.battlerDefending === "true" || node.dataset.battlerGuarded === "true";
    if (!lethal && node.dataset.pixelEnemy && guarded && nodeHasCell(node, "guard")) {
      transientSequence(node, [["guard", 160], ["hit", 220]]);
      return;
    }
    // 20칸 시트: 연속된 피격은 hit ↔ hit_b 를 번갈아 흔들림이 읽힌다(막타는 항상 hit). hit_b 칸이 없는 시트는 예전과 같다.
    const hits = (pixelEnemyHitCounts.get(node) ?? 0) + 1;
    pixelEnemyHitCounts.set(node, hits);
    const second = !lethal && node.dataset.pixelEnemy !== undefined && hits % 2 === 0 && nodeHasCell(node, "hit_b");
    transientPose(node, second ? "hit_b" : "hit", lethal ? 200 : 380);
    return;
  }
  if (node.dataset.battlerExtended === "true" && feedback.miss) {
    transientPose(node, "evade", 240);
    return;
  }
  if (node.dataset.battlerExtended === "true" && !feedback.healing && !feedback.miss && feedback.amount === 0) {
    // 막아낸 0 피해에는 히트스톱 종료 콜백이 없다. 짧은 방어 피격 칸만 자체 복귀한다.
    transientPose(node, node.dataset.battlerDefending === "true" ? "guard_hit" : "hit", 220);
    return;
  }
  if (feedback.healing || feedback.miss || feedback.amount <= 0) return;
  if (lethal && node.classList.contains("battle-enemy")) {
    // 원장의 syncEnemyNode가 기본 파편을 생성하기 전에 격파 상태를 예약한다.
    node.classList.add("defeated");
    beginEnemyCollapse(node);
    return;
  }
  if (!ownsRetroHurtFrame(node)) return;
  hitGenerations.set(node, (hitGenerations.get(node) ?? 0) + 1);
  node.dataset.retroHurt = "true";
  if (node.dataset.battlerExtended === "true") node.dataset.retroHurtFrame = node.dataset.battlerDefending === "true" ? "guard_hit" : "hit";
  paint(node, lethal ? "dead" : "hit");
}

/** 맞은 칸(hit·guard_hit)을 히트스톱 동안 붙들었다가 retroHitRelease 로 푸는 배틀러 — 아군, 그리고 걷기 칩 시트를 쓰는 사람 적. */
export function ownsRetroHurtFrame(node: HTMLElement): boolean {
  return node.classList.contains("battle-actor") || (node.classList.contains("battle-enemy") && node.dataset.charsetEnemy === "true");
}

/** 흰 히트스톱이 끝난 뒤 붉은 두 번 점멸. rAF를 기다리지 않는다. */
export function retroHitRelease(node: HTMLElement): void {
  if (!ownsRetroHurtFrame(node)) return;
  node.classList.remove("retro-hit-release");
  void node.offsetWidth;
  node.classList.add("retro-hit-release");
  const generation = hitGenerations.get(node);
  scheduleBattleTimer(() => {
    if (hitGenerations.get(node) !== generation) return;
    node.classList.remove("retro-hit-release");
    delete node.dataset.retroHurt;
    delete node.dataset.retroHurtFrame;
    if (node.isConnected) paint(node, node.classList.contains("defeated") ? "dead" : "idle");
  }, 220);
}

export function clearEnemyMotion(root: HTMLElement): void {
  clearEnemyStillMotion(root);
}

export function retroVictory(field: HTMLElement): void {
  for (const node of field.querySelectorAll<HTMLElement>(".battle-actor:not(.defeated)")) {
    if (node.dataset.retroVictory) continue;
    node.dataset.retroVictory = "true";
    paint(node, "victory");
    if (node.dataset.battlerExtended === "true" || node.dataset.pixelParty) victoryLoop(node);
  }
}


const beatGenerations = new WeakMap<HTMLElement, number>();
const transientGenerations = new WeakMap<HTMLElement, number>();

function extendedFrame(value: string | undefined): Pose | undefined {
  return value && Object.hasOwn(EXTENDED_POSE_FRAME, value) ? value as Pose : undefined;
}

/**
 * 적 하나의 비트 → 엔진 몸짓. 시퀀서가 고른 비트 종류(approach·impact·recover)만 읽으므로 몬스터별 분기가 없다.
 * 이미 칸을 고르는 그림(도트 시트·걷기 칩)은 stillOptions 가 translate 단계로 좁혀 준다.
 */
function driveEnemyStillBeat(node: HTMLElement, beat: BattleActionBeat): void {
  const opts = stillOptions(node);
  if (opts.level === "off") return;
  const beatMs = Math.max(1, beat.durationMs);
  const reach = Number.parseFloat(node.style.getPropertyValue("--retro-enemy-dx"));
  const reachPx = Number.isFinite(reach) ? reach : 12;
  if (beat.kind === "approach") enemyWindup(node, beatMs, opts);
  else if (beat.kind === "impact") enemyLunge(node, beatMs, reachPx, opts);
  else if (beat.kind === "recover") enemyRecover(node, beatMs, reachPx, opts);
  else enemyIdle(node, opts);
}

/** 비트가 바뀌면 이전 비트의 콜백은 폐기한다. 장면 종료는 공용 타이머 스코프가 맡는다. */
function animateExtendedBeat(node: HTMLElement, beat: BattleActionBeat): void {
  const generation = (beatGenerations.get(node) ?? 0) + 1;
  beatGenerations.set(node, generation);
  const length = Math.max(0, beat.durationMs);
  const character=characterProfiles.get(node);
  const action = node.dataset.retroAction;
  const finisher = node.dataset.retroFinisher === "true";
  // 접근 경로(Web Animations, fill forwards)는 CSS 키프레임보다 위에 쌓인다 — 착탄부터는 CSS(retro-thrust/return)에 넘긴다.
  if (beat.kind !== "approach") {
    cancelQuietly(approachAnimations.get(node));
    approachAnimations.delete(node);
  }
  if (beat.kind === "recover" && node.dataset.retroStyle === "blink" && !reduced() && length > 0 && typeof node.animate === "function") {
    // 순간이동으로 온 캐릭터는 돌아갈 때도 빛나며 사라졌다 제자리에 나타난다.
    scheduleBattleTimer(() => { if (node.isConnected) motionSe("blink", 0.26); }, Math.round(length * 0.3));
    const dx = node.style.getPropertyValue("--retro-travel") || "0px";
    const dy = node.style.getPropertyValue("--retro-travel-y") || "0px";
    approachAnimations.set(node, node.animate([
      { offset: 0, translate: `${dx} ${dy}`, opacity: 1, filter: "none" },
      { offset: 0.3, translate: `${dx} ${dy}`, opacity: 1, filter: "brightness(2.4)" },
      { offset: 0.42, translate: `${dx} ${dy}`, opacity: 0, filter: "brightness(3)", easing: "steps(1, end)" },
      { offset: 0.62, translate: "0px 0px", opacity: 0, filter: "brightness(3)" },
      { offset: 0.8, translate: "0px 0px", opacity: 1, filter: "brightness(1.6)" },
      { offset: 1, translate: "0px 0px", opacity: 1, filter: "none" },
    ], { duration: length, fill: "forwards" }));
  }
  const recipe = actorRecipes.get(node);
  let frames: readonly (readonly [number, Pose])[];
  if (recipe) {
    if (beat.kind === "approach" && recipe.approach !== "still" && !reduced() && length > 0 && typeof node.animate === "function") {
      // Arrive in the first third; the remaining beat belongs to the actual combo.
      animateMeleeApproach(node, length * 0.34);
    }
    frames = beat.kind === "approach" ? recipe.poses
      : beat.kind === "impact" ? [[0, recipe.release]]
        : [[0, recipe.release], [recipe.approach === "still" ? 0.72 : 0.2, "idle"]];
  }
  else if (action === "defend") frames = [[0, "defend"]];
  else if (action === "item") {
    if (node.dataset.retroItemThrow === "true") {
      frames = beat.kind === "approach" ? [[0, "attack_windup"], [0.65, "attack_strike"]]
        : beat.kind === "impact" ? [[0, "attack"]]
          : [[0, "attack_follow"], [0.55, "idle"]];
    } else {
      frames = [[0, "item"]];
    }
  }
  else if (action === "cast") {
    frames = beat.kind === "approach" ? [[0, "cast_charge"], [0.55, "cast_raise"]]
      : beat.kind === "impact" ? [[0, finisher ? "skill" : "cast_release"]]
        : [[0, finisher ? "skill" : "cast_release"], [0.6, "idle"]];
    // 방출 소리는 투사체가 빠진 기술에만 — 자기 애니메이션이 화면에 뜨는 기술은 그 소리가 이미 운다.
    const cast = node.dataset.retroCast as CastType | undefined;
    if (beat.kind === "approach" && cast && node.dataset.retroMuted === "true") {
      scheduleBattleTimer(() => {
        if (node.isConnected && beatGenerations.get(node) === generation) motionSe(`cast-${cast}` as MotionCue, 0.3);
      }, Math.max(0, length - 60));
    }
  } else if (beat.kind === "approach") {
    if (node.dataset.retroStyle && !reduced() && length > 0 && typeof node.animate === "function") {
      frames = animateMeleeApproach(node, length);
    } else {
    // 걸어가는 동안 걷기 칸을 돌리고, 적 앞에 도착한 마지막 구간(약 240ms)에 젖힘 → 휘두름. 착탄(impact)에서 attack 칸.
    // impact 비트는 히트스톱 길이(약 110ms)뿐이라 휘두름을 거기 다 넣으면 세 칸이 안 보였다.
    const walk: Pose[] = ["walk_a", "walk_b", "walk_c", "walk_b"];
    const swingMs = Math.min(240, length * 0.4);
    const walkMs = Math.max(0, length - swingMs);
    const steps = Math.max(1, Math.ceil(walkMs / 110));
    frames = [
      ...Array.from({ length: steps }, (_, i): [number, Pose] => [(i * walkMs / steps) / Math.max(1, length), walk[i % 4]!]),
      [walkMs / Math.max(1, length), "attack_windup"],
      [(walkMs + swingMs * 0.55) / Math.max(1, length), "attack_strike"],
    ];
    }
  } else if (beat.kind === "impact") frames = [[0, "attack"]];
  else {
    // OT2식 잔심(Zanshin): 베기 마무리(attack_follow)를 28% 동안 지면에 박아 두고, 낮고 절도 있는 백스텝(evade)으로 복귀.
    frames = [[0, "attack_follow"], [0.28, "evade"], [0.84, "idle"]];
    if (action === "attack" && !recipe && (!character || character.returnMode === "hop") && node.dataset.retroStyle !== "blink" && !reduced() && length > 0) {
      scheduleBattleTimer(() => {
        if (node.isConnected && beatGenerations.get(node) === generation) spawnDust(node);
      }, Math.round(length * 0.83));
    }
  }
  if(beat.kind==="recover"&&action==="attack"&&!recipe&&character&&character.returnMode!=="hop"&&!reduced()&&length>0&&node.animate){
    const dx=Number.parseFloat(node.style.getPropertyValue("--retro-travel"))||0,dy=Number.parseFloat(node.style.getPropertyValue("--retro-travel-y"))||0;
    cancelQuietly(approachAnimations.get(node));
    approachAnimations.set(node,node.animate([{translate:`${dx}px ${dy}px`},{translate:"0px 0px"}],{duration:length,easing:character.returnMode==="step"?"linear":"cubic-bezier(.25,.1,.25,1)",fill:"forwards"}));
    frames=character.returnMode==="step"?[[0,"walk_a"],[0.25,"walk_b"],[0.5,"walk_c"],[0.75,"walk_b"],[0.95,"idle"]]:[[0,"evade"],[0.95,"idle"]];
  }
  // 감속 모드와 길이 0 비트에서는 대표 칸만 내보내고 뒤늦은 칸 전환을 예약하지 않는다.
  if (reduced() || length === 0) {
    frames = [[0, recipe ? (beat.kind === "recover" ? "idle" : recipe.release) : action === "defend" ? "defend" : action === "item" ? "item"
      : beat.kind === "recover" ? "idle" : action === "cast" ? (finisher ? "skill" : "cast_release")
        : beat.kind === "impact" ? "attack" : "idle"]];
  }
  for (const [fraction, frame] of frames) {
    const draw = () => {
      if (beatGenerations.get(node) !== generation || node.dataset.retroBeat !== beat.kind) return;
      node.dataset.retroFrame = frame;
      paint(node, "idle");
    };
    if (fraction === 0) draw();
    else scheduleBattleTimer(() => { if (node.isConnected) draw(); }, Math.min(length - 1, Math.round(length * fraction)));
  }
}

function transientPose(node: HTMLElement, frame: Pose | "hit_b", duration: number): void {
  const generation = (transientGenerations.get(node) ?? 0) + 1;
  transientGenerations.set(node, generation);
  node.dataset.retroTransient = frame;
  paint(node, "idle");
  scheduleBattleTimer(() => {
    if (transientGenerations.get(node) !== generation) return;
    delete node.dataset.retroTransient;
    if (node.isConnected) paint(node, "idle");
  }, duration);
}

/** 짧은 칸 여러 개를 차례로(16칸 시트의 막기 → 맞음). 다음 transientPose 가 오면 끊긴다. */
function transientSequence(node: HTMLElement, steps: readonly (readonly [string, number])[]): void {
  const generation = (transientGenerations.get(node) ?? 0) + 1;
  transientGenerations.set(node, generation);
  let at = 0;
  for (const [frame, duration] of steps) {
    const show = () => {
      if (transientGenerations.get(node) !== generation) return;
      node.dataset.retroTransient = frame;
      if (node.isConnected) paint(node, "idle");
    };
    if (at === 0) show();
    else scheduleBattleTimer(show, at);
    at += duration;
  }
  scheduleBattleTimer(() => {
    if (transientGenerations.get(node) !== generation) return;
    delete node.dataset.retroTransient;
    if (node.isConnected) paint(node, "idle");
  }, at);
}

/**
 * 전투 시작 포효(16칸 시트의 intro 칸). 적마다 엇갈려 한 번, 보스(쓰러짐 연출 bossSink)는 더 길게.
 * 감속 모드·intro 칸이 빠진 시트는 하지 않는다. 행동 비트가 시작되면 비트 칸이 이긴다(retroPixelEnemyCell 순서는 transient 가 먼저라
 * 첫 행동 전에 끝나도록 짧게 둔다).
 */
export function retroBattleIntro(field: HTMLElement): void {
  if (reduced()) return;
  const enemies = [...field.querySelectorAll<HTMLElement>(".battle-enemy[data-pixel-grid]:not(.defeated)")]
    .filter((node) => nodeHasCell(node, "intro"));
  enemies.forEach((node, index) => {
    const boss = node.dataset.collapse === "bossSink";
    scheduleBattleTimer(() => {
      if (node.isConnected && !node.classList.contains("defeated") && !node.dataset.retroBeat) transientSequence(node, [["intro", boss ? 900 : 520]]);
    }, 120 + index * 140);
  });
}

function extendedMotionPose(node: HTMLElement, pose: Pose): Pose {
  if (pose === "dead" || node.classList.contains("defeated")) {
    if (!node.dataset.retroKo) {
      node.dataset.retroKo = reduced() ? "settled" : "stagger";
      delete node.dataset.retroTransient;
      delete node.dataset.retroHurt;
      scheduleBattleTimer(() => {
        if (!node.isConnected || !node.classList.contains("defeated")) return;
        node.dataset.retroKo = "settled";
        paint(node, "dead");
      }, 160);
    }
    return node.dataset.retroKo === "stagger" ? "dying" : "dead";
  }
  // 표시 원장이 생존으로 돌아오는 순간에만 부활을 시작한다. 미래 스냅샷에 앞서 일어나지 않는다.
  if (node.dataset.retroKo) {
    delete node.dataset.retroKo;
    delete node.dataset.retroHurt;
    transientPose(node, "revive", reduced() ? 120 : 260);
    return "revive";
  }
  if (node.dataset.retroVictory === "true") return extendedFrame(node.dataset.retroVictoryFrame) ?? "victory";
  if (node.dataset.retroHurt === "true") return extendedFrame(node.dataset.retroHurtFrame) ?? "hit";
  const transient = extendedFrame(node.dataset.retroTransient);
  if (transient) return transient;
  // 직업 스킬 재생기는 비트 밖(훔치기의 special 엔트리, 전체기의 엔트리 사이)에서도 칸을 소유한다.
  const frame = node.dataset.retroBeat || node.dataset.retroClassSkill ? extendedFrame(node.dataset.retroFrame) : undefined;
  if (frame && frame !== "idle") return frame;
  if (node.dataset.retroCommand === "true") return "idle";
  if (node.dataset.battlerDefending === "true") return "defend";
  // 빈사 대기(weak) 칸은 쓰지 않는다 — HP 가 낮다는 정보는 HP 줄이 준다. 전투 내내 앉아 있는 것처럼 보였다.
  return pose === "victory" ? "victory" : "idle";
}

function victoryLoop(node: HTMLElement): void {
  node.dataset.retroVictoryFrame = "victory";
  if (reduced()) return;
  const next = () => {
    if (!node.isConnected || node.dataset.retroVictory !== "true" || node.classList.contains("defeated")) return;
    node.dataset.retroVictoryFrame = node.dataset.retroVictoryFrame === "victory" ? "victory_b" : "victory";
    paint(node, "victory");
    scheduleBattleTimer(next, 260);
  };
  scheduleBattleTimer(next, 260);
}


/** 명령 선택 직후에도 빈사 대기에서 준비 자세로 즉시 돌아간다. */
export function retroCommandPose(node: HTMLElement, active: boolean): void {
  const changed = node.dataset.retroCommand !== String(active);
  node.dataset.retroCommand = String(active);
  if (changed && node.dataset.battlerExtended === "true") paint(node, node.classList.contains("defeated") ? "dead" : "idle");
}


/** 시퀀서가 소비 중인 엔트리 자체를 쓴다. 같은 사용자의 과거 피해를 재검색하지 않는다. */
export function retroTimelineEntry(field: HTMLElement, entry: BattleTimelineEntrySnapshot): void {
  currentEntries.set(field, entry);
  setRetroSkillEntry(field, entry);
}

// ── 도트 측면 접근 효과음 ────────────────────────────────────────────────────────────────
// 이동 사건 1개에 소리 1개(battleJuice 의 계약과 같다). 휘두름·타격음은 기존 경로(attack-swing·hit-*)가 그대로 낸다.
// 샘플은 EasyRPG RTP(CC-BY, 게임과 함께 출하). 디코드 캐시가 비었으면 이번 한 번은 조용히 넘어간다(다음부터 즉시).
const MOTION_SE = {
  dash: "easyrpg-sound-wind8",
  leap: "easyrpg-sound-move",
  land: "easyrpg-sound-earth2",
  blink: "easyrpg-sound-teleport2",
  flash: "easyrpg-sound-flash1",
  "enemy-hop": "easyrpg-sound-move",
  "enemy-swoop": "easyrpg-sound-wind8",
  "enemy-stomp": "easyrpg-sound-earth2",
  "enemy-dash": "easyrpg-sound-wind8",
  "enemy-float": "easyrpg-sound-magic2",
  "enemy-shoot": "easyrpg-sound-shot1",
  "enemy-breath": "easyrpg-sound-fire1",
  // 마법 방출(cast_release) 순간. 날아가는 투사체 애니메이션을 이 스킨은 띄우지 않아서, 그 애니메이션의
  // 첫 타이밍 소리(예: 독침 Poison.wav)도 함께 사라졌다 — 시전 도트가 방출하는 순간에 종류별 소리를 낸다.
  "cast-fire": "easyrpg-sound-fire1",
  "cast-ice": "easyrpg-sound-ice1",
  "cast-thunder": "easyrpg-sound-flash3",
  "cast-heal": "easyrpg-sound-holy2",
  "cast-dark": "easyrpg-sound-darkness3",
  "cast-arcane": "easyrpg-sound-magic2",
  "cast-support": "easyrpg-sound-buff",
} as const;
type MotionCue = keyof typeof MOTION_SE;

export function preloadRetroMotionSe(): void {
  preloadBattleSamples([...new Set(Object.values(MOTION_SE))]);
}

/** 날아가는 효과(화살·투사체)인가 — 도트 측면 전투는 이런 애니메이션을 띄우지 않고 시전 도트로 대신한다. */
export function isTravellingEffect(animation: { readonly resourceId?: string; readonly name?: string; readonly animationId?: string } | undefined): boolean {
  if (!animation) return false;
  const text = `${animation.resourceId ?? ""} ${animation.animationId ?? ""} ${animation.name ?? ""}`;
  return /arrow|projectile|missile|bolt-shot|화살|투사체|독침|탄환/i.test(text);
}

function motionSe(cue: MotionCue, volume = 0.3): void {
  if (reduced()) return;
  playBattleSample(MOTION_SE[cue], volume, 1, "skill");
}

// ── 캐릭터별 접근 방식 ──────────────────────────────────────────────────────────────────
// 걸어가기가 기본이었는데 "너무 루즈하다" 는 지적(2026-09-28). 직업마다 대상 앞까지 가는 방식을 다르게 한다.
//   dash     전사: 몸을 낮췄다가 잔상을 남기며 질주 → 미끄러지며 벤다
//   leap     수호자: 웅크렸다 높게 도약 → 내리찍기(착지 흙먼지)
//   blink    마도사·성직자: 제자리에서 사라졌다 대상 앞에 나타난다(순간이동)
//   flash    정찰병·궁수·도적: 번개처럼 한 번에 파고든다(아주 짧은 잔상 줄)
// 2026-09-28 확장: 사무라이·음유시인·드루이드·마녀 blink, 닌자 flash, 무도가 dash. 먼저 맞는 줄이 이긴다 —
// 무도가(monk)는 blink 줄의 monk 낱말보다 먼저 dash 로 잡는다.
export type RetroApproachStyle = "dash" | "leap" | "blink" | "flash";

const STYLE_BY_NAME: readonly [RegExp, RetroApproachStyle][] = [
  [/무도가|권사|격투|monk|martial|brawler/i, "dash"],
  [/마도|마법|위저드|mage|wizard|sorcer|witch|마녀|성직|사제|신관|cleric|priest|healer|monk|수녀|사무라이|samurai|음유|시인|bard|드루이드|druid/i, "blink"],
  [/정찰|궁수|도적|닌자|scout|ranger|archer|thief|rogue|ninja|assassin/i, "flash"],
  [/수호|기사|성기사|guard|knight|paladin|tank|전차/i, "leap"],
];

/**
 * 2차 로스터(2026-09-28) 직업은 역할로 고른다: 민첩·원거리 flash, 마법·회복·지원·소환 blink, 물리·탱커 dash.
 * 창을 쓰는 직업(발키리·용기사)은 역할과 무관하게 leap — 하늘에서 내리꽂는 창술이다.
 */
const ROSTER_STYLE_BY_ROLE: Readonly<Record<string, RetroApproachStyle>> = {
  민첩: "flash", 원거리: "flash", 마법: "blink", 회복: "blink", 지원: "blink", 소환: "blink", 물리: "dash", 탱커: "dash",
};
export function rosterApproachStyle(classId: string | undefined): RetroApproachStyle | undefined {
  const row = retroRosterClass(classId);
  if (!row) return undefined;
  if (/발키리|용기사/.test(row.name) || /창/.test(row.concept)) return "leap";
  return ROSTER_STYLE_BY_ROLE[row.role];
}

/** 액터(또는 그 직업) 이름으로 접근 방식을 고른다. 모르면 dash. */
export function retroApproachStyle(actorId: string | undefined): RetroApproachStyle {
  const project = store.getCurrent();
  const actor = project.database.actors.find((row) => row.id === actorId);
  const cls = actor ? project.database.classes.find((row) => row.id === actor.classId) : undefined;
  const words = [cls?.id, cls?.name, actor?.id].filter(Boolean).join(" ");
  // 로스터 직업은 역할이 먼저다(성기사·암흑기사 이름의 「기사」가 낱말 표의 leap 에 걸리지 않게). 마도사(class_mage)는 기존 12직업 표를 그대로 쓴다.
  const roster = cls && cls.id !== "class_mage" ? rosterApproachStyle(cls.id) : undefined;
  return roster ?? STYLE_BY_NAME.find(([pattern]) => pattern.test(words))?.[1] ?? "dash";
}

/**
 * 스타일별 접근 비트 길이(ms). 걷기보다 모두 짧다 — 준비 동작 + 순간 이동 + 휘두름.
 * 2026-09-28 「도약·대시는 더 빠르게」: 질주·도약을 약 30%, 순간이동·섬광을 약 25% 줄였다.
 */
function approachMsFor(style: RetroApproachStyle, path: number): number {
  const clamp = (value: number, min: number, max: number) => Math.round(Math.max(min, Math.min(max, value)));
  if (style === "blink") return 400;
  if (style === "flash") return 280;
  if (style === "leap") return clamp(220 + path / 1.3, 360, 500);
  return clamp(150 + path / 1.4, 260, 380);
}

const approachAnimations = new WeakMap<HTMLElement, Animation>();

/**
 * 근접 접근 비트: 노드 translate 를 스타일별 경로로 움직이고 칸을 고른다. CSS 키프레임(retro-walk-up)은 걷기 전용으로 남긴다.
 * 비율은 비트 길이에 대한 몫이다. 도착 뒤 마지막 구간에 젖힘 → 휘두름(attack_windup → attack_strike).
 */
function animateMeleeApproach(node: HTMLElement, length: number): readonly [number, Pose][] {
  const style = (node.dataset.retroStyle ?? "dash") as RetroApproachStyle;
  const dx = Number.parseFloat(node.style.getPropertyValue("--retro-travel") || "-72");
  const dy = Number.parseFloat(node.style.getPropertyValue("--retro-travel-y")) || 0;
  const start = Number.parseFloat(node.style.getPropertyValue("--retro-start")) || 0;
  const character=characterProfiles.get(node);
  const swing = style === "dash"
    ? Math.min(0.28, 95 * (character?.anticipation ?? 1) / Math.max(1, length))
    : Math.min(0.48, 200 * (character?.anticipation ?? 1) / Math.max(1, length));
  const arrive = 1 - swing;
  type Key = { offset: number; translate: string; opacity?: number; filter?: string; easing?: string };
  const at = (fx: number, fy: number, lift = 0) => `${Math.round(start + (dx - start) * fx)}px ${Math.round(dy * fy - lift*(character?.jump??1))}px`;
  let keys: Key[];
  let frames: [number, Pose][];
  if (style === "leap") {
    const crouch = Math.min(0.28, 140 / Math.max(1, length));
    keys = [
      { offset: 0, translate: at(0, 0) },
      { offset: crouch, translate: at(-0.03, 0, -2), easing: "cubic-bezier(.2,.7,.3,1)" },
      { offset: crouch + (arrive - crouch) * 0.5, translate: at(0.55, 0.45, 46), easing: "cubic-bezier(.6,0,.9,.5)" },
      { offset: arrive, translate: at(1, 1) },
      { offset: 1, translate: at(1, 1) },
    ];
    frames = [[0, "defend"], [crouch, "attack_windup"], [crouch + (arrive - crouch) * 0.55, "attack_strike"], [arrive, "attack"]];
  } else if (style === "blink") {
    const vanish = Math.min(0.34, 170 / Math.max(1, length));
    const appear = vanish + 0.14;
    keys = [
      { offset: 0, translate: at(0, 0), opacity: 1, filter: "none" },
      { offset: vanish * 0.6, translate: at(0, 0), opacity: 1, filter: "brightness(2.2)" },
      { offset: vanish, translate: at(0, 0, 6), opacity: 0, filter: "brightness(3)", easing: "steps(1, end)" },
      { offset: appear, translate: at(1, 1, 6), opacity: 0, filter: "brightness(3)" },
      { offset: appear + 0.1, translate: at(1, 1), opacity: 1, filter: "brightness(1.6)" },
      { offset: 1, translate: at(1, 1), opacity: 1, filter: "none" },
    ];
    frames = [[0, "cast_charge"], [appear, "attack_windup"], [arrive, "attack_strike"]];
  } else if (style === "flash") {
    const ready = Math.min(0.4, 150 / Math.max(1, length));
    const hit = ready + 0.14;
    keys = [
      { offset: 0, translate: at(0, 0) },
      { offset: ready, translate: at(-0.06, 0) , easing: "cubic-bezier(.9,0,1,.2)" },
      { offset: hit, translate: at(1.04, 1) },
      { offset: hit + 0.08, translate: at(1, 1) },
      { offset: 1, translate: at(1, 1) },
    ];
    frames = [[0, "attack_windup"], [ready, "walk_c"], [hit, "attack_strike"]];
  } else {
    // 질주 중 마지막 구간에서 이미 검을 젖혀(attack_windup) 멈춤 없이 진입하고, 착탄 직전 ~40ms만 스미어(attack_strike)를 번쩍인다.
    const lean = Math.min(0.26, 75 * (character?.anticipation ?? 1) / Math.max(1, length));
    const smearAt = Math.max(arrive + 0.06, Math.min(0.92, 1 - 42 / Math.max(1, length)));
    keys = [
      { offset: 0, translate: at(0, 0) },
      { offset: lean, translate: at(-0.07, 0, -2), easing: "cubic-bezier(.5,0,.2,1)" },
      { offset: arrive, translate: at(0.98, 1) },
      { offset: smearAt, translate: at(1.08, 1) },
      { offset: 1, translate: at(1, 1) },
    ];
    frames = [
      [0, "attack_windup"],
      [lean, "walk_a"],
      [lean + (arrive - lean) * 0.42, "walk_c"],
      [Math.max(lean + 0.08, arrive - 0.12), "attack_windup"],
      [smearAt, "attack_strike"],
    ];
  }
  cancelQuietly(approachAnimations.get(node));
  const sampled=style==="blink"?keys:Array.from({length:Math.max(2,Math.ceil(length/16)+1)},(_,i)=>{const u=i/(Math.max(2,Math.ceil(length/16)+1)-1),p=sampleBasicMotion(keys,u,style);return {offset:u,translate:`${p.x}px ${p.y}px`};});
  const animation = node.animate(sampled, { duration: Math.max(1, length), fill: "forwards",easing:"linear" });
  approachAnimations.set(node, animation);
  // 이동 효과음: 출발 순간에 한 번(도약은 착지에 한 번 더). 순간이동은 사라지는 순간.
  const departAt = keys[1]?.offset ?? 0;
  const cue: MotionCue = style;
  scheduleBattleTimer(() => { if (node.isConnected) motionSe(cue, style === "blink" ? 0.34 : 0.26); }, Math.round(length * departAt));
  if (style === "leap") scheduleBattleTimer(() => { if (node.isConnected) motionSe("land", 0.32); }, Math.round(length * arrive));
  // 잔상·발밑 먼지: 질주·섬광은 출발 먼지와 잔상을, 도약은 착지 먼지를 남긴다.
  if (style === "dash" || style === "flash") {
    spawnAfterimages(node, keys, length, style === "flash" ? 4 : 3);
    scheduleBattleTimer(() => spawnDust(node), Math.round(length * departAt));
  }
  if (style === "leap") scheduleBattleTimer(() => spawnDust(node), Math.round(length * arrive));
  return frames;
}

function spawnAfterimages(node: HTMLElement, keys: readonly { offset: number; translate: string }[], length: number, count: number): void {
  const sprite = node.querySelector<HTMLElement>(".battle-actor-sprite");
  const parent = node.parentElement;
  if (!sprite || !parent) return;
  const from = keys[1]!;
  const to = keys[keys.length - 2]!;
  for (let i = 0; i < count; i += 1) {
    const t = (i + 1) / (count + 1);
    const delay = Math.round(length * (from.offset + (to.offset - from.offset) * t));
    scheduleBattleTimer(() => {
      if (!node.isConnected) return;
      const ghost = node.cloneNode(false) as HTMLElement;
      ghost.className = "battle-actor retro-afterimage";
      // data-* 를 모두 걷는다 — 남기면 원본의 비트 키프레임·포즈 규칙과 QA 조회가 잔상에도 걸린다.
      for (const name of ghost.getAttributeNames()) if (name.startsWith("data-") || name === "aria-label") ghost.removeAttribute(name);
      ghost.setAttribute("aria-hidden", "true");
      const copy = sprite.cloneNode(false) as HTMLElement;
      copy.removeAttribute("data-testid");
      copy.removeAttribute("role");
      copy.removeAttribute("aria-label");
      ghost.append(copy);
      ghost.style.translate = getComputedStyle(node).translate;
      parent.append(ghost);
      scheduleBattleTimer(() => ghost.remove(), 220);
    }, delay);
  }
}

function spawnDust(node: HTMLElement): void {
  if (!node.isConnected) return;
  const dust = document.createElement("span");
  dust.className = "retro-landing-dust";
  dust.setAttribute("aria-hidden", "true");
  node.append(dust);
  scheduleBattleTimer(() => dust.remove(), 360);
}

// ── 걸어가서 때리기 ─────────────────────────────────────────────────────────────────────
// 근접 공격(통상 공격·attack 계열 스킬)은 approach 비트 동안 대상 적 **바로 앞**까지 걷는다.
// 거리는 실제 DOM 좌표에서 잰다: 아군 몸 앞(왼쪽) 가장자리 → 적 그림 오른쪽 가장자리 + 여유.
// 시퀀서가 비트 길이를 정하기 전에(actorApproachMs) 한 번, 전진을 걸 때 한 번 부르므로 엔트리별로 기억한다.
// 2026-09-28 「더 빠르게」: 복귀도 0.36 → 0.5 px/ms(튀어 돌아가는 공중제비가 늘어지지 않게).
const RETURN_PX_PER_MS = 0.5;
/** 필드 정수 zoom(battle-feel r2, --battle-asset-zoom). 걸음 거리는 zoom 된 노드 단위로 재므로, 시간을 정할 때는
 *  무대 논리 px 로 되돌린다 — 안 그러면 640×360(zoom 1.33)에서 걸음이 빨라지고 480×270(0.89)에서 느려진다. */
function fieldAssetZoom(field: HTMLElement): number {
  const value = Number.parseFloat(field.closest<HTMLElement>(".battle-scene")?.style.getPropertyValue("--battle-asset-zoom") ?? "");
  return Number.isFinite(value) && value > 0 ? value : 1;
}
const WALK_GAP_PX = 6;
const walkCache = new WeakMap<HTMLElement, Map<number, RetroWalk | null>>();

export interface RetroWalk {
  /** 걸어가는 거리(무대 논리 px, 왼쪽이 양수). */
  readonly distance: number;
  /** 대상 발 높이까지의 세로 이동(아래가 양수). */
  readonly dy: number;
  readonly approachMs: number;
  readonly recoverMs: number;
}

/** 이 엔트리가 걸어가서 때리는 행동인가 — 아군의 통상 공격, 또는 공격력으로 치는 피해 스킬. */
function isMeleeEntry(entry: BattleTimelineEntrySnapshot): boolean {
  if (entry.side === "enemy") return false;
  if (entry.commandKind === "attack") return true;
  if (entry.commandKind !== "skill") return false;
  const recipe = retroSkillForEntry(entry);
  if (recipe) return recipe.approach !== "still";
  const skill = battleEntrySkillRecord(entry);
  return skill?.effect.kind === "damage" && skill.effect.statistic === "attack";
}

export function retroWalk(field: HTMLElement, entry: BattleTimelineEntrySnapshot): RetroWalk | undefined {
  let cache = walkCache.get(field);
  if (!cache) walkCache.set(field, cache = new Map());
  if (cache.has(entry.sequence)) return cache.get(entry.sequence) ?? undefined;
  const result = measureWalk(field, entry);
  cache.set(entry.sequence, result ?? null);
  return result;
}

function measureWalk(field: HTMLElement, entry: BattleTimelineEntrySnapshot): RetroWalk | undefined {
  if (!isMeleeEntry(entry) || reduced()) return undefined;
  const userId = entry.userRecordId ?? entry.userId;
  const character=battleCharacterMotion(field,userId);
  const user = [...field.querySelectorAll<HTMLElement>(".battle-actor")].find((node) => node.dataset.recordId === userId);
  const enemies = [...field.querySelectorAll<HTMLElement>(".battle-enemy:not(.defeated)")];
  // 같은 종족이 여럿이면 recordId 가 겹친다 — 전투 id(testid) 로 먼저 고르고, 없을 때만 recordId.
  const target = enemies.find((node) => node.dataset.testid === entry.targetId)
    ?? enemies.find((node) => node.dataset.recordId === entry.targetId) ?? enemies[0];
  if (!user || !target) return undefined;
  if(character)characterProfiles.set(user,character);
  if(character?.style==="ranged"&&!user.dataset.pixelParty)return {distance:0,dy:0,approachMs:Math.round(420*character.anticipation),recoverMs:Math.round(300*character.recovery)};
  const userRect = user.getBoundingClientRect();
  // 화면 px → 배틀러 translate 단위. 무대 배율(--battle-stage-scale) 위에 필드 zoom 이 한 번 더 걸려 있어
  // 변수 하나로는 모자란다(실측: 걸음이 1.6배 넘쳐 화면 밖으로 나갔다). 노드 자신의 레이아웃 폭 대비 화면 폭으로 잰다.
  const scale = user.offsetWidth > 0 ? userRect.width / user.offsetWidth : 1;
  const image = target.querySelector<HTMLElement>(".battle-enemy-image") ?? target;
  const enemyRect = image.getBoundingClientRect();
  if (userRect.width === 0 || enemyRect.width === 0) return undefined;
  // 지금 걸린 translate(명령 차례의 반 걸음)는 빼고 제자리 기준으로 잰다.
  const current = Number.parseFloat(getComputedStyle(user).translate.split(" ")[0] ?? "0") || 0;
  const translate = getComputedStyle(user).translate.split(" ");
  const currentY = Number.parseFloat(translate[1] ?? "0") || 0;
  // 파티원 몬스터 시트: 셀 cell 에서 몸 왼쪽 끝이 x≈12, 바닥선이 y=cell−4 다(적 시트를 뒤집은 규격).
  const partyCell = user.dataset.pixelParty ? Number(user.dataset.pixelEnemyCell) || 48 : 0;
  // 96px 셀 안에서 몸은 가운데 약 40px 이다 — 몸 앞 가장자리 = 셀 가운데 − 20px.
  const bodyFront = partyCell ? (userRect.left + userRect.width * (12 / partyCell)) / scale - current : (userRect.left + userRect.width / 2) / scale - current - 20;
  // 도트 적 시트는 셀 cell(48·64·96)에서 몸 오른쪽 끝이 x≈cell−12, 바닥선이 y=cell−4 다. 통짜 그림은 오른쪽 투명 여백 약 15%, 바닥이 그림 아래끝.
  const pixel = image.dataset.pixelSheet !== undefined;
  const cell = Number(image.closest<HTMLElement>("[data-pixel-enemy-cell]")?.dataset.pixelEnemyCell) || 48;
  const enemyFront = (pixel ? enemyRect.left + enemyRect.width * ((cell - 12) / cell) : enemyRect.right - enemyRect.width * 0.15) / scale;
  const enemyFeet = (pixel ? enemyRect.top + enemyRect.height * ((cell - 4) / cell) : enemyRect.bottom) / scale;
  // 아군 셀(48px 원본)의 발 마지막 행은 y=44.
  const userFeet = (userRect.top + userRect.height * (partyCell ? (partyCell - 4) / partyCell : 45 / 48)) / scale - currentY;
  const sprite=user.querySelector<HTMLElement>(".battle-actor-sprite")??user,spriteRect=sprite.getBoundingClientRect();
  const contact=battleContactBounds(sprite.dataset.battlerSheetUrl??sprite.style.backgroundImage,"attack");
  const targetContact=battleContactBounds(image.style.getPropertyValue("--pixel-enemy-url")||image.style.backgroundImage||image.getAttribute("src")||undefined,"idle");
  const actualTarget=targetContact?(enemyRect.left+enemyRect.width*targetContact[2])/scale:enemyFront;
  const distance = Math.round(contact?(spriteRect.left+spriteRect.width*contact[0])/scale-current-actualTarget+1-(character?.contactOffset??0):bodyFront-enemyFront-WALK_GAP_PX-(character?.reach??0));
  // 적보다 조금 앞(화면 아래)에 서야 적 그림을 가리지 않고 맞붙어 보인다.
  const dy = Math.round(enemyFeet - userFeet + 2);
  if (!Number.isFinite(distance) || !Number.isFinite(dy)) return undefined;
  const clamp = (value: number, min: number, max: number) => Math.round(Math.max(min, Math.min(max, value)));
  const path = Math.hypot(distance, dy) * fieldAssetZoom(field);
  if (partyCell) {
    // 파티원 몬스터: 적 도트와 같은 이동(measureEnemyReach) — 궁수형·브레이스형은 다가가지 않는다.
    const motion = user.dataset.pixelParty;
    if (motion === "shoot" || motion === "breath") return undefined;
    const hovering = motion === "swoop" || motion === "float";
    const speed = motion === "dash" ? 0.65 : motion === "stomp" ? 0.34 : hovering ? 0.42 : 0.3;
    return {
      distance,
      dy,
      approachMs: Math.round(ENEMY_HOLD_MS*(character?.anticipation??1) + clamp(path / speed, motion === "stomp" ? 440 : 300, 900)*(character?.travel??1)),
      recoverMs: Math.round(clamp(160 + path / (motion === "stomp" ? 0.38 : motion === "dash" ? 0.7 : 0.42), 420, 900)*(character?.recovery??1)),
    };
  }
  const style = character ? characterApproachStyle(character) : retroApproachStyle(userId);
  return {
    distance,
    dy,
    approachMs: Math.round(approachMsFor(style, path)*((character?.anticipation??1)*0.35+(character?.travel??1)*0.65)),
    // 돌아갈 때는 뒤로 공중제비하듯 튀어 돌아간다(retro-return). 순간이동은 다시 사라졌다 나타난다.
    recoverMs: Math.round((style === "blink" ? 340 : clamp(path / RETURN_PX_PER_MS, 280, 480))*(character?.recovery??1)),
  };
}


// ── 도트 적 시트(pixelEnemySheets.ts) ────────────────────────────────────────────────────
// 슬라임은 통통 두 번 뛰어 박치기(hop), 박쥐는 날개를 치켜들었다 내리꽂아 문다(swoop).
// 근접(통상 공격·공격력 기술)은 대상 아군 앞까지 간다. 거리는 DOM 에서 재고, 시퀀서가 비트 길이를 여기에 맞춘다.
const pixelAnimations = new WeakMap<HTMLElement, Animation>();
const reachCache = new WeakMap<HTMLElement, Map<number, RetroEnemyReach | null>>();
const ENEMY_HOLD_MS = 260;
/**
 * 적 공격 칸이 화면에 읽히는 목표 시간. 착탄 비트 길이는 hit-stop(가벼운 일격·빗나감 0, 통상 110, 급소 ~209ms)이라
 * 공격 칸이 번쩍 지나가 버렸다. 모자란 만큼을 recover 비트 앞머리에 공격 칸으로 이어 붙인다(비트 길이·hit-stop 불변).
 */
const ENEMY_ATTACK_SHOW_MS = 200;
/** recover 길이 중 공격 칸 유지에 쓸 수 있는 최대 몫 — 짧은 recover 에서 복귀 칸이 사라지지 않게. */
const ENEMY_ATTACK_HOLD_MAX_SHARE = 0.6;
/** 이번 행동의 착탄 비트 길이(ms). approach 에서 비운다 — 앞 행동의 값이 새어 들어오지 않게. */
const enemyImpactMs = new WeakMap<HTMLElement, number>();

export interface RetroEnemyReach {
  /** 대상 앞까지의 이동량(무대 논리 px, 오른쪽·아래가 양수). */
  readonly dx: number;
  readonly dy: number;
  readonly approachMs: number;
  readonly recoverMs: number;
}

/** 지금 그릴 도트 적 칸. 격파 → 맞은 칸을 잠깐 보인 뒤 녹은 칸, 피격 → hit, 행동 중 → 비트가 고른 칸. */
export function retroPixelEnemyCell(node: HTMLElement): RetroMonsterCell | "idle" {
  const transient = node.dataset.retroTransient;
  // 저작한 쓰러짐 연출(data-collapse)이 있는 적은 녹은 칸(dead)으로 가지 않는다 — 그 칸이 0.8초 보였다가 연출이 서 있는
  // 모습부터 다시 시작해 「죽었다 살아나 다시 죽는」 것처럼 읽혔다(2026-10-02 영상). 연출 캔버스가 그림을 숨길 때까지 맞은 칸.
  if (node.classList.contains("defeated")) return transient === "hit" || transient === "hit_b" || node.dataset.collapse ? "hit" : "dead";
  if (transient === "hit" || transient === "hit_b") return transient;
  // 16칸 시트: 방어 중 맞으면 잠깐 막는 칸, 전투 시작 포효. 그 칸이 없는 시트는 이 표식을 달지 않는다(pixelEnemyRestCell).
  if (transient === "guard" || transient === "intro") return transient;
  const cell = node.dataset.retroBeat ? node.dataset.retroPixelCell : undefined;
  return (cell as RetroMonsterCell | undefined) ?? pixelEnemyRestCell(node);
}

/** 이 노드의 도트 적 시트(16칸 판정용). */
function nodePixelSheet(node: HTMLElement): PixelEnemySheet | undefined {
  return pixelEnemySheet(node.querySelector<HTMLElement>(".battle-enemy-image")?.dataset.pixelSheet);
}

/** 16·20칸 시트가 그 확장 칸을 그렸는가. 3×3 시트·빠진 칸(missingCells)·4×4 시트 밖의 칸은 false — 그 동작은 일어나지 않는다. */
function nodeHasCell(node: HTMLElement, cell: PixelEnemyExtraCell): boolean {
  return isExtendedPixelGrid(node.dataset.pixelGrid) && pixelEnemyHasCell(nodePixelSheet(node), cell);
}

/**
 * 행동하지 않는 동안의 칸. 16·20칸 시트만 바뀐다. 우선순위 guard > stunned > weak > enrage > idle:
 * 방어 중 → guard, 20칸 시트에서 행동 제한 상태(기절·마비·정지) → stunned(정지 칸), HP 25% 이하 → weak 와 idle_b 를 번갈아,
 * HP 50% 이하·25% 초과 → enrage 와 idle_b 를 번갈아, 그 밖은 CSS 대기 루프("idle"). 번갈이는 data-pixel-weak·data-pixel-enrage 가 CSS 로 돈다(27-retro-motion.css).
 * 16칸 시트는 HP 25% 이하에도 보통 대기다(weak 와 idle_b 교대가 깜빡여 보여 2026-11-08에 끔). 13번 칸은 시트 계약에 남는다.
 */
function pixelEnemyRestCell(node: HTMLElement): RetroMonsterCell | "idle" {
  if (!isExtendedPixelGrid(node.dataset.pixelGrid)) return "idle";
  if (node.dataset.battlerDefending === "true" && nodeHasCell(node, "guard")) return "guard";
  if (node.dataset.battlerRestricted === "true" && nodeHasCell(node, "stunned")) {
    delete node.dataset.pixelWeak;
    delete node.dataset.pixelEnrage;
    return "stunned";
  }
  const weakFlag = node.dataset.battlerWeak === "true";
  const weak = node.dataset.pixelGrid === "5x4" && weakFlag && nodeHasCell(node, "weak");
  if (weak) node.dataset.pixelWeak = "true";
  else delete node.dataset.pixelWeak;
  const enrage = !weakFlag && node.dataset.battlerEnraged === "true" && nodeHasCell(node, "enrage");
  if (enrage) node.dataset.pixelEnrage = "true";
  else delete node.dataset.pixelEnrage;
  return "idle";
}

/**
 * 파티원 몬스터 9칸 시트(partyPixelSheets.ts)의 지금 칸. 적과 같은 규칙에 파티원만의 상태가 더해진다 —
 * 승리(들썩임: windup ↔ idle_b)·방어 태세(windup)·회피(recover). 비트/직업 스킬 재생기가 고른 칸(retroPixelCell)이 있으면 그것이 이긴다.
 * 그 밖의 스킨(모션이 retro 가 아닌 정면 스킨)에서는 의미 포즈로 대신한다.
 */
export function retroPartyPixelCell(node: HTMLElement, pose: Pose = "idle"): PartyPixelCell | "idle" {
  const transient = node.dataset.retroTransient;
  if (node.classList.contains("defeated") || pose === "dead") return transient === "hit" ? "hit" : "dead";
  if (transient === "hit" || transient === "guard_hit") return "hit";
  if (transient === "evade") return "recover";
  if (node.dataset.retroVictory === "true" || pose === "victory") return node.dataset.retroVictoryFrame === "victory_b" ? "idle_b" : "windup";
  const cell = node.dataset.retroBeat || node.dataset.retroClassSkill ? node.dataset.retroPixelCell : undefined;
  if (cell) return cell as PartyPixelCell;
  if (node.dataset.retroCommand === "true") return "idle";
  if (node.dataset.battlerDefending === "true" || pose === "defend") return "windup";
  if (pose === "hit") return "hit";
  if (pose === "attack") return "attack";
  return "idle";
}

/** cancel() 은 finished 를 거절한다 — 아무도 기다리지 않으면 처리 안 된 거절로 남아 시험·콘솔에 쌓였다. */
function cancelQuietly(animation: Animation | undefined): void {
  animation?.finished?.catch(() => {});
  animation?.cancel();
}

function resetPixelEnemy(node: HTMLElement): void {
  cancelQuietly(pixelAnimations.get(node));
  pixelAnimations.delete(node);
  delete node.dataset.retroPixelCell;
}

function isEnemyMeleeEntry(entry: BattleTimelineEntrySnapshot): boolean {
  if (entry.side !== "enemy") return false;
  if (entry.commandKind === "enemyAttack") return true;
  if (entry.commandKind !== "enemySkill") return false;
  const skill = battleEntrySkillRecord(entry);
  return skill?.effect.kind === "damage" && skill.effect.statistic === "attack";
}

/**
 * 다가가지 않고 제자리에서 근접 칸을 쓰는 도트 적(리소스 id). 계약 motion 은 칸 순서만 빌린 것이다 —
 * 식충 식물은 stomp 칸(내려찍기) 자리에 덩굴 채찍을 그렸다(retroMonsterPlan.ts design).
 * reach 가 없으면 animatePixelEnemyBeat 의 제자리 분기(당겼다 나서기)로 windup → attack → recover 를 그린다.
 */
const ROOTED_PIXEL_ENEMIES: ReadonlySet<string> = new Set(["generated-enemy-plant-carnivore"]);

export function retroEnemyReach(field: HTMLElement, entry: BattleTimelineEntrySnapshot): RetroEnemyReach | undefined {
  let cache = reachCache.get(field);
  if (!cache) reachCache.set(field, cache = new Map());
  if (cache.has(entry.sequence)) return cache.get(entry.sequence) ?? undefined;
  const result = measureEnemyReach(field, entry);
  cache.set(entry.sequence, result ?? null);
  return result;
}

function measureEnemyReach(field: HTMLElement, entry: BattleTimelineEntrySnapshot): RetroEnemyReach | undefined {
  if (!isEnemyMeleeEntry(entry) || reduced()) return undefined;
  const enemies = [...field.querySelectorAll<HTMLElement>(".battle-enemy:is([data-pixel-enemy], [data-charset-enemy]):not(.defeated)")];
  const user = enemies.find((node) => node.dataset.testid === entry.userId)
    ?? enemies.find((node) => node.dataset.recordId === entry.userRecordId);  // 궁수·브레스는 통상 공격이어도 ranged. 대상까지 걸어가지 않는다. 뿌리 박힌 적(식충 식물: stomp 칸이지만 제자리 덩굴 채찍)도 제자리.
  if (user?.dataset.pixelEnemy === "shoot" || user?.dataset.pixelEnemy === "breath") return undefined;
  if (ROOTED_PIXEL_ENEMIES.has(user?.querySelector<HTMLElement>(".battle-enemy-image")?.dataset.pixelSheet ?? "")) return undefined;
  const actors = [...field.querySelectorAll<HTMLElement>(".battle-actor:not(.defeated)")];
  const target = actors.find((node) => node.dataset.testid === entry.targetId)
    ?? actors.find((node) => node.dataset.recordId === entry.targetId);
  const image = user?.querySelector<HTMLElement>(".battle-enemy-image");
  const sprite = target?.querySelector<HTMLElement>(".battle-actor-sprite, .battle-actor-image") ?? target;
  if (!user || !image || !sprite) return undefined;
  // 대기 호흡(scale)·부유(translate) 변환이 도달 거리 측정을 흔들지 않게 중립 기하에서 잰다.
  const prevBeat = user.dataset.retroBeat;
  if (prevBeat === undefined) user.dataset.retroBeat = "measure";
  const imageRect = image.getBoundingClientRect();
  if (prevBeat === undefined) delete user.dataset.retroBeat;
  const actorRect = sprite.getBoundingClientRect();
  if (imageRect.width === 0 || actorRect.width === 0) return undefined;
  // 화면 px → 적 노드 translate 단위(무대 배율 × 필드 zoom). 이미지 자신의 레이아웃 폭 대비 화면 폭으로 잰다.
  const scale = image.offsetWidth > 0 ? imageRect.width / image.offsetWidth : 1;
  const motion = user.dataset.pixelEnemy;
  const hovering = motion === "swoop" || motion === "float";
  const cell = Math.max(1, Number(user.dataset.pixelEnemyCell) || 48);
  // 적 셀은 가변 크기: 앞 가장자리 cell−6, 지면 cell−4, 부유 중심 cell/2−4.
  // 아군 확장 시트는 여전히 48px 셀이다. 적의 비율을 아군에도 적용하면 큰 적이 높이를 잘못 맞춘다.
  // 사람 적(걷기 칩 시트, 좌우 반전)은 아군 몸 비율을 거울로 쓴다 — 몸 앞(오른쪽)이 48−14=34/48, 발이 44/48.
  const charset = user.dataset.charsetEnemy === "true";
  const front = imageRect.left + imageRect.width * (charset ? 34 / 48 : (cell - 6) / cell);
  // 파티원 몬스터 시트(셀 48·64)는 몸 앞 12/cell, 발 (cell−4)/cell — 사람 전투 시트(14/48 · 44/48)와 다르다.
  const targetCell = target?.dataset.pixelParty ? Number(target.dataset.pixelEnemyCell) || 48 : 0;
  const actorFront = actorRect.left + actorRect.width * (targetCell ? 12 / targetCell : (48 / 2 - 10) / 48);
  const dx = Math.round((actorFront - front) / scale - 2);
  const enemyAnchor = hovering ? cell / 2 - 4 : cell - 4;
  const actorAnchor = targetCell ? (hovering ? targetCell / 2 - 4 : targetCell - 4) : hovering ? 20 : 44;
  let dy = Math.round((actorRect.top + actorRect.height * (actorAnchor / (targetCell || 48))
    - (imageRect.top + imageRect.height * (enemyAnchor / cell))) / scale);
  // 행동 중 로그 띠(.battle-message-window)가 필드 위에 떠 있다. 큰 적(128·192칸)은 목표 발 높이까지 올라가며 머리가 띠 뒤로 숨는다 —
  // 그림 머리(빈 윗줄 제외)가 띠 아래에 남도록 위쪽 이동만 줄인다. 띠가 적 위쪽에 있을 때만(띠가 아래인 배치에서는 무관). 가로·아래 이동은 그대로.
  const banner = field.closest(".battle-scene")?.querySelector<HTMLElement>(".battle-message-window")?.getBoundingClientRect();
  if (banner && banner.height > 0 && banner.bottom <= imageRect.top + imageRect.height / 2) {
    const topPad = (Number.parseFloat(user.style.getPropertyValue("--battle-sprite-top-pad")) || 0) / 100;
    const headTop = imageRect.top + imageRect.height * topPad;
    dy = Math.max(dy, Math.min(0, Math.round((banner.bottom + 4 - headTop) / scale)));
  }
  if (!Number.isFinite(dx) || !Number.isFinite(dy)) return undefined;
  const distance = Math.hypot(dx, dy) * fieldAssetZoom(field);
  const clamp = (value: number, min: number, max: number) => Math.round(Math.max(min, Math.min(max, value)));
  // 사람 적(걷기 칩)은 아군 배우처럼 걷는다 — 아군 근접 걸음(approachMsFor walk · RETURN_PX_PER_MS)과 같은 박자.
  // 도트 괴물 속도(0.3px/ms + 정지)를 쓰면 같은 사람 몸이 아군보다 두 배 느리게 다가가 「굼뜬 보스」로 읽혔다(2026-10-24).
  // 2026-10-25 「늑대가 고블린보다 느리네 — 빠른 것을 기준으로」: 전역 system.battleStaging.enemyLunge(기본 fast) +
  // 적 하나의 lungeSpeedPercent. fast 에선 짐승(dash)이 사람 적보다 늘 빠르다(pixelEnemyLungeProfile).
  const project = store.getCurrent();
  const lunge = resolveBattleStaging(project.system.battleStaging).enemyLunge;
  const own = enemyLungeOwnFactor(project.database.enemies.find((record) => record.id === (entry.userRecordId ?? user.dataset.recordId))?.lungeSpeedPercent);
  if (charset) {
    return {
      dx,
      dy,
      approachMs: Math.round(approachMsFor("dash", distance) / own),
      recoverMs: Math.round(clamp(distance / RETURN_PX_PER_MS, 280, 480) / Math.sqrt(own)),
    };
  }
  const profile = pixelEnemyLungeProfile(lunge, motion);
  const recoverScale = lunge === "classic" ? 1 : lunge === "normal" ? 0.8 : 0.65;
  return {
    dx,
    dy,
    approachMs: Math.round((profile.holdMs + clamp(distance / profile.pxPerMs, profile.minMs, profile.maxMs)) / own),
    recoverMs: Math.round(clamp(160 + distance / (motion === "stomp" ? 0.38 : motion === "dash" ? 0.7 : 0.42), 420, 900) * recoverScale / Math.sqrt(own)),
  };
}

type PathPoint = readonly [offset: number, x: number, y: number, easing?: string];

function animatePixelEnemyBeat(node: HTMLElement, beat: BattleActionBeat): void {
  const generation = (beatGenerations.get(node) ?? 0) + 1;
  beatGenerations.set(node, generation);
  const length = Math.max(0, beat.durationMs);
  // 파티원 몬스터 시트(data-pixel-party)는 오른쪽 진영에서 왼쪽을 본다 — 이동 경로의 가로만 뒤집고 칸 순서·거리 산식은 적과 같다.
  const party = node.dataset.pixelParty !== undefined;
  const sign = party ? -1 : 1;
  const motion = node.dataset.pixelEnemy ?? node.dataset.pixelParty;
  const swoop = motion === "swoop";
  const stationary = motion === "shoot" || motion === "breath";
  const melee = !stationary && node.dataset.retroReach === "melee";
  // Preserve a measured zero (already next to the target), rather than inventing an 18px lunge.
  const parsedDx = Number.parseFloat(node.style.getPropertyValue("--retro-enemy-dx"));
  const dx = Number.isFinite(parsedDx) ? parsedDx : 18;
  const dy = Number.parseFloat(node.style.getPropertyValue("--retro-enemy-dy")) || 0;
  const cues: [number, MotionCue][] = [];
  let cells: readonly [number, RetroMonsterCell][];
  let path: readonly PathPoint[];
  if (stationary) {
    // The authored neck/bow changes supply the motion. Feet and node remain planted, including recover.
    node.dataset.retroReach = "ranged";
    path = [[0, 0, 0], [1, 0, 0]];
    if (beat.kind === "approach") cells = [[0, "windup"], [motion === "breath" ? 0.7 : 0.55, "move"]];
    else if (beat.kind === "impact") {
      cells = [[0, "attack"]];
      cues.push([0, motion === "breath" ? "enemy-breath" : "enemy-shoot"]);
    } else cells = [[0, "recover"], [0.8, "idle_b"]];
  } else if (melee && beat.kind === "approach") {
    // 멈춤 길이는 모드(system.battleStaging.enemyLunge)를 따른다 — fast 면 90ms(거구 170ms), classic 이면 예전 260ms.
    const holdMs = pixelEnemyLungeProfile(resolveBattleStaging(store.getCurrent().system.battleStaging).enemyLunge, motion).holdMs;
    const hold = Math.min(0.45, holdMs / Math.max(1, length));
    const travel = 1 - hold;
    if (motion === "stomp") {
      const first = hold + travel * 0.42;
      const second = hold + travel * 0.82;
      path = [[0, 0, 0], [hold, -3, 1],
        [hold + travel * 0.18, dx * 0.25, dy * 0.25 - 3], [first, dx * 0.5, dy * 0.5 + 2],
        [hold + travel * 0.62, dx * 0.75, dy * 0.75 - 3], [second, dx, dy + 2], [1, dx, dy]];
      cells = [[0, "idle_c"], [hold, "move"], [first, "idle_b"],
        [hold + travel * 0.52, "move"], [second, "windup"]];
      cues.push([first, "enemy-stomp"], [second, "enemy-stomp"]);
    } else if (motion === "dash") {
      path = [[0, 0, 0], [hold, -7, 3, "ease-in"],
        [hold + travel * 0.7, dx * 0.86, dy * 0.86 + 3, "ease-out"], [1, dx, dy]];
      cells = [[0, "windup"], [hold, "move"], [hold + travel * 0.45, "idle_c"], [hold + travel * 0.62, "move"]];
      cues.push([hold, "enemy-dash"]);
    } else if (motion === "float") {
      path = [[0, 0, 0, "ease-in-out"], [hold, -4, -4],
        [hold + travel * 0.5, dx * 0.5, dy * 0.5 - 6], [1, dx, dy]];
      cells = [[0, "windup"], [hold, "move"], [hold + travel * 0.5, "idle_c"], [0.92, "move"]];
      cues.push([hold, "enemy-float"]);
    } else if (swoop) {
      path = [[0, 0, 0, "ease-out"], [hold, -8, -12, "ease-in"], [hold + travel * 0.45, dx * 0.45, dy * 0.35 - 14, "ease-in"], [1, dx, dy]];
      cells = [[0, "windup"], [hold, "move"]];
      cues.push([hold, "enemy-swoop"]);
    } else {
      const land = hold + travel * 0.5;
      path = [[0, 0, 0], [hold * 0.5, -4, 0], [hold, -4, 0, "ease-out"],
        [hold + travel * 0.25, dx * 0.25, dy * 0.25 - 18, "ease-in"], [land, dx * 0.5, dy * 0.5, "ease-out"],
        [land + travel * 0.25, dx * 0.75, dy * 0.75 - 22, "ease-in"], [1, dx, dy]];
      cells = [[0, "windup"], [hold, "move"], [Math.max(hold, land - travel * 0.06), "recover"], [land + travel * 0.06, "move"]];
      cues.push([hold, "enemy-hop"], [land, "enemy-hop"]);
    }
  } else if (melee && beat.kind === "impact") {
    const down = motion === "stomp" ? 4 : swoop ? 2 : 0;
    const push = motion === "float" ? 2 : motion === "dash" ? 8 : 5;
    path = [[0, dx, dy], [0.4, dx + push, dy + down], [1, dx + 2, dy + (swoop ? 1 : 0)]];
    cells = [[0, "attack"]];
  } else if (melee) {
    if (motion === "stomp") {
      path = [[0, dx + 2, dy], [0.2, dx, dy], [0.5, dx * 0.5, dy * 0.5 - 2], [0.65, dx * 0.5, dy * 0.5], [0.95, 0, 0], [1, 0, 0]];
      cells = [[0, "recover"], [0.2, "move"], [0.5, "idle_b"], [0.65, "move"], [0.95, "idle_a"]];
    } else if (motion === "dash") {
      path = [[0, dx + 2, dy], [0.18, dx, dy + 2, "ease-in-out"], [0.85, 0, 0], [1, 0, 0]];
      cells = [[0, "recover"], [0.18, "move"], [0.85, "idle_a"]];
    } else if (motion === "float") {
      path = [[0, dx + 2, dy, "ease-in-out"], [0.5, dx * 0.5, dy * 0.5 - 5], [1, 0, 0]];
      cells = [[0, "recover"], [0.3, "idle_b"], [0.65, "idle_c"], [0.9, "idle_a"]];
    } else if (swoop) {
      path = [[0, dx + 2, dy + 1, "ease-out"], [0.3, dx * 0.75, dy - 16], [0.9, 0, 0], [1, 0, 0]];
      cells = [[0, "recover"], [0.3, "idle_a"], [0.45, "idle_c"], [0.6, "idle_a"], [0.75, "idle_c"], [0.9, "idle_b"]];
    } else {
      path = [[0, dx + 2, dy], [0.22, dx, dy, "ease-out"], [0.6, dx * 0.45, dy * 0.45 - 24, "ease-in"], [0.92, 0, 0], [1, 0, 0]];
      cells = [[0, "recover"], [0.22, "move"], [0.9, "recover"]];
    }
  } else if (beat.kind === "approach") {
    path = [[0, 0, 0, "ease-out"], [0.6, -6, swoop ? -6 : 0], [1, -6, swoop ? -6 : 0]];
    cells = [[0, "windup"]];
  } else if (beat.kind === "impact") {
    path = [[0, -6, swoop ? -6 : 0, "ease-out"], [0.5, dx, 0], [1, dx, 0]];
    cells = [[0, "attack"]];
  } else {
    path = [[0, dx, 0, "ease-in-out"], [0.8, 0, 0], [1, 0, 0]];
    cells = [[0, "recover"], [0.55, swoop ? "idle_a" : "idle_b"]];
  }
  // Cue zero is synchronous with the attack cell; delayed cues belong to this beat generation only.
  if (!reduced()) for (const [fraction, cue] of cues) {
    const play = () => {
      if (node.isConnected && beatGenerations.get(node) === generation && node.dataset.retroBeat === beat.kind) motionSe(cue, 0.22);
    };
    if (fraction === 0) play();
    else if (length > 0) scheduleBattleTimer(play, Math.min(length - 1, Math.round(length * fraction)));
  }
  cells = withMoveB(node, beat, withAttackMid(node, beat, cells, melee, stationary));
  if (node.dataset.pixelEnemy !== undefined) {
    if (beat.kind === "approach") enemyImpactMs.delete(node);
    else if (beat.kind === "impact") enemyImpactMs.set(node, length);
    else if (beat.kind === "recover" && !reduced() && length > 0) {
      // 공격 칸을 recover 앞머리로 이어 간다. 이동 경로는 그대로 두므로 비트·전체 전투 길이는 변하지 않는다.
      const holdMs = Math.min(Math.max(0, ENEMY_ATTACK_SHOW_MS - (enemyImpactMs.get(node) ?? 0)), length * ENEMY_ATTACK_HOLD_MAX_SHARE);
      if (holdMs > 0) {
        const share = holdMs / length;
        cells = [[0, "attack"], ...cells.map(([fraction, cell]): [number, RetroMonsterCell] => [share + fraction * (1 - share), cell])];
      }
    }
  }
  if (reduced() || length === 0) cells = [[0, cells[0]![1]]];
  cancelQuietly(pixelAnimations.get(node));
  pixelAnimations.delete(node);
  // 길이 0 비트(빗나간 착탄)도 도착 자리를 붙잡아야 한다 — 애니메이션을 걷으면 한 프레임 제자리로 튄다.
  if (!reduced() && typeof node.animate === "function") {
    const animation = node.animate(
      path.map(([offset, x, y, easing]) => ({ offset, translate: `${Math.round(x * sign)}px ${Math.round(y)}px`, ...(easing ? { easing } : {}) })),
      { duration: Math.max(1, length), fill: "forwards" },
    );
    pixelAnimations.set(node, animation);
  }
  for (const [fraction, cell] of cells) {
    const draw = () => {
      if (beatGenerations.get(node) !== generation || node.dataset.retroBeat !== beat.kind) return;
      node.dataset.retroPixelCell = cell;
      paint(node, "idle");
    };
    if (fraction === 0) draw();
    else scheduleBattleTimer(() => { if (node.isConnected) draw(); }, Math.min(length - 1, Math.round(length * fraction)));
  }
}

/**
 * 16칸 시트의 통상 공격: windup → attack_mid → attack. 근접은 다가가기 끝(마지막 18%)에, 제자리 공격(쏘기·숨·반 걸음)은
 * 다가가기 비트 뒤쪽 절반에 attack_mid 를 둔다. attack_mid 가 빠진 시트·3×3 시트·파티원은 그대로(windup 에서 바로 attack).
 */
function withAttackMid(node: HTMLElement, beat: BattleActionBeat, cells: readonly [number, RetroMonsterCell][], melee: boolean, stationary: boolean): readonly [number, RetroMonsterCell][] {
  if (beat.kind !== "approach" || node.dataset.pixelParty !== undefined || !nodeHasCell(node, "attack_mid")) return cells;
  const at = melee ? 0.82 : stationary ? 0.7 : 0.5;
  return [...cells.filter(([fraction]) => fraction < at), [at, "attack_mid"]];
}

/**
 * 20칸 시트의 걷기 2: 다가가기 비트에서 두 번째 이후의 move 를 move_b 로 바꾸어 한 걸음마다 발이 바뀐다.
 * move_b 칸이 없는 시트·파티원은 그대로.
 */
function withMoveB(node: HTMLElement, beat: BattleActionBeat, cells: readonly [number, RetroMonsterCell][]): readonly [number, RetroMonsterCell][] {
  if (beat.kind !== "approach" || node.dataset.pixelParty !== undefined || !nodeHasCell(node, "move_b")) return cells;
  let seen = 0;
  return cells.map(([fraction, cell]): [number, RetroMonsterCell] => {
    if (cell !== "move") return [fraction, cell];
    seen += 1;
    return [fraction, seen >= 2 ? "move_b" : cell];
  });
}

function characterApproachStyle(profile:CharacterMotionProfile):RetroApproachStyle {
 return profile.style==="agile"?"flash":profile.style==="lancer"||profile.style==="beast"?"leap":"dash";
}
