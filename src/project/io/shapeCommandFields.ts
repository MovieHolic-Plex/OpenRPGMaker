import { isBattleStartFormation } from "@/battle/battleFormation";
import { validateEndingPresentation } from "./shapeDatabaseFields";
import { isEquipmentSlotId } from "@/project/equipmentSlots";
import { isEmoteKind } from "@/project/emotes";
import {
  isActionGaugeStyle,
  isDocumentStyle,
  isImpactFrameFlashColor,
  isImpactFramePreset,
  isLocationBannerTheme,
  isPushPullDirection,
  isPushPullMode,
  isSpeechBubbleMood,
  isStringVariableOp,
} from "@/project/expansionCommands";
import {
  isBossIntroTheme,
  isCrisisCountdownMode,
  isCrisisCountdownStyle,
  isLockPuzzleMode,
  isProjectileStyle,
  isScrollBackdropStyle,
  isToastTone,
  isVisionConeColor,
  isVisionConeMode,
} from "@/project/expansionCommandsV3";
import { isFloatingTextTone } from "@/project/floatingText";
import { SHOP_MESSAGE_TYPES } from "@/project/shopMessages";
import { isShopUiPreset } from "@/project/shopUiPresets";
import { ProjectFormatError } from "./errors";
import { assert, commandKinds, requireArray, requireBoolean, requireNumber, requireRecord, requireString } from "./guards";
import { validateLightSource } from "./shapeLightingFields";
import { isSeason, isTimePhase } from "@/project/gameTime";
import { m2CommandById, M2_COMMAND_CATALOG } from "@/project/eventCommands/m2Catalog";
import { SCRIPT_COMPILED_LIMIT, SCRIPT_SOURCE_LIMIT } from "@/project/script/types";

import { isRelationshipState } from "@/project/relationshipState";
// 다른 엔진(RPG Maker MV/MZ·일반 스크립트)의 명령 이름 → 이 엔진의 kind 와 모양. 2026-11-04 조수 대조 B8 Argon:
// {kind:"conditionalBranch"} 로 여관 숙박 분기를 두 번 거절받았는데 거절 글이 「알 수 없는 kind」뿐이라 무엇으로 바꿀지 몰랐다.
const FOREIGN_KIND_HINT: Readonly<Record<string, string>> = {
  conditionalbranch: `fork {condition:{kind:"switch"|"variable"|"item"|"gold"|"actor"…}, then:[…], else:[…]}`,
  if: `fork {condition:{…}, then:[…], else:[…]}`, branch: `fork {condition:{…}, then:[…], else:[…]}`, ifelse: `fork {condition:{…}, then:[…], else:[…]}`,
  showtext: `text {body, speaker?}`, message: `text {body, speaker?}`, dialogue: `text {body, speaker?}`, say: `text {body, speaker?}`,
  showchoices: `choices {options:[{text, branch:[…]}]}`, choice: `choices {options:[{text, branch:[…]}]}`,
  controlswitches: `setSwitch {switchId, value}`, controlswitch: `setSwitch {switchId, value}`,
  controlvariables: `setVariable {variableId, op:"="|"+="…, value}`, controlvariable: `setVariable {variableId, op, value}`,
  controlselfswitch: `setSelfSwitch {key:"A"…, value}`,
  transferplayer: `transfer {mapId, x, y, direction?}`, teleport: `transfer {mapId, x, y, direction?}`,
  changegold: `changeGold {op:"+="|"-=", amount}`, changeitems: `changeItem {itemId, op:"+="|"-=", amount}`, giveitem: `changeItem {itemId, op:"+=", amount}`,
  fadeout: `m2Command {commandId:"m2-202-screen-effect", fields:{effect:"fadeOut", durationMs}}`, fadeoutscreen: `m2Command {commandId:"m2-202-screen-effect", fields:{effect:"fadeOut", durationMs}}`,
  fadein: `m2Command {commandId:"m2-202-screen-effect", fields:{effect:"fadeIn", durationMs}}`, fadeinscreen: `m2Command {commandId:"m2-202-screen-effect", fields:{effect:"fadeIn", durationMs}}`,
  setmoveroute: `moveEvent {eventId, route:{moves:[{kind:"move"|"turn", dir}], wait}}`, moveroute: `moveEvent {eventId, route:{moves:[…], wait}}`,
  recoverall: `recoverAll {}`,
  weightedbranch: `chance {branches:[{label?, weight, then:[…]}], resultVariableId?}`,
  randombranch: `chance {branches:[{label?, weight, then:[…]}], resultVariableId?}`,
  probability: `chance {branches:[{label?, weight, then:[…]}], resultVariableId?}`,
};
/** 알 수 없는 kind 에 붙일 「이걸 뜻했나」 목록 — 다른 엔진 이름의 정본 모양, 그다음 글자가 가까운 kind 셋. */
function unknownKindHint(kind: string): string {
  const norm = kind.replace(/[\s_-]/gu, "").toLowerCase();
  const exact = [...commandKinds].find((k) => k.toLowerCase() === norm);
  if (exact) return ` — only case/separators differ: use kind:"${exact}"`;
  const foreign = FOREIGN_KIND_HINT[norm];
  const words = kind.replace(/([a-z])([A-Z])/gu, "$1 $2").toLowerCase().split(/[^a-z0-9]+/u).filter((w) => w.length > 2);
  const scored = [...commandKinds].map((k) => {
    const kl = k.toLowerCase();
    const shared = words.filter((w) => kl.includes(w)).length;
    return { k, score: shared * 10 - editDistance(norm, kl) };
  }).sort((a, b) => b.score - a.score).slice(0, 3).map((e) => e.k);
  if (foreign) return ` — this engine's equivalent is ${foreign}`;
  return ` — did you mean: ${scored.join(", ")}? (check the command schema for exact kind and field names)`;
}
function editDistance(a: string, b: string): number {
  const row = Array.from({ length: b.length + 1 }, (_, j) => j);
  for (let i = 1; i <= a.length; i++) {
    let prev = row[0]!; row[0] = i;
    for (let j = 1; j <= b.length; j++) { const cur = row[j]!; row[j] = Math.min(row[j]! + 1, row[j - 1]! + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1)); prev = cur; }
  }
  return row[b.length]!;
}

export function validateCommandArray(label: string, value: unknown): void {
  for (const [index, command] of requireArray(label, value).entries()) {
    validateCommandShape(`${label}[${index}]`, command);
  }
}

function validateCommandShape(label: string, value: unknown): void {
  const command = requireRecord(label, value);
  const kind = requireString(`${label}.kind`, command.kind);
  if (!commandKinds.has(kind)) throw new ProjectFormatError(`command ${label}: 알 수 없는 kind: ${kind}${unknownKindHint(kind)}`);
  switch (kind) {
    case "choices":
      for (const [index, option] of requireArray(`${label}.options`, command.options).entries()) {
        const record = requireRecord(`${label}.options[${index}]`, option);
        requireString(`${label}.options[${index}].text`, record.text);
        validateCommandArray(`${label}.options[${index}].branch`, record.branch);
        if (record.showWhen !== undefined) validateConditionShape(`${label}.options[${index}].showWhen`, record.showWhen);
        if (record.enableWhen !== undefined) validateConditionShape(`${label}.options[${index}].enableWhen`, record.enableWhen);
        if (record.disabledText !== undefined) requireString(`${label}.options[${index}].disabledText`, record.disabledText);
      }
      if (command.cancelBehavior !== undefined) requireChoiceCancelBehavior(`${label}.cancelBehavior`, command.cancelBehavior);
      if (command.cancelBranch !== undefined) validateCommandArray(`${label}.cancelBranch`, command.cancelBranch);
      return;
    case "presentItem":
      if (command.prompt !== undefined) requireString(`${label}.prompt`, command.prompt);
      if (command.itemIds !== undefined) {
        for (const [index, itemId] of requireArray(`${label}.itemIds`, command.itemIds).entries()) {
          requireString(`${label}.itemIds[${index}]`, itemId);
        }
      }
      for (const [index, option] of requireArray(`${label}.options`, command.options).entries()) {
        const record = requireRecord(`${label}.options[${index}]`, option);
        requireString(`${label}.options[${index}].itemId`, record.itemId);
        validateCommandArray(`${label}.options[${index}].branch`, record.branch);
      }
      if (command.otherwiseBranch !== undefined) validateCommandArray(`${label}.otherwiseBranch`, command.otherwiseBranch);
      if (command.cancelBranch !== undefined) validateCommandArray(`${label}.cancelBranch`, command.cancelBranch);
      if (command.consume !== undefined) requireBoolean(`${label}.consume`, command.consume);
      return;
    case "changeFace":
      requireString(`${label}.resourceId`, command.resourceId);
      if (command.appearanceId !== undefined && !requireString(`${label}.appearanceId`, command.appearanceId).trim()) {
        throw new ProjectFormatError(`${label}.appearanceId is blank`);
      }
      if (command.expression !== undefined && !requireString(`${label}.expression`, command.expression).trim()) {
        throw new ProjectFormatError(`${label}.expression is blank`);
      }
      if (command.presentation !== undefined && command.presentation !== "face" && command.presentation !== "bust" && command.presentation !== "full") {
        throw new ProjectFormatError(`${label}.presentation must be face, bust or full`);
      }
      if (command.fullScale !== undefined) requireNumber(`${label}.fullScale`, command.fullScale);
      requireFacePosition(`${label}.position`, command.position);
      requireBoolean(`${label}.flipHorizontally`, command.flipHorizontally);
      return;
    case "displayTextSettings":
      requireMessageWindowFormat(`${label}.format`, command.format);
      requireMessageWindowPosition(`${label}.position`, command.position);
      requireBoolean(`${label}.preventObscuringPlayer`, command.preventObscuringPlayer);
      requireBoolean(`${label}.allowEventMovementDuringWait`, command.allowEventMovementDuringWait);
      return;
    case "inputNumber": {
      requireString(`${label}.variableId`, command.variableId);
      const digits = requireNumber(`${label}.digits`, command.digits);
      if (!(Number.isInteger(digits) && digits >= 1 && digits <= 6)) {
        throw new ProjectFormatError(`${label}.digits가 잘못되었습니다.`);
      }
      if (command.prompt !== undefined) requireString(`${label}.prompt`, command.prompt);
      if (command.showPad !== undefined) requireBoolean(`${label}.showPad`, command.showPad);
      return;
    }
    case "fork":
      validateConditionShape(`${label}.condition`, command.condition);
      validateCommandArray(`${label}.then`, command.then);
      if (command.else !== undefined) validateCommandArray(`${label}.else`, command.else);
      return;
    case "chance": {
      if (!Array.isArray(command.branches)) {
        throw new Error(`${label}.branches must be an array`);
      }
      for (const [index, branch] of command.branches.entries()) {
        const row = `${label}.branches[${index}]`;
        if (!branch || typeof branch !== "object") throw new Error(`${row} must be an object`);
        if (branch.label !== undefined) requireString(`${row}.label`, branch.label);
        requireNumber(`${row}.weight`, branch.weight);
        if (!(branch.weight >= 0)) throw new Error(`${row}.weight must be >= 0`);
        validateCommandArray(`${row}.then`, branch.then);
      }
      if (command.resultVariableId !== undefined) requireString(`${label}.resultVariableId`, command.resultVariableId);
      if (command.resultIndexBase !== undefined && command.resultIndexBase !== 0 && command.resultIndexBase !== 1) {
        throw new Error(`${label}.resultIndexBase must be 0 or 1`);
      }
      return;
    }
    case "loop":
      validateCommandArray(`${label}.body`, command.body);
      return;
    case "setSelfSwitch":
      requireSelfSwitchKey(`${label}.key`, command.key);
      requireBoolean(`${label}.value`, command.value);
      if (command.skipDuringFastForward !== undefined) requireBoolean(`${label}.skipDuringFastForward`, command.skipDuringFastForward);
      return;
    case "setSwitch":
      requireString(`${label}.switchId`, command.switchId);
      validateSwitchValue(`${label}.value`, command.value);
      return;
    case "setVariable":
      requireString(`${label}.variableId`, command.variableId);
      requireString(`${label}.op`, command.op);
      validateVariableOperand(`${label}.value`, command.value);
      return;
    case "advanceTime":
      if (command.minutes !== undefined) requireNumber(`${label}.minutes`, command.minutes);
      if (command.hours !== undefined) requireNumber(`${label}.hours`, command.hours);
      if (command.days !== undefined) requireNumber(`${label}.days`, command.days);
      return;
    case "advanceCropGrowth":
      requireNumber(`${label}.days`, command.days);
      return;
    case "setRelationship": {
      if (command.npcKey !== undefined) requireString(`${label}.npcKey`, command.npcKey);
      const state = requireString(`${label}.state`, command.state);
      if (isRelationshipState(state)) return;
      throw new ProjectFormatError(`${label}.state 값이 올바르지 않습니다: ${state}`);
    }
    case "changeFriendship":
      if (command.npcKey !== undefined) requireString(`${label}.npcKey`, command.npcKey);
      requireNumber(`${label}.delta`, command.delta);
      return;
    case "changeFactionStance": {
      requireString(`${label}.a`, command.a);
      requireString(`${label}.b`, command.b);
      const op = requireString(`${label}.op`, command.op);
      if (op !== "=" && op !== "+=" && op !== "-=") throw new ProjectFormatError(`${label}.op가 잘못되었습니다.`);
      requireNumber(`${label}.value`, command.value);
      return;
    }
    case "getFriendship":
      if (command.npcKey !== undefined) requireString(`${label}.npcKey`, command.npcKey);
      requireString(`${label}.variableId`, command.variableId);
      return;
    case "craftRecipe":
      requireString(`${label}.recipeId`, command.recipeId);
      if (command.resultVariableId !== undefined) requireString(`${label}.resultVariableId`, command.resultVariableId);
      return;
    case "openCraftShop":
      if (command.recipeIds !== undefined) {
        for (const [index, recipeId] of requireArray(`${label}.recipeIds`, command.recipeIds).entries()) requireString(`${label}.recipeIds[${index}]`, recipeId);
      }
      if (command.title !== undefined) requireString(`${label}.title`, command.title);
      if (command.speaker !== undefined) requireString(`${label}.speaker`, command.speaker);
      return;
    case "applyItemUpgrade":
      requireString(`${label}.upgradeId`, command.upgradeId);
      if (command.resultVariableId !== undefined) requireString(`${label}.resultVariableId`, command.resultVariableId);
      return;
    case "equipTool":
      if (command.itemId !== undefined) requireString(`${label}.itemId`, command.itemId);
      return;
    case "openChest":
      if (command.chestId !== undefined) requireString(`${label}.chestId`, command.chestId);
      if (command.displayName !== undefined) requireString(`${label}.displayName`, command.displayName);
      if (command.template !== undefined) {
        const template = requireString(`${label}.template`, command.template);
        if (template !== "farm" && template !== "warehouse" && template !== "vault") {
          throw new ProjectFormatError(`${label}.template must be farm, warehouse, or vault`);
        }
      }
      if (command.layout !== undefined) {
        const layout = requireString(`${label}.layout`, command.layout);
        if (layout !== "center" && layout !== "bottom" && layout !== "wide") {
          throw new ProjectFormatError(`${label}.layout must be center, bottom, or wide`);
        }
      }
      if (command.showIcons !== undefined) requireBoolean(`${label}.showIcons`, command.showIcons);
      if (command.capacity !== undefined) requireNumber(`${label}.capacity`, command.capacity);
      if (command.allowBulk !== undefined) requireBoolean(`${label}.allowBulk`, command.allowBulk);
      if (command.allowSort !== undefined) requireBoolean(`${label}.allowSort`, command.allowSort);
      if (command.showCategories !== undefined) requireBoolean(`${label}.showCategories`, command.showCategories);
      if (command.goldVault !== undefined) requireBoolean(`${label}.goldVault`, command.goldVault);
      if (command.lockSwitchId !== undefined) requireString(`${label}.lockSwitchId`, command.lockSwitchId);
      if (command.lockItemId !== undefined) requireString(`${label}.lockItemId`, command.lockItemId);
      if (command.allowedItemTypes !== undefined) {
        for (const [index, type] of requireArray(`${label}.allowedItemTypes`, command.allowedItemTypes).entries()) {
          requireString(`${label}.allowedItemTypes[${index}]`, type);
        }
      }
      return;
    case "setTime":
      requireNumber(`${label}.hour`, command.hour);
      if (command.minute !== undefined) requireNumber(`${label}.minute`, command.minute);
      return;
    case "sleepUntilMorning":
      return;
    case "transfer":
      if (command.direction !== undefined) requireTransferDirection(`${label}.direction`, command.direction);
      if (command.fade !== undefined) requireTransferFade(`${label}.fade`, command.fade);
      if (command.door !== undefined) requireBoolean(`${label}.door`, command.door);
      return;
    case "moveEvent":
      validateMoveRoute(`${label}.route`, command.route);
      return;
    case "setEventGraphicPattern":
      requireString(`${label}.eventId`, command.eventId);
      requireNumber(`${label}.pattern`, command.pattern);
      return;
    case "changeExp":
      requireString(`${label}.actorId`, command.actorId);
      requireActorAmountOp(`${label}.op`, command.op);
      validateVariableOperand(`${label}.amount`, command.amount);
      return;
    case "changeLevel":
      requireString(`${label}.actorId`, command.actorId);
      requireActorAmountOp(`${label}.op`, command.op);
      requireNumber(`${label}.amount`, command.amount);
      return;
    case "changeLifeSkillExp":
      requireString(`${label}.skillId`, command.skillId);
      if (command.op !== "=" && command.op !== "+=" && command.op !== "-=") throw new Error(`${label}.op must be =, +=, or -=`);
      validateVariableOperand(`${label}.amount`, command.amount);
      return;
    case "changeActorHp":
    case "changeActorMp":
      requireString(`${label}.actorId`, command.actorId);
      requireActorAmountOp(`${label}.op`, command.op);
      requireNumber(`${label}.amount`, command.amount);
      if (command.amountMode !== undefined && command.amountMode !== "flat" && command.amountMode !== "percent") {
        throw new ProjectFormatError(`${label}.amountMode가 잘못되었습니다.`);
      }
      return;
    case "changeGold":
      requireString(`${label}.op`, command.op);
      validateVariableOperand(`${label}.amount`, command.amount);
      return;
    case "changeItem":
      requireString(`${label}.itemId`, command.itemId);
      requireString(`${label}.op`, command.op);
      validateVariableOperand(`${label}.amount`, command.amount);
      return;
    case "learnSkill":
      requireString(`${label}.actorId`, command.actorId);
      requireString(`${label}.skillId`, command.skillId);
      if (command.action !== undefined) {
        const action = requireString(`${label}.action`, command.action);
        if (action !== "learn" && action !== "forget") {
          throw new ProjectFormatError(`${label}.action가 잘못되었습니다.`);
        }
      }
      return;
    case "battleProcessing":
      requireString(`${label}.troopId`, command.troopId);
      requireBoolean(`${label}.canEscape`, command.canEscape);
      requireBoolean(`${label}.canLose`, command.canLose);
      if (command.battleFlow !== undefined) {
        const flow = requireString(`${label}.battleFlow`, command.battleFlow);
        if (flow !== "gauge" && flow !== "strict") {
          throw new ProjectFormatError(`${label}.battleFlow가 잘못되었습니다.`);
        }
      }
      if (command.troopSource !== undefined) {
        const source = requireString(`${label}.troopSource`, command.troopSource);
        if (source !== "fixed" && source !== "variable") {
          throw new ProjectFormatError(`${label}.troopSource가 잘못되었습니다.`);
        }
      }
      if (command.troopVariableId !== undefined) requireString(`${label}.troopVariableId`, command.troopVariableId);
      if (command.branchOnResult !== undefined) requireBoolean(`${label}.branchOnResult`, command.branchOnResult);
      if (command.formation !== undefined && !isBattleStartFormation(requireString(`${label}.formation`, command.formation))) {
        throw new ProjectFormatError(`${label}.formation가 잘못되었습니다.`);
      }
      if (command.victoryBranch !== undefined) validateCommandArray(`${label}.victoryBranch`, command.victoryBranch);
      if (command.defeatBranch !== undefined) validateCommandArray(`${label}.defeatBranch`, command.defeatBranch);
      if (command.escapeBranch !== undefined) validateCommandArray(`${label}.escapeBranch`, command.escapeBranch);
      return;
    case "promoteActor":
      requireString(`${label}.actorId`, command.actorId);
      if (command.toClassId !== undefined) requireString(`${label}.toClassId`, command.toClassId);
      if (command.successBranch !== undefined) validateCommandArray(`${label}.successBranch`, command.successBranch);
      if (command.failureBranch !== undefined) validateCommandArray(`${label}.failureBranch`, command.failureBranch);
      return;
    case "changeEquipment":
      requireString(`${label}.actorId`, command.actorId);
      requireEquipmentSlot(`${label}.slot`, command.slot);
      requireString(`${label}.equipmentId`, command.equipmentId);
      return;
    case "giveMonster":
      requireString(`${label}.speciesId`, command.speciesId);
      requireNumber(`${label}.level`, command.level);
      if (command.nickname !== undefined) requireString(`${label}.nickname`, command.nickname);
      return;
    case "moveMonster":
      requireString(`${label}.instanceId`, command.instanceId);
      requireMonsterMoveTarget(`${label}.to`, command.to);
      return;
    case "evolveMonster":
      requireString(`${label}.instanceId`, command.instanceId);
      if (command.toSpeciesId !== undefined) requireString(`${label}.toSpeciesId`, command.toSpeciesId);
      if (command.successBranch !== undefined) validateCommandArray(`${label}.successBranch`, command.successBranch);
      if (command.failureBranch !== undefined) validateCommandArray(`${label}.failureBranch`, command.failureBranch);
      return;
    case "recoverAll":
      if (command.actorId !== undefined) requireString(`${label}.actorId`, command.actorId);
      return;
    case "cutsceneControl":
      requireCutsceneControlMode(`${label}.mode`, command.mode);
      if (command.skippable !== undefined) requireBoolean(`${label}.skippable`, command.skippable);
      return;
    case "checkpointSave":
      if (command.label !== undefined) requireString(`${label}.label`, command.label);
      return;
    case "openSaveMenu":
      return;
    case "planSchedule":
      requireString(`${label}.scheduleId`, command.scheduleId);
      if (command.slotCount !== undefined) {
        assert(Number.isInteger(command.slotCount) && (command.slotCount as number) >= 1, `${label}.slotCount 는 1 이상의 정수여야 합니다.`);
      }
      return;
    case "runSchedule":
      requireString(`${label}.scheduleId`, command.scheduleId);
      if (command.slotVariableId !== undefined) requireString(`${label}.slotVariableId`, command.slotVariableId);
      return;
    case "script": {
      const source = requireString(`${label}.source`, command.source);
      const compiled = requireString(`${label}.compiled`, command.compiled);
      assert(source.length <= SCRIPT_SOURCE_LIMIT, `${label}.source 는 ${SCRIPT_SOURCE_LIMIT}자 이하여야 합니다.`);
      assert(compiled.length <= SCRIPT_COMPILED_LIMIT, `${label}.compiled 는 ${SCRIPT_COMPILED_LIMIT}자 이하여야 합니다.`);
      for (const key of ["name", "summary", "sourceHash"] as const) {
        if (command[key] !== undefined) requireString(`${label}.${key}`, command[key]);
      }
      if (command.apiVersion !== undefined) {
        assert(Number.isInteger(command.apiVersion), `${label}.apiVersion 는 정수여야 합니다.`);
      }
      if (command.effects !== undefined) requireRecord(`${label}.effects`, command.effects);
      if (command.explanation !== undefined) requireRecord(`${label}.explanation`, command.explanation);
      return;
    }
    case "pluginCommand": {
      const pluginId = requireString(`${label}.pluginId`, command.pluginId);
      const commandId = requireString(`${label}.command`, command.command);
      assert(pluginId.length <= 64, `${label}.pluginId 는 64자 이하여야 합니다.`);
      assert(commandId.length <= 64, `${label}.command 는 64자 이하여야 합니다.`);
      if (command.args !== undefined) {
        const argsRecord = requireRecord(`${label}.args`, command.args);
        for (const [key, value] of Object.entries(argsRecord)) {
          assert(
            typeof value === "string" ||
              typeof value === "boolean" ||
              (typeof value === "number" && Number.isFinite(value)),
            `${label}.args.${key} 는 문자열, 유한한 숫자, 또는 불리언이어야 합니다.`,
          );
        }
      }
      return;
    }
    case "spawnFieldEnemy": {
      const spawn = requireRecord(`${label}.spawn`, command.spawn) as { id?: unknown; troopId?: unknown; area?: unknown };
      requireString(`${label}.spawn.id`, spawn.id);
      requireString(`${label}.spawn.troopId`, spawn.troopId);
      requireRecord(`${label}.spawn.area`, spawn.area);
      return;
    }
    case "despawnFieldEnemy":
      requireString(`${label}.spawnId`, command.spawnId);
      return;
    case "tacticsBattle":
      requireString(`${label}.troopId`, command.troopId);
      if (command.width !== undefined) requireNumber(`${label}.width`, command.width);
      if (command.height !== undefined) requireNumber(`${label}.height`, command.height);
      if (command.canLose !== undefined) requireBoolean(`${label}.canLose`, command.canLose);
      if (command.victoryBranch !== undefined) validateCommandArray(`${label}.victoryBranch`, command.victoryBranch);
      if (command.defeatBranch !== undefined) validateCommandArray(`${label}.defeatBranch`, command.defeatBranch);
      return;
    case "runControl": {
      const action = requireString(`${label}.action`, command.action);
      if (action === "start") {
        if (command.seed !== undefined) requireNumber(`${label}.seed`, command.seed);
        if (command.runId !== undefined) requireString(`${label}.runId`, command.runId);
        if (command.startFloor !== undefined) requireNumber(`${label}.startFloor`, command.startFloor);
        return;
      }
      if (action === "advance") {
        if (command.amount !== undefined) {
          const amount = requireNumber(`${label}.amount`, command.amount);
          if (!Number.isInteger(amount) || amount < 1) {
            throw new ProjectFormatError(`${label}.amount는 1 이상의 정수여야 합니다.`);
          }
        }
        return;
      }
      if (action === "end") {
        requireRunResult(`${label}.result`, command.result);
        return;
      }
      if (action === "setFlag") {
        requireString(`${label}.flag`, command.flag);
        requireBoolean(`${label}.value`, command.value);
        return;
      }
      if (action === "resetRoom") {
        if (command.roomId !== undefined) requireString(`${label}.roomId`, command.roomId);
        return;
      }
      throw new ProjectFormatError(`${label}.action가 잘못되었습니다.`);
    }
    case "gameOver":
    case "killPlayer":
      if (command.gameOverId !== undefined) { requireString(`${label}.gameOverId`, command.gameOverId); assert((command.gameOverId as string).trim().length > 0, `${label}.gameOverId is blank.`); }
      if (command.message !== undefined) requireString(`${label}.message`, command.message);
      return;
    case "ending":
      if (command.title !== undefined) requireString(`${label}.title`, command.title);
      if (command.message !== undefined) requireString(`${label}.message`, command.message);
      if (command.presentation !== undefined) validateEndingPresentation(command.presentation, `${label}.presentation`);
      return;
    case "triggerEnding":
      if (command.endingId !== undefined) requireString(`${label}.endingId`, command.endingId);
      return;
    case "addFollower":
      if (command.actorId !== undefined) requireString(`${label}.actorId`, command.actorId);
      if (command.name !== undefined) requireString(`${label}.name`, command.name);
      if (command.graphic !== undefined) requireRecord(`${label}.graphic`, command.graphic);
      return;
    case "removeFollower":
      if (command.name !== undefined) requireString(`${label}.name`, command.name);
      if (command.all !== undefined) requireBoolean(`${label}.all`, command.all);
      return;
    case "setLighting":
      requireNumber(`${label}.ambient`, command.ambient);
      if (command.color !== undefined) requireString(`${label}.color`, command.color);
      if (command.transitionMs !== undefined) requireNumber(`${label}.transitionMs`, command.transitionMs);
      return;
    case "addLight":
      validateLightSource(`${label}.source`, command.source);
      return;
    case "removeLight":
      if (command.id !== undefined) requireString(`${label}.id`, command.id);
      if (command.all !== undefined) requireBoolean(`${label}.all`, command.all);
      return;
    case "setWeather":
      requireWeatherKind(`${label}.weather`, command.weather);
      if (command.intensity !== undefined) {
        const intensity = requireNumber(`${label}.intensity`, command.intensity);
        if (intensity < 0 || intensity > 1) throw new ProjectFormatError(`${label}.intensity는 0~1이어야 합니다.`);
      }
      if (command.transitionMs !== undefined) requireNumber(`${label}.transitionMs`, command.transitionMs);
      return;
    case "showAnimation":
      validateShowAnimationTarget(`${label}.target`, command.target);
      requireString(`${label}.animationId`, command.animationId);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "showEmote":
      validateEmoteTarget(`${label}.target`, command.target);
      requireEmoteKind(`${label}.emote`, command.emote);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      return;
    case "floatingText":
      requireString(`${label}.text`, command.text);
      validateShowAnimationTarget(`${label}.target`, command.target);
      if (command.tone !== undefined) {
        assert(isFloatingTextTone(command.tone), `${label}.tone must be a valid FloatingTextTone`);
      }
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "setStringVariable":
      requireString(`${label}.stringVariableId`, command.stringVariableId);
      assert(isStringVariableOp(command.op), `${label}.op must be "=" | "+=" | "clear"`);
      if (command.value !== undefined) requireString(`${label}.value`, command.value);
      return;
    case "inputText":
      requireString(`${label}.stringVariableId`, command.stringVariableId);
      if (command.prompt !== undefined) requireString(`${label}.prompt`, command.prompt);
      if (command.placeholder !== undefined) requireString(`${label}.placeholder`, command.placeholder);
      if (command.defaultValue !== undefined) requireString(`${label}.defaultValue`, command.defaultValue);
      if (command.maxLength !== undefined) requireNumber(`${label}.maxLength`, command.maxLength);
      if (command.allowCancel !== undefined) requireBoolean(`${label}.allowCancel`, command.allowCancel);
      if (command.cancelSwitchId !== undefined) requireString(`${label}.cancelSwitchId`, command.cancelSwitchId);
      return;
    case "readDocument": {
      requireString(`${label}.title`, command.title);
      if (command.subtitle !== undefined) requireString(`${label}.subtitle`, command.subtitle);
      if (command.style !== undefined) assert(isDocumentStyle(command.style), `${label}.style must be a valid DocumentStyle`);
      const pages = requireArray(`${label}.pages`, command.pages);
      for (let i = 0; i < pages.length; i += 1) {
        requireString(`${label}.pages[${i}]`, pages[i]);
      }
      return;
    }
    case "actionGauge":
      requireString(`${label}.label`, command.label);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.style !== undefined) assert(isActionGaugeStyle(command.style), `${label}.style must be a valid ActionGaugeStyle`);
      if (command.allowCancel !== undefined) requireBoolean(`${label}.allowCancel`, command.allowCancel);
      if (command.resultSwitchId !== undefined) requireString(`${label}.resultSwitchId`, command.resultSwitchId);
      return;
    case "locationBanner":
      requireString(`${label}.title`, command.title);
      if (command.eyebrow !== undefined) requireString(`${label}.eyebrow`, command.eyebrow);
      if (command.subtitle !== undefined) requireString(`${label}.subtitle`, command.subtitle);
      if (command.theme !== undefined) assert(isLocationBannerTheme(command.theme), `${label}.theme must be a valid LocationBannerTheme`);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "speechBubble":
      requireString(`${label}.text`, command.text);
      validateShowAnimationTarget(`${label}.target`, command.target);
      if (command.mood !== undefined) assert(isSpeechBubbleMood(command.mood), `${label}.mood must be a valid SpeechBubbleMood`);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "pushPullObject":
      if (command.targetEventId !== undefined) requireString(`${label}.targetEventId`, command.targetEventId);
      if (command.mode !== undefined) assert(isPushPullMode(command.mode), `${label}.mode must be "push" | "pull"`);
      if (command.direction !== undefined) assert(isPushPullDirection(command.direction), `${label}.direction must be valid`);
      if (command.steps !== undefined) requireNumber(`${label}.steps`, command.steps);
      if (command.speed !== undefined) requireNumber(`${label}.speed`, command.speed);
      if (command.passabilityCheck !== undefined) requireBoolean(`${label}.passabilityCheck`, command.passabilityCheck);
      if (command.successSwitchId !== undefined) requireString(`${label}.successSwitchId`, command.successSwitchId);
      if (command.goalX !== undefined) requireNumber(`${label}.goalX`, command.goalX);
      if (command.goalY !== undefined) requireNumber(`${label}.goalY`, command.goalY);
      if (command.goalSwitchId !== undefined) requireString(`${label}.goalSwitchId`, command.goalSwitchId);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "impactFrame":
      if (command.preset !== undefined) assert(isImpactFramePreset(command.preset), `${label}.preset must be a valid ImpactFramePreset`);
      if (command.hitstopMs !== undefined) requireNumber(`${label}.hitstopMs`, command.hitstopMs);
      if (command.flashColor !== undefined) assert(isImpactFrameFlashColor(command.flashColor), `${label}.flashColor must be valid`);
      if (command.shakeIntensity !== undefined) requireNumber(`${label}.shakeIntensity`, command.shakeIntensity);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "inspectHotspot": {
      requireString(`${label}.title`, command.title);
      if (command.subtitle !== undefined) requireString(`${label}.subtitle`, command.subtitle);
      const hotspots = requireArray(`${label}.hotspots`, command.hotspots);
      for (let i = 0; i < hotspots.length; i += 1) {
        const hs = requireRecord(`${label}.hotspots[${i}]`, hotspots[i]);
        requireString(`${label}.hotspots[${i}].label`, hs.label);
        requireNumber(`${label}.hotspots[${i}].x`, hs.x);
        requireNumber(`${label}.hotspots[${i}].y`, hs.y);
        requireString(`${label}.hotspots[${i}].clueText`, hs.clueText);
        if (hs.switchId !== undefined) requireString(`${label}.hotspots[${i}].switchId`, hs.switchId);
      }
      if (command.allowCancel !== undefined) requireBoolean(`${label}.allowCancel`, command.allowCancel);
      if (command.completedSwitchId !== undefined) requireString(`${label}.completedSwitchId`, command.completedSwitchId);
      return;
    }
    case "combinationLock":
      if (command.prompt !== undefined) requireString(`${label}.prompt`, command.prompt);
      if (command.mode !== undefined) assert(isLockPuzzleMode(command.mode), `${label}.mode must be a valid LockPuzzleMode`);
      requireString(`${label}.answer`, command.answer);
      if (command.allowCancel !== undefined) requireBoolean(`${label}.allowCancel`, command.allowCancel);
      if (command.successSwitchId !== undefined) requireString(`${label}.successSwitchId`, command.successSwitchId);
      return;
    case "characterLeap":
      validateEmoteTarget(`${label}.target`, command.target);
      requireNumber(`${label}.dx`, command.dx);
      requireNumber(`${label}.dy`, command.dy);
      if (command.heightPx !== undefined) requireNumber(`${label}.heightPx`, command.heightPx);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.passabilityCheck !== undefined) requireBoolean(`${label}.passabilityCheck`, command.passabilityCheck);
      if (command.dustEffect !== undefined) requireBoolean(`${label}.dustEffect`, command.dustEffect);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "throwProjectile":
      validateEmoteTarget(`${label}.from`, command.from);
      validateShowAnimationTarget(`${label}.to`, command.to);
      if (command.style !== undefined) assert(isProjectileStyle(command.style), `${label}.style must be a valid ProjectileStyle`);
      if (command.arcHeightPx !== undefined) requireNumber(`${label}.arcHeightPx`, command.arcHeightPx);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.hitSwitchId !== undefined) requireString(`${label}.hitSwitchId`, command.hitSwitchId);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "toastNotification":
      requireString(`${label}.title`, command.title);
      if (command.subtitle !== undefined) requireString(`${label}.subtitle`, command.subtitle);
      if (command.tone !== undefined) assert(isToastTone(command.tone), `${label}.tone must be a valid ToastTone`);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.grantItemId !== undefined) requireString(`${label}.grantItemId`, command.grantItemId);
      if (command.grantCount !== undefined) requireNumber(`${label}.grantCount`, command.grantCount);
      if (command.grantGold !== undefined) requireNumber(`${label}.grantGold`, command.grantGold);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "bossIntroCard":
      requireString(`${label}.title`, command.title);
      if (command.epithet !== undefined) requireString(`${label}.epithet`, command.epithet);
      if (command.subtitle !== undefined) requireString(`${label}.subtitle`, command.subtitle);
      if (command.theme !== undefined) assert(isBossIntroTheme(command.theme), `${label}.theme must be a valid BossIntroTheme`);
      if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      return;
    case "radialChoiceWheel":
      if (command.prompt !== undefined) requireString(`${label}.prompt`, command.prompt);
      requireString(`${label}.upLabel`, command.upLabel);
      requireString(`${label}.rightLabel`, command.rightLabel);
      if (command.downLabel !== undefined) requireString(`${label}.downLabel`, command.downLabel);
      if (command.leftLabel !== undefined) requireString(`${label}.leftLabel`, command.leftLabel);
      requireString(`${label}.variableId`, command.variableId);
      if (command.allowCancel !== undefined) requireBoolean(`${label}.allowCancel`, command.allowCancel);
      return;
    case "scrollingText":
      if (command.heading !== undefined) requireString(`${label}.heading`, command.heading);
      requireString(`${label}.body`, command.body);
      if (command.backdrop !== undefined) assert(isScrollBackdropStyle(command.backdrop), `${label}.backdrop must be a valid ScrollBackdropStyle`);
      if (command.speedPxPerSec !== undefined) requireNumber(`${label}.speedPxPerSec`, command.speedPxPerSec);
      if (command.skippable !== undefined) requireBoolean(`${label}.skippable`, command.skippable);
      return;
    case "visionCone":
      if (command.targetEventId !== undefined) requireString(`${label}.targetEventId`, command.targetEventId);
      if (command.mode !== undefined) assert(isVisionConeMode(command.mode), `${label}.mode must be "enable" | "disable"`);
      if (command.rangeTiles !== undefined) requireNumber(`${label}.rangeTiles`, command.rangeTiles);
      if (command.angleDeg !== undefined) requireNumber(`${label}.angleDeg`, command.angleDeg);
      if (command.color !== undefined) assert(isVisionConeColor(command.color), `${label}.color must be valid`);
      if (command.detectedSwitchId !== undefined) requireString(`${label}.detectedSwitchId`, command.detectedSwitchId);
      return;
    case "crisisCountdown":
      if (command.mode !== undefined) assert(isCrisisCountdownMode(command.mode), `${label}.mode must be "start" | "stop"`);
      if (command.label !== undefined) requireString(`${label}.label`, command.label);
      if (command.durationSec !== undefined) requireNumber(`${label}.durationSec`, command.durationSec);
      if (command.style !== undefined) assert(isCrisisCountdownStyle(command.style), `${label}.style must be valid`);
      if (command.expireSwitchId !== undefined) requireString(`${label}.expireSwitchId`, command.expireSwitchId);
      return;
    case "playMovie":
      requireString(`${label}.resourceId`, command.resourceId);
      if (command.wait !== undefined) requireBoolean(`${label}.wait`, command.wait);
      if (command.skippable !== undefined) requireBoolean(`${label}.skippable`, command.skippable);
      return;
    case "shop": {
      if (command.title !== undefined) requireString(`${label}.title`, command.title);
      if ((command as Record<string, unknown>).shopServiceKind !== undefined) requireString(`${label}.shopServiceKind`, (command as Record<string, unknown>).shopServiceKind);
      if ((command as Record<string, unknown>).investmentLevel !== undefined) requireNumber(`${label}.investmentLevel`, (command as Record<string, unknown>).investmentLevel);
      for (const [index, itemId] of requireArray(`${label}.itemIds`, command.itemIds).entries()) {
        requireString(`${label}.itemIds[${index}]`, itemId);
      }
      if (command.allowSell !== undefined) requireBoolean(`${label}.allowSell`, command.allowSell);
      if (command.quantityMode !== undefined) {
        const qm = requireString(`${label}.quantityMode`, command.quantityMode);
        if (qm !== "single" && qm !== "select") throw new ProjectFormatError(`${label}.quantityMode가 잘못되었습니다.`);
      }
      if (command.shopType !== undefined) {
        const st = requireString(`${label}.shopType`, command.shopType);
        if (st !== "normal" && st !== "buyOnly" && st !== "sellOnly") throw new ProjectFormatError(`${label}.shopType가 잘못되었습니다.`);
      }
      if (command.shopUiPreset !== undefined) {
        const preset = requireString(`${label}.shopUiPreset`, command.shopUiPreset);
        if (!isShopUiPreset(preset)) {
          throw new ProjectFormatError(`${label}.shopUiPreset가 잘못되었습니다.`);
        }
      }
      if (command.messageType !== undefined) {
        const mt = requireString(`${label}.messageType`, command.messageType);
        if (!SHOP_MESSAGE_TYPES.some(messageType => messageType === mt)) throw new ProjectFormatError(`${label}.messageType가 잘못되었습니다.`);
      }
      if (command.merchantGold !== undefined) requireNumber(`${label}.merchantGold`, command.merchantGold);
      if (command.stock !== undefined) validateShopStock(`${label}.stock`, command.stock);
      // restockPolicy 는 유니언이다. 런타임은 이 값을 엄거하게 맞췐보고 그 밖은 shouldRestock 에서
      // false 로 떨어진다 — 오토를 그대로 통과시키면 오류도 경고도 없이 "재입고 안 함" 이 된다.
      // 조용한 오답보다 로드 시점 오류가 낫다.
      if (command.restockPolicy !== undefined) {
        const rp = requireString(`${label}.restockPolicy`, command.restockPolicy);
        if (rp !== "daily" && rp !== "weekly" && rp !== "onDemand") {
          throw new ProjectFormatError(`${label}.restockPolicy가 daily/weekly/onDemand 여야 합니다.`);
        }
      }
      if (command.economy !== undefined) validateShopEconomy(`${label}.economy`, command.economy);
      if (command.merchantGold !== undefined) {
        const mg = requireNumber(`${label}.merchantGold`, command.merchantGold);
        if (mg < 0 || mg > 999999) throw new ProjectFormatError(`${label}.merchantGold가 0~999999여야 합니다.`);
      }
      if (command.branchOnTransaction !== undefined) requireBoolean(`${label}.branchOnTransaction`, command.branchOnTransaction);
      if (command.transactionBranch !== undefined) validateCommandArray(`${label}.transactionBranch`, command.transactionBranch);
      if (command.branchOnFailedTransaction !== undefined) requireBoolean(`${label}.branchOnFailedTransaction`, command.branchOnFailedTransaction);
      if (command.failedTransactionBranch !== undefined) validateCommandArray(`${label}.failedTransactionBranch`, command.failedTransactionBranch);
      return;
    }
    case "inn": {
      if (typeof command.price === "number") {
        if (command.price < 0 || command.price > 999999) throw new ProjectFormatError(`${label}.price가 0~999999여야 합니다.`);
        requireNumber(`${label}.price`, command.price);
      } else {
        validateVariableOperand(`${label}.price`, command.price);
      }
      if (command.note !== undefined) requireString(`${label}.note`, command.note);
      if (command.question !== undefined) requireString(`${label}.question`, command.question);
      if (command.recoverMp !== undefined) requireBoolean(`${label}.recoverMp`, command.recoverMp);
      if (command.advanceToMorning !== undefined) requireBoolean(`${label}.advanceToMorning`, command.advanceToMorning);
      if (command.restDurationMs !== undefined) {
        const restMs = requireNumber(`${label}.restDurationMs`, command.restDurationMs);
        if (restMs < 0 || restMs > 10000) throw new ProjectFormatError(`${label}.restDurationMs가 0~10000이어야 합니다.`);
      }
      if (command.wakeDurationMs !== undefined) {
        const wakeMs = requireNumber(`${label}.wakeDurationMs`, command.wakeDurationMs);
        if (wakeMs < 0 || wakeMs > 10000) throw new ProjectFormatError(`${label}.wakeDurationMs가 0~10000이어야 합니다.`);
      }
      if (command.branchOnStay !== undefined) requireBoolean(`${label}.branchOnStay`, command.branchOnStay);
      if (command.stayedBranch !== undefined) validateCommandArray(`${label}.stayedBranch`, command.stayedBranch);
      if (command.branchOnCancel !== undefined) requireBoolean(`${label}.branchOnCancel`, command.branchOnCancel);
      if (command.cancelledBranch !== undefined) validateCommandArray(`${label}.cancelledBranch`, command.cancelledBranch);
      if (command.branchOnNotEnoughGold !== undefined) requireBoolean(`${label}.branchOnNotEnoughGold`, command.branchOnNotEnoughGold);
      if (command.notEnoughBranch !== undefined) validateCommandArray(`${label}.notEnoughBranch`, command.notEnoughBranch);
      return;
    }
    case "enterHeroName": {
      requireString(`${label}.actorId`, command.actorId);
      requireBoolean(`${label}.showInitialName`, command.showInitialName);
      if (command.stringVariableId !== undefined) requireString(`${label}.stringVariableId`, command.stringVariableId);
      if (command.prompt !== undefined) requireString(`${label}.prompt`, command.prompt);
      if (command.presentation !== undefined && command.presentation !== "window" && command.presentation !== "showcase") {
        throw new ProjectFormatError(`${label}.presentation 은 window 또는 showcase 여야 합니다.`);
      }
      const maxLength = requireNumber(`${label}.maxLength`, command.maxLength);
      if (Number.isInteger(maxLength) && maxLength >= 1 && maxLength <= 12) return;
      throw new ProjectFormatError(`${label}.maxLength가 잘못되었습니다.`);
    }
    case "m2Command":
      validateM2CommandShape(label, command);
      return;
    case "setDifficulty":
      requireString(`${label}.difficultyId`, command.difficultyId);
      return;
    case "storeParty":
      requireString(`${label}.partySetId`, command.partySetId);
      if (command.actorIds !== undefined) {
        requireArray(`${label}.actorIds`, command.actorIds);
        (command.actorIds as unknown[]).forEach((actorId, index) => requireString(`${label}.actorIds[${index}]`, actorId));
      }
      if (command.mapId !== undefined) requireString(`${label}.mapId`, command.mapId);
      if (command.x !== undefined) requireNumber(`${label}.x`, command.x);
      if (command.y !== undefined) requireNumber(`${label}.y`, command.y);
      return;
    case "recallParty":
      requireString(`${label}.partySetId`, command.partySetId);
      return;
    case "removeMonster":
      requireString(`${label}.instanceId`, command.instanceId);
      return;
    case "tradeMonster":
      requireString(`${label}.fromSpeciesId`, command.fromSpeciesId);
      requireString(`${label}.toSpeciesId`, command.toSpeciesId);
      if (command.level !== undefined) requireNumber(`${label}.level`, command.level);
      if (command.nickname !== undefined) requireString(`${label}.nickname`, command.nickname);
      return;
    case "fuseMonsters":
      requireString(`${label}.instanceIdA`, command.instanceIdA);
      requireString(`${label}.instanceIdB`, command.instanceIdB);
      return;
    default:
      return;
  }
}

function validateM2CommandShape(label: string, command: Record<string, unknown>): void {
  const commandId = requireString(`${label}.commandId`, command.commandId);
  const catalog = m2CommandById(commandId);
  if (!catalog) {
    // 비슷한 id 를 붙여 준다(2026-10-25 G30: 없는 m2-045-fade-screen 을 쓰고 한 번 더 돌았다 — 화면 페이드는 m2-202-screen-effect).
    const words = commandId.toLowerCase().split(/[^a-z0-9]+/u).filter((w) => w.length > 2 && w !== "m2");
    const num = commandId.match(/^m2-(\d+)/u)?.[1];
    const near = M2_COMMAND_CATALOG.filter((e) => (num && e.id.startsWith(`m2-${num}-`)) || words.some((w) => e.id.includes(w))).slice(0, 5).map((e) => `${e.id}(${e.title})`);
    const fade = /fade|페이드/iu.test(commandId) ? " 화면 페이드는 m2-202-screen-effect {effect:'fadeOut'|'fadeIn',durationMs}." : "";
    throw new ProjectFormatError(`${label}.commandId를 카탈로그에서 찾을 수 없습니다: ${commandId}${near.length ? ` — 비슷한 것: ${near.join(", ")}.` : ""}${fade}`);
  }
  const fields = requireRecord(`${label}.fields`, command.fields);
  for (const [key, value] of Object.entries(fields)) {
    if (typeof value !== "string" && typeof value !== "number" && typeof value !== "boolean") {
      throw new ProjectFormatError(`${label}.fields.${key}는 문자열·숫자·불리언이어야 합니다.`);
    }
    if (typeof value === "number" && !Number.isFinite(value)) {
      throw new ProjectFormatError(`${label}.fields.${key}가 유한한 숫자가 아닙니다.`);
    }
  }
  for (const spec of catalog.fields) {
    const value = fields[spec.key];
    if (value === undefined) continue;
    switch (spec.type) {
      case "number":
        if (typeof value === "string" && value.trim() !== "" && Number.isFinite(Number(value))) break;
        requireNumber(`${label}.fields.${spec.key}`, value);
        break;
      case "boolean":
        if (typeof value !== "boolean" && value !== "true" && value !== "false") {
          throw new ProjectFormatError(`${label}.fields.${spec.key}가 불리언이 아닙니다.`);
        }
        break;
      case "text":
      case "textarea":
      case "select":
        requireString(`${label}.fields.${spec.key}`, value);
        break;
    }
    if (spec.options && typeof value === "string" && !spec.options.some((option) => option.value === value)
      && !(spec.allowHex && /^#[0-9a-f]{6}$/iu.test(value))) {
      throw new ProjectFormatError(`${label}.fields.${spec.key} 값이 카탈로그 옵션에 없습니다: ${value} — 고를 수 있는 값: ${spec.options.map((o) => o.value).join(", ")}.`);
    }
  }
}

function requireSelfSwitchKey(label: string, value: unknown): void {
  const key = requireString(label, value);
  if (key === "A" || key === "B" || key === "C" || key === "D") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireFacePosition(label: string, value: unknown): void {
  const position = requireString(label, value);
  if (position === "left" || position === "right") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireMessageWindowFormat(label: string, value: unknown): void {
  const format = requireString(label, value);
  if (format === "normal" || format === "transparent") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireMessageWindowPosition(label: string, value: unknown): void {
  const position = requireString(label, value);
  if (position === "top" || position === "center" || position === "bottom") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireChoiceCancelBehavior(label: string, value: unknown): void {
  const behavior = requireString(label, value);
  if (
    behavior === "disallow" ||
    behavior === "choice1" ||
    behavior === "choice2" ||
    behavior === "choice3" ||
    behavior === "choice4" ||
    behavior === "choice5" ||
    behavior === "branch"
  ) return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireActorAmountOp(label: string, value: unknown): void {
  const op = requireString(label, value);
  if (op === "=" || op === "+=" || op === "-=") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireTransferFade(label: string, value: unknown): void {
  const fade = requireString(label, value);
  if (fade === "black" || fade === "white" || fade === "none") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireWeatherKind(label: string, value: unknown): void {
  const kind = requireString(label, value);
  if (kind === "none" || kind === "rain" || kind === "storm" || kind === "snow" || kind === "fog" || kind === "meteor" || kind === "petals") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function validateShowAnimationTarget(label: string, value: unknown): void {
  if (value === "player") return;
  const target = requireRecord(label, value);
  if (target.eventId !== undefined) {
    requireString(`${label}.eventId`, target.eventId);
    return;
  }
  requireNumber(`${label}.x`, target.x);
  requireNumber(`${label}.y`, target.y);
}

function validateEmoteTarget(label: string, value: unknown): void {
  if (value === "player") return;
  const target = requireRecord(label, value);
  requireString(`${label}.eventId`, target.eventId);
}

function requireEmoteKind(label: string, value: unknown): void {
  if (!isEmoteKind(requireString(label, value))) {
    throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
  }
}

function requireCutsceneControlMode(label: string, value: unknown): void {
  const mode = requireString(label, value);
  if (mode === "begin" || mode === "end") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireEquipmentSlot(label: string, value: unknown): void {
  const slot = requireString(label, value);
  if (isEquipmentSlotId(slot)) return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireMonsterMoveTarget(label: string, value: unknown): void {
  const target = requireString(label, value);
  if (target === "party" || target === "box") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireRunResult(label: string, value: unknown): void {
  const result = requireString(label, value);
  if (result === "completed" || result === "failed" || result === "abandoned") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

// Condition 유니온(fork/페이지 조건 공용)이 지원하는 모든 kind를 허용해야 한다.
// switch/variable만 검증하면 item/selfSwitch/gold 조건이 든 프로젝트의 저장/불러오기가 깨진다.
export function validateConditionShape(label: string, value: unknown): void {
  const condition = requireRecord(label, value);
  const kind = requireString(`${label}.kind`, condition.kind);
  switch (kind) {
    case "switch":
      requireString(`${label}.switchId`, condition.switchId);
      requireBoolean(`${label}.value`, condition.value);
      return;
    case "variable":
      requireString(`${label}.variableId`, condition.variableId);
      requireString(`${label}.op`, condition.op);
      requireNumber(`${label}.value`, condition.value);
      return;
    case "selfSwitch":
      requireString(`${label}.key`, condition.key);
      requireBoolean(`${label}.value`, condition.value);
      return;
    case "monsterSpecies":
      if (!requireString(`${label}.speciesId`, condition.speciesId).trim()) break;
      requireBoolean(`${label}.present`, condition.present);
      return;
    case "actor":
      requireString(`${label}.actorId`, condition.actorId);
      requireBoolean(`${label}.present`, condition.present);
      return;
    case "item":
      requireString(`${label}.itemId`, condition.itemId);
      requireBoolean(`${label}.present`, condition.present);
      return;
    case "gold":
      requireString(`${label}.op`, condition.op);
      requireNumber(`${label}.amount`, condition.amount);
      return;
    case "timer":
      requireString(`${label}.timerId`, condition.timerId);
      requireNumber(`${label}.seconds`, condition.seconds);
      return;
    case "timePhase": {
      const phase = requireString(`${label}.phase`, condition.phase);
      if (isTimePhase(phase)) return;
      break;
    }
    case "season": {
      const season = requireString(`${label}.season`, condition.season);
      if (isSeason(season)) return;
      break;
    }
    case "npcActivity":
      requireString(`${label}.activity`, condition.activity);
      return;
    case "insideLocation": {
      const locationId = requireString(`${label}.locationId`, condition.locationId);
      if (locationId.trim().length === 0) break;
      requireBoolean(`${label}.inside`, condition.inside);
      if (condition.eventId !== undefined) requireString(`${label}.eventId`, condition.eventId);
      return;
    }
    case "friendshipAtLeast":
      if (condition.npcKey !== undefined) requireString(`${label}.npcKey`, condition.npcKey);
      requireNumber(`${label}.value`, condition.value);
      return;
    case "relationshipAtLeast": {
      if (condition.npcKey !== undefined) requireString(`${label}.npcKey`, condition.npcKey);
      const state = requireString(`${label}.state`, condition.state);
      if (isRelationshipState(state)) return;
      throw new ProjectFormatError(`${label}.state 값이 올바르지 않습니다: ${state}`);
    }
    case "battleResult": {
      const result = requireString(`${label}.result`, condition.result);
      if (result === "victory" || result === "defeat" || result === "escape") return;
      break;
    }
    case "run": {
      const query = requireString(`${label}.query`, condition.query);
      if (query === "active") {
        if (condition.value !== undefined) requireBoolean(`${label}.value`, condition.value);
        return;
      }
      if (query === "floor") {
        requireString(`${label}.op`, condition.op);
        requireNumber(`${label}.value`, condition.value);
        return;
      }
      if (query === "flag") {
        requireString(`${label}.flag`, condition.flag);
        requireBoolean(`${label}.value`, condition.value);
        return;
      }
      if (query === "result") {
        requireRunResult(`${label}.result`, condition.result);
        return;
      }
      throw new ProjectFormatError(`${label}.query가 잘못되었습니다.`);
    }
    case "difficulty":
      requireString(`${label}.difficultyId`, condition.difficultyId);
      return;
    case "itemUsed":
      requireString(`${label}.itemId`, condition.itemId);
      return;
    case "all":
    case "any": {
      const children = requireArray(`${label}.conditions`, condition.conditions);
      for (const [index, child] of children.entries()) {
        validateConditionShape(`${label}.conditions[${index}]`, child);
      }
      return;
    }
    case "not":
      validateConditionShape(`${label}.condition`, condition.condition);
      return;
    case "actorStat":
      requireString(`${label}.actorId`, condition.actorId);
      assert(["level", "hp", "mp", "hpPercent", "mpPercent"].includes(requireString(`${label}.stat`, condition.stat)), `${label}.stat 값이 올바르지 않습니다.`);
      requireString(`${label}.op`, condition.op);
      requireNumber(`${label}.value`, condition.value);
      return;
    case "actorState":
      requireString(`${label}.actorId`, condition.actorId);
      requireString(`${label}.stateId`, condition.stateId);
      requireBoolean(`${label}.present`, condition.present);
      return;
    case "partyLeader":
      requireString(`${label}.actorId`, condition.actorId);
      return;
    case "partyKnowsSkill":
      requireString(`${label}.skillId`, condition.skillId);
      if (condition.present !== undefined) requireBoolean(`${label}.present`, condition.present);
      return;
    case "badgeCount":
    case "partySize":
    case "clearCount":
      requireString(`${label}.op`, condition.op);
      requireNumber(`${label}.value`, condition.value);
      return;
    case "facing":
      assert(condition.subject === "player" || condition.subject === "event", `${label}.subject 값이 올바르지 않습니다.`);
      assert(["up", "down", "left", "right"].includes(requireString(`${label}.dir`, condition.dir)), `${label}.dir 값이 올바르지 않습니다.`);
      return;
    case "relativeFacing":
      assert(["playerBehindEvent", "eventBehindPlayer", "playerFacingEvent"].includes(requireString(`${label}.relation`, condition.relation)), `${label}.relation 값이 올바르지 않습니다.`);
      return;
    case "hiding":
    case "newGamePlus":
      requireBoolean(`${label}.value`, condition.value);
      return;
    case "eventSeesPlayer":
      requireString(`${label}.eventId`, condition.eventId);
      if (condition.range !== undefined) requireNumber(`${label}.range`, condition.range);
      if (condition.sameRoom !== undefined) requireBoolean(`${label}.sameRoom`, condition.sameRoom);
      if (condition.requireFacing !== undefined) requireBoolean(`${label}.requireFacing`, condition.requireFacing);
      if (condition.hearRange !== undefined) requireNumber(`${label}.hearRange`, condition.hearRange);
      if (condition.value !== undefined) requireBoolean(`${label}.value`, condition.value);
      if (condition.watchers !== undefined) {
        const watchers = requireRecord(`${label}.watchers`, condition.watchers);
        for (const key of ["characterId", "name", "locationId"] as const) {
          if (watchers[key] !== undefined) requireString(`${label}.watchers.${key}`, watchers[key]);
        }
      }
      if (condition.doorsBlock !== undefined) requireBoolean(`${label}.doorsBlock`, condition.doorsBlock);
      if (condition.darkness !== undefined) {
        const darkness = requireRecord(`${label}.darkness`, condition.darkness);
        for (const key of ["night", "dark", "darkAmbient"] as const) {
          if (darkness[key] !== undefined) requireNumber(`${label}.darkness.${key}`, darkness[key]);
        }
      }
      return;
    case "pursuitActive":
      if (condition.eventId !== undefined) requireString(`${label}.eventId`, condition.eventId);
      requireBoolean(`${label}.value`, condition.value);
      return;
    case "endingSeen":
      requireString(`${label}.endingId`, condition.endingId);
      requireBoolean(`${label}.value`, condition.value);
      return;
    case "weekday":
      for (const [index, day] of requireArray(`${label}.weekdays`, condition.weekdays).entries()) {
        const value = requireNumber(`${label}.weekdays[${index}]`, day);
        assert(Number.isInteger(value) && value >= 0 && value <= 6, `${label}.weekdays[${index}] 는 0~6 이어야 합니다.`);
      }
      return;
    case "stringVariable":
      requireString(`${label}.stringVariableId`, condition.stringVariableId);
      assert(["==", "!=", "contains", "empty"].includes(requireString(`${label}.op`, condition.op)), `${label}.op 값이 올바르지 않습니다.`);
      requireString(`${label}.value`, condition.value);
      return;
  }
  throw new ProjectFormatError(`${label}: 알 수 없는 condition kind: ${kind}`);
}

/**
 * 상점 경제 설정을 검사한다.
 *
 * 런타임은 이 값들을 `=== true` 로 엄거하게 맞췐보고 `normalizeHaggleConfig` 가 숫자를
 * 고정하밌으로 오토가 있어도 **통지 않는다.** 그게 더 나쁘다 — `haggleEnabled: "yes"` 는
 * 참 같은 문자열이지만 `=== true` 가 아니라 저자가 컸 기능이 오류도 경고도 없이 조용하
 * 꺼진다. 저작 실수를 로드 지점에서 드러내는 것이 이 검사의 목적이다.
 */
export function validateShopEconomy(label: string, value: unknown): void {
  const economy = requireRecord(label, value);
  for (const flag of [
    "dynamicPricing",
    "haggleEnabled",
    "closingSaleEnabled",
    "shopkeeperEnabled",
  ] as const) {
    if (economy[flag] !== undefined) requireBoolean(`${label}.${flag}`, economy[flag]);
  }
  for (const [key, min, max] of [
    ["inflationFactor", 0, 100],
    ["tradeRouteMarkup", 0, 100],
  ] as const) {
    if (economy[key] === undefined) continue;
    const n = requireNumber(`${label}.${key}`, economy[key]);
    if (!Number.isFinite(n) || n < min || n > max) {
      throw new ProjectFormatError(`${label}.${key}가 ${min}~${max} 사이 유한수여야 합니다.`);
    }
  }
  if (economy.haggle !== undefined) {
    const haggle = requireRecord(`${label}.haggle`, economy.haggle);
    // 상한은 런타임 고정 범위보다 넓게 둔다 — 여기서 막으려는 것은 1.79e308 같은
    // 무한대·송실로 저장된 값이지 집필한 수자가 아니다.
    for (const [key, min, max] of [
      ["patience", 0, 999],
      ["insultRatio", 0, 1],
      ["maxDiscount", 0, 1],
    ] as const) {
      if (haggle[key] === undefined) continue;
      const n = requireNumber(`${label}.haggle.${key}`, haggle[key]);
      if (!Number.isFinite(n) || n < min || n > max) {
        throw new ProjectFormatError(`${label}.haggle.${key}가 ${min}~${max} 사이 유한수여야 합니다.`);
      }
    }
    if (haggle.skillId !== undefined) requireString(`${label}.haggle.skillId`, haggle.skillId);
  }
}

export function validateShopStock(label: string, value: unknown): void {
  for (const [index, stockValue] of requireArray(label, value).entries()) {
    const entry = requireRecord(`${label}[${index}]`, stockValue);
    requireString(`${label}[${index}].itemId`, entry.itemId);
    if (entry.seasons !== undefined) {
      for (const [seasonIndex, seasonValue] of requireArray(`${label}[${index}].seasons`, entry.seasons).entries()) {
        const season = requireString(`${label}[${index}].seasons[${seasonIndex}]`, seasonValue);
        if (!isSeason(season)) throw new ProjectFormatError(`${label}[${index}].seasons[${seasonIndex}]가 잘못되었습니다.`);
      }
    }
    if (entry.priceOverride !== undefined) {
      const priceOverride = requireNumber(`${label}[${index}].priceOverride`, entry.priceOverride);
      if (priceOverride < 0 || priceOverride > 999999) throw new ProjectFormatError(`${label}[${index}].priceOverride가 0~999999여야 합니다.`);
    }
    if (entry.priceBySeason !== undefined) {
      const prices = requireRecord(`${label}[${index}].priceBySeason`, entry.priceBySeason);
      for (const [season, price] of Object.entries(prices)) {
        if (!isSeason(season)) throw new ProjectFormatError(`${label}[${index}].priceBySeason.${season} 계절이 잘못되었습니다.`);
        const seasonalPrice = requireNumber(`${label}[${index}].priceBySeason.${season}`, price);
        if (seasonalPrice < 0 || seasonalPrice > 999999) throw new ProjectFormatError(`${label}[${index}].priceBySeason.${season}가 0~999999여야 합니다.`);
      }
    }
  }
}

export function validateMoveRoute(label: string, value: unknown): void {
  const route = requireRecord(label, value);
  for (const [index, move] of requireArray(`${label}.moves`, route.moves).entries()) {
    validateMoveCommandShape(`${label}.moves[${index}]`, move);
  }
  requireBoolean(`${label}.repeat`, route.repeat);
}

function validateMoveCommandShape(label: string, value: unknown): void {
  const command = requireRecord(label, value);
  const kind = requireString(`${label}.kind`, command.kind);
  switch (kind) {
    case "move":
    case "turn":
      requireDir(`${label}.dir`, command.dir);
      return;
    case "moveDiagonal":
      requireHorizontalDir(`${label}.horizontal`, command.horizontal);
      requireVerticalDir(`${label}.vertical`, command.vertical);
      return;
    case "jump":
      requireNumber(`${label}.dx`, command.dx);
      requireNumber(`${label}.dy`, command.dy);
      validateHopFields(label, command);
      return;
    case "dropIn":
      validateHopFields(label, command);
      if (command.impact !== undefined) requireBoolean(`${label}.impact`, command.impact);
      return;
    case "turnRelative":
      requireRelativeTurn(`${label}.turn`, command.turn);
      return;
    case "setDirectionFix":
    case "setThrough":
    case "setAnimation":
      requireBoolean(`${label}.enabled`, command.enabled);
      return;
    case "changeOpacity":
    case "changeSpeed":
    case "changeFrequency":
      requireNumber(`${label}.delta`, command.delta);
      return;
    case "setSwitch":
      requireString(`${label}.switchId`, command.switchId);
      requireBoolean(`${label}.value`, command.value);
      return;
    case "changeGraphic":
      requireString(`${label}.spriteId`, command.spriteId);
      return;
    case "npcTransfer":
      requireString(`${label}.mapId`, command.mapId);
      requireNumber(`${label}.x`, command.x);
      requireNumber(`${label}.y`, command.y);
      if (command.direction !== undefined) requireDir(`${label}.direction`, command.direction);
      return;
    case "playSe":
      requireString(`${label}.resourceId`, command.resourceId);
      return;
    case "approach":
    case "turnToward":
      // 대상은 target("@player"·이벤트 id) 또는 x,y 칸. 둘 다 없어도 형식 오류는 아니다(런타임이 건너뛴다).
      if (command.target !== undefined) requireString(`${label}.target`, command.target);
      if (command.x !== undefined) requireNumber(`${label}.x`, command.x);
      if (command.y !== undefined) requireNumber(`${label}.y`, command.y);
      if (kind === "approach" && command.distance !== undefined) requireNumber(`${label}.distance`, command.distance);
      return;
    case "exitVia":
    case "enterVia":
      if (command.target !== undefined) requireString(`${label}.target`, command.target);
      if (command.x !== undefined) requireNumber(`${label}.x`, command.x);
      if (command.y !== undefined) requireNumber(`${label}.y`, command.y);
      if (command.se !== undefined) requireString(`${label}.se`, command.se);
      if (command.closeSe !== undefined) requireString(`${label}.closeSe`, command.closeSe);
      if (kind === "enterVia" && command.dir !== undefined) requireDir(`${label}.dir`, command.dir);
      return;
    case "doorCue":
      if (command.target !== undefined) requireString(`${label}.target`, command.target);
      if (command.frame !== undefined) requireNumber(`${label}.frame`, command.frame);
      if (command.se !== undefined) requireString(`${label}.se`, command.se);
      if (command.ms !== undefined) requireNumber(`${label}.ms`, command.ms);
      return;
    case "placeAt":
      requireNumber(`${label}.x`, command.x);
      requireNumber(`${label}.y`, command.y);
      return;
    case "moveRandom":
    case "moveTowardPlayer":
    case "moveAwayFromPlayer":
    case "stepForward":
    case "land":
    case "turnRandom":
    case "turnTowardPlayer":
    case "turnAwayFromPlayer":
    case "wait":
      return;
    default:
      throw new ProjectFormatError(`${label}: 알 수 없는 move command kind: ${kind}`);
  }
}

/** jump·dropIn 이 공유하는 체공 옵션. 세 필드 모두 생략 가능하고, 값 범위는 런타임이 clamp 한다. */
function validateHopFields(label: string, command: Record<string, unknown>): void {
  if (command.heightPx !== undefined) requireNumber(`${label}.heightPx`, command.heightPx);
  if (command.durationMs !== undefined) requireNumber(`${label}.durationMs`, command.durationMs);
  if (command.se !== undefined) requireString(`${label}.se`, command.se);
}

function requireDir(label: string, value: unknown): void {
  const dir = requireString(label, value);
  if (dir === "left" || dir === "right" || dir === "up" || dir === "down") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireTransferDirection(label: string, value: unknown): void {
  const direction = requireString(label, value);
  if (direction === "retain" || direction === "left" || direction === "right" || direction === "up" || direction === "down") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function validateVariableOperand(label: string, value: unknown): void {
  if (typeof value === "number") return;
  const operand = requireRecord(label, value);
  if (requireString(`${label}.kind`, operand.kind) !== "var") {
    throw new ProjectFormatError(`${label}: 알 수 없는 변수 피연산자입니다.`);
  }
  requireString(`${label}.id`, operand.id);
}

function validateSwitchValue(label: string, value: unknown): void {
  if (typeof value === "boolean") return;
  if (value === "toggle") return;
  const operand = requireRecord(label, value);
  if (requireString(`${label}.kind`, operand.kind) !== "var") {
    throw new ProjectFormatError(`${label}: 알 수 없는 스위치 값입니다.`);
  }
  requireString(`${label}.id`, operand.id);
}

function requireHorizontalDir(label: string, value: unknown): void {
  const dir = requireString(label, value);
  if (dir === "left" || dir === "right") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireVerticalDir(label: string, value: unknown): void {
  const dir = requireString(label, value);
  if (dir === "up" || dir === "down") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}

function requireRelativeTurn(label: string, value: unknown): void {
  const turn = requireString(label, value);
  if (turn === "right90" || turn === "left90" || turn === "turn180" || turn === "leftOrRight90") return;
  throw new ProjectFormatError(`${label}가 잘못되었습니다.`);
}
