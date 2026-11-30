import { nativeManifestEntry } from "../specTypes";

export const DIALOGUE_SPECS = {
  text: nativeManifestEntry("dialogue", { kind: "text", speaker: "Guide", body: "Contract text" }),
  changeFace: nativeManifestEntry("dialogue", {
    kind: "changeFace",
    resourceId: "resource_contract",
    position: "left",
    flipHorizontally: false,
  }),
  choices: nativeManifestEntry("dialogue", {
    kind: "choices",
    prompt: "Choose",
    options: [{ text: "Continue", branch: [] }],
    cancelBehavior: "disallow",
  }),
  presentItem: nativeManifestEntry("dialogue", {
    kind: "presentItem",
    prompt: "Present",
    options: [{ itemId: "item_contract", branch: [] }],
  }),
  planSchedule: nativeManifestEntry("dialogue", { kind: "planSchedule", scheduleId: "schedule_contract" }),
  runSchedule: nativeManifestEntry("dialogue", { kind: "runSchedule", scheduleId: "schedule_contract" }),
  inputWait: nativeManifestEntry("dialogue", { kind: "inputWait", variableId: "variable_contract" }),
  inputNumber: nativeManifestEntry("dialogue", {
    kind: "inputNumber",
    variableId: "variable_contract",
    digits: 2,
  }),
  inputText: nativeManifestEntry("dialogue", {
    kind: "inputText",
    stringVariableId: "str_contract",
    prompt: "Enter code",
    maxLength: 12,
  }),
  readDocument: nativeManifestEntry("dialogue", {
    kind: "readDocument",
    title: "Contract Note",
    style: "parchment",
    pages: ["Page 1"],
  }),
  actionGauge: nativeManifestEntry("dialogue", {
    kind: "actionGauge",
    label: "Gathering...",
    style: "gather",
    durationMs: 1200,
  }),
  speechBubble: nativeManifestEntry("dialogue", {
    kind: "speechBubble",
    text: "Watch out!",
    target: "player",
    mood: "shout",
    durationMs: 1500,
  }),
  toastNotification: nativeManifestEntry("dialogue", {
    kind: "toastNotification",
    title: "Clue Found!",
    tone: "unlock",
    durationMs: 1800,
  }),
  inspectHotspot: nativeManifestEntry("dialogue", {
    kind: "inspectHotspot",
    title: "Desk Inspection",
    hotspots: [{ label: "Drawer", x: 30, y: 45, clueText: "A brass key." }],
  }),
  combinationLock: nativeManifestEntry("dialogue", {
    kind: "combinationLock",
    prompt: "Unlock safe",
    mode: "digits",
    answer: "739",
  }),
  radialChoiceWheel: nativeManifestEntry("dialogue", {
    kind: "radialChoiceWheel",
    upLabel: "Inspect",
    rightLabel: "Push",
    variableId: "variable_contract",
  }),
  enterHeroName: nativeManifestEntry("dialogue", {
    kind: "enterHeroName",
    actorId: "actor_contract",
    maxLength: 8,
    showInitialName: true,
  }),
  displayTextSettings: nativeManifestEntry("dialogue", {
    kind: "displayTextSettings",
    format: "normal",
    position: "bottom",
    preventObscuringPlayer: true,
    allowEventMovementDuringWait: false,
  }),
} as const;
