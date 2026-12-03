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
    case "floatingText":
      return { kind: "floatingText", text: "+1 약초", target: { eventId: "" }, tone: "reward", durationMs: 1200, wait: false };
    case "setStringVariable":
      return { kind: "setStringVariable", stringVariableId: "str_var_1", op: "=", value: "암호정답" };
    case "inputText":
      return { kind: "inputText", stringVariableId: "str_var_1", prompt: "암호를 입력하세요", placeholder: "최대 16자", maxLength: 16, allowCancel: true };
    case "readDocument":
      return {
        kind: "readDocument",
        title: "낡은 일지",
        subtitle: "책상 서랍에서 발견",
        style: "parchment",
        pages: ["첫 번째 장의 기록이 희미하게 남아 있다."],
      };
    case "actionGauge":
      return { kind: "actionGauge", label: "약초 채집 중...", style: "gather", durationMs: 1500, allowCancel: true };
    case "locationBanner":
      return { kind: "locationBanner", eyebrow: "제1장", title: "안개 낀 버들항", subtitle: "잊힌 종소리가 울리는 포구", theme: "classic", durationMs: 2400, wait: false };
    case "speechBubble":
      return { kind: "speechBubble", text: "거기 누구냐!", target: { eventId: "" }, mood: "normal", durationMs: 1800, wait: false };
    case "pushPullObject":
      return { kind: "pushPullObject", mode: "push", direction: "fromPlayer", steps: 1, speed: 3, passabilityCheck: true, wait: true };
    case "impactFrame":
      return { kind: "impactFrame", preset: "hit", flashColor: "white", hitstopMs: 110, shakeIntensity: 6, durationMs: 320, wait: true };
    case "inspectHotspot":
      return {
        kind: "inspectHotspot",
        title: "현장 조사",
        subtitle: "수상한 흔적을 클릭해 단서를 확인하세요",
        hotspots: [
          { label: "책상 서랍", x: 32, y: 48, clueText: "오래된 황동 열쇠 자국이 남아 있다." },
          { label: "벽면 초상화", x: 68, y: 36, clueText: "액자 뒤편에 금고 번호 힌트가 적혀 있다." },
        ],
        allowCancel: true,
      };
    case "combinationLock":
      return {
        kind: "combinationLock",
        prompt: "금고 다이얼을 맞춰 잠금을 해제하세요",
        mode: "digits",
        answer: "739",
        allowCancel: true,
      };
    case "characterLeap":
      return {
        kind: "characterLeap",
        target: "player",
        dx: 2,
        dy: 0,
        heightPx: 22,
        durationMs: 380,
        passabilityCheck: true,
        dustEffect: true,
        wait: true,
      };
    case "throwProjectile":
      return {
        kind: "throwProjectile",
        from: { eventId: "" },
        to: "player",
        style: "arrow",
        arcHeightPx: 18,
        durationMs: 360,
        wait: true,
      };
    case "toastNotification":
      return {
        kind: "toastNotification",
        title: "새 단서를 획득했습니다!",
        subtitle: "수첩에 기록되었습니다",
        tone: "item",
        durationMs: 2200,
      };
    case "bossIntroCard":
      return {
        kind: "bossIntroCard",
        epithet: "심연의 파수꾼",
        title: "크라켄 로드",
        subtitle: "북쪽 등대 지하 해구",
        theme: "boss",
        durationMs: 2400,
        wait: true,
      };
    case "radialChoiceWheel":
      return {
        kind: "radialChoiceWheel",
        prompt: "어떤 행동을 취할까요?",
        upLabel: "자세히 살피기",
        rightLabel: "힘껏 밀어보기",
        downLabel: "아이템 사용",
        leftLabel: "물러서기",
        variableId: "",
        allowCancel: true,
      };
    case "scrollingText":
      return {
        kind: "scrollingText",
        heading: "제 1 장을 마치며",
        body: "안개 낀 항구를 뒤로하고,\n일행은 북쪽 등대의 불빛을 향해 걸음을 옮겼다.",
        backdrop: "dim",
        speedPxPerSec: 36,
        skippable: true,
      };
    case "visionCone":
      return {
        kind: "visionCone",
        mode: "enable",
        rangeTiles: 4,
        angleDeg: 70,
        color: "amber",
      };
    case "crisisCountdown":
      return {
        kind: "crisisCountdown",
        mode: "start",
        label: "신전 붕괴까지",
        durationSec: 45,
        style: "danger",
      };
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
