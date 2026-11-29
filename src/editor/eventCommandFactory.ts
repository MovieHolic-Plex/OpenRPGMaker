import type { Command } from "@/project/types";
import { createDefaultM2Fields, M2_COMMAND_CATALOG, m2CommandById } from "@/project/eventCommands/m2Catalog";
import { defaultMoveRoute } from "./eventCommands/quickAuthoringDefaults";

export function newCommand(kind: Command["kind"]): Command {
  switch (kind) {
    case "text":
      return { kind: "text", speaker: "", body: "" };
    case "changeFace":
      return { kind: "changeFace", resourceId: "easyrpg-faceset-actor1-00", position: "left", flipHorizontally: false };
    case "choices":
      return { kind: "choices", prompt: "", options: [{ text: "예", branch: [] }, { text: "아니오", branch: [] }], cancelBehavior: "choice2" };
    case "presentItem":
      return { kind: "presentItem", prompt: "무엇을 보여줄까?", options: [], otherwiseBranch: [], cancelBranch: [] };
    case "planSchedule":
      return { kind: "planSchedule", scheduleId: "" };
    case "runSchedule":
      return { kind: "runSchedule", scheduleId: "" };
    case "fork":
      return { kind: "fork", condition: { kind: "switch", switchId: "", value: true }, then: [] };
    case "chance":
      return { kind: "chance", branches: [
        { label: "결과 1", weight: 1, then: [] },
        { label: "결과 2", weight: 1, then: [] },
      ] };
    case "wait":
      return { kind: "wait", ms: 500 };
    case "inputWait":
      return { kind: "inputWait", variableId: "" };
    case "inputNumber":
      return { kind: "inputNumber", variableId: "", digits: 1 };
    case "label":
      return { kind: "label", name: "L1" };
    case "gotoLabel":
      return { kind: "gotoLabel", name: "L1" };
    case "loop":
      return { kind: "loop", body: [{ kind: "text", body: "" }] };
    case "breakLoop":
      return { kind: "breakLoop" };
    case "setSwitch":
      return { kind: "setSwitch", switchId: "", value: true };
    case "setVariable":
      return { kind: "setVariable", variableId: "", op: "=", value: 0 };
    case "timer":
      return { kind: "timer", action: "set", seconds: 60, timerId: "timer1" };
    case "advanceTime":
      return { kind: "advanceTime", minutes: 10 };
    case "advanceCropGrowth":
      return { kind: "advanceCropGrowth", days: 1 };
    case "setTime":
      return { kind: "setTime", hour: 6, minute: 0 };
    case "sleepUntilMorning":
      return { kind: "sleepUntilMorning" };
    case "transfer":
      return { kind: "transfer", mapId: "", x: 0, y: 0, direction: "retain", fade: "black" };
    case "moveEvent":
      // 기본 경로는 한 걸음이다 — 「이동 명령 없음」 무대로 열지 않는다.
      return { kind: "moveEvent", eventId: "", route: defaultMoveRoute() };
    case "setEventGraphicPattern":
      return { kind: "setEventGraphicPattern", eventId: "", pattern: 0 };
    case "changeTile":
      return { kind: "changeTile", mapId: "", layer: "lower", x: 0, y: 0, tile: 0 };
    case "callCommonEvent":
      return { kind: "callCommonEvent", commonEventId: "" };
    case "callMapEvent":
      return { kind: "callMapEvent", eventId: "" };
    case "battleProcessing":
      return { kind: "battleProcessing", troopId: "", canEscape: true, canLose: false };
    case "learnSkill":
      return { kind: "learnSkill", actorId: "", skillId: "" };
    case "changeExp":
      return { kind: "changeExp", actorId: "", op: "+=", amount: 10 };
    case "changeLevel":
      return { kind: "changeLevel", actorId: "", op: "+=", amount: 1 };
    case "changeLifeSkillExp":
      return { kind: "changeLifeSkillExp", skillId: "", op: "+=", amount: 10 };
    case "promoteActor":
      return { kind: "promoteActor", actorId: "", toClassId: "", successBranch: [], failureBranch: [] };
    case "changeEquipment":
      return { kind: "changeEquipment", actorId: "", slot: "weapon", equipmentId: "" };
    case "changeActorHp":
      return { kind: "changeActorHp", actorId: "", op: "-=", amount: 10 };
    case "changeActorMp":
      return { kind: "changeActorMp", actorId: "", op: "-=", amount: 5 };
    case "recoverAll":
      return { kind: "recoverAll", actorId: "" };
    case "enterHeroName":
      return { kind: "enterHeroName", actorId: "", maxLength: 6, showInitialName: true };
    case "changeGold":
      return { kind: "changeGold", op: "+=", amount: 10 };
    case "changeItem":
      return { kind: "changeItem", itemId: "", op: "+=", amount: 1 };
    case "craftRecipe":
      return { kind: "craftRecipe", recipeId: "" };
    case "openCraftShop":
      return { kind: "openCraftShop" };
    case "applyItemUpgrade":
      return { kind: "applyItemUpgrade", upgradeId: "" };
    case "equipTool":
      return { kind: "equipTool", itemId: "" };
    case "openChest":
      return { kind: "openChest", chestId: "", template: "farm" };
    case "changeFriendship":
      return { kind: "changeFriendship", npcKey: "", delta: 20 };
    case "setRelationship":
      return { kind: "setRelationship", npcKey: "", state: "dating" };
    case "changeFactionStance":
      return { kind: "changeFactionStance", a: "player", b: "enemy", op: "+=", value: 1 };
    case "getFriendship":
      return { kind: "getFriendship", npcKey: "", variableId: "" };
    case "changeParty":
      return { kind: "changeParty", actorId: "", action: "add" };
    case "giveMonster":
      return { kind: "giveMonster", speciesId: "species_wild_slime", level: 5 };
    case "moveMonster":
      return { kind: "moveMonster", instanceId: "", to: "party" };
    case "evolveMonster":
      return { kind: "evolveMonster", instanceId: "", toSpeciesId: "", successBranch: [], failureBranch: [] };
    case "addFollower":
      return { kind: "addFollower", actorId: "", name: "" };
    case "removeFollower":
      return { kind: "removeFollower", all: true };
    case "setLighting":
      return { kind: "setLighting", ambient: 0.85, color: "#000000", transitionMs: 0 };
    case "addLight":
      return { kind: "addLight", source: { id: "light_1", at: "player", radius: 4, intensity: 1 } };
    case "removeLight":
      return { kind: "removeLight", all: true };
    case "setWeather":
      return { kind: "setWeather", weather: "rain", intensity: 0.5, transitionMs: 0 };
    case "showAnimation":
      return { kind: "showAnimation", target: "player", animationId: "anim_hit", wait: false };
    case "showEmote":
      return { kind: "showEmote", target: { eventId: "" }, emote: "heart" };
    case "showPicture":
      return { kind: "showPicture", pictureId: "pic1", resourceId: "tex_tiles_default", x: 0, y: 0 };
    case "erasePicture":
      return { kind: "erasePicture", pictureId: "pic1" };
    case "playAudio":
      return { kind: "playAudio", resourceId: "", loop: false };
    case "playMovie":
      return { kind: "playMovie", resourceId: "", wait: true, skippable: true };
    case "stopAudio":
      return { kind: "stopAudio" };
    case "cutsceneControl":
      return { kind: "cutsceneControl", mode: "begin", skippable: false };
    case "displayTextSettings":
      return {
        kind: "displayTextSettings",
        format: "normal",
        position: "bottom",
        preventObscuringPlayer: true,
        allowEventMovementDuringWait: false,
      };
    case "shop":
      return {
        kind: "shop",
        // 진열은 상품 추가·서식만 채운다. 없는 잡화 ID를 기본값으로 심지 않는다.
        itemIds: [],
        allowSell: true,
        quantityMode: "single",
        shopType: "normal",
        messageType: "welcome",
        merchantGold: 100,
        branchOnTransaction: false,
        transactionBranch: [],
        branchOnFailedTransaction: false,
        failedTransactionBranch: [],
      };
    case "inn":
      return { kind: "inn", price: 20 };
    case "checkpointSave":
      return { kind: "checkpointSave" };
    case "openSaveMenu":
      return { kind: "openSaveMenu" };
    case "spawnFieldEnemy":
      return { kind: "spawnFieldEnemy", spawn: { id: "spawn_new", troopId: "", area: { x: 0, y: 0, w: 3, h: 3 }, chase: true } };
    case "despawnFieldEnemy":
      return { kind: "despawnFieldEnemy", spawnId: "" };
    case "tacticsBattle":
      return { kind: "tacticsBattle", troopId: "", canLose: false, victoryBranch: [], defeatBranch: [] };
    case "runControl":
      return { kind: "runControl", action: "start" };
    case "killPlayer":
      return { kind: "killPlayer", message: "" };
    case "triggerEnding":
      return { kind: "triggerEnding" };
    case "gameOver":
      return { kind: "gameOver" };
    case "ending":
      return { kind: "ending", title: "The End", message: "Thank you for playing." };
    case "returnToTitle":
      return { kind: "returnToTitle" };
    case "setFlag":
      return { kind: "setFlag", flag: "flag1", value: true };
    case "setSelfSwitch":
      return { kind: "setSelfSwitch", key: "A", value: true };
    case "m2Command":
      return newM2Command(M2_COMMAND_CATALOG[0]?.id ?? "m2-unknown");
    case "setDifficulty":
      return { kind: "setDifficulty", difficultyId: "" };
    case "storeParty":
      return { kind: "storeParty", partySetId: "party_a" };
    case "recallParty":
      return { kind: "recallParty", partySetId: "party_a" };
    case "removeMonster":
      return { kind: "removeMonster", instanceId: "" };
    case "tradeMonster":
      return { kind: "tradeMonster", fromSpeciesId: "", toSpeciesId: "" };
    case "fuseMonsters":
      return { kind: "fuseMonsters", instanceIdA: "", instanceIdB: "" };
    case "script":
      return { kind: "script", source: "", compiled: "" };
    case "pluginCommand":
      return { kind: "pluginCommand", pluginId: "", command: "" };
    default: {
      const _exhaustive: never = kind;
      void _exhaustive;
      return { kind: "text", body: "" };
    }
  }
}

export function newM2Command(commandId: string): Extract<Command, { kind: "m2Command" }> {
  const entry = m2CommandById(commandId);
  return {
    kind: "m2Command",
    commandId,
    fields: entry ? createDefaultM2Fields(entry) : {},
  };
}
