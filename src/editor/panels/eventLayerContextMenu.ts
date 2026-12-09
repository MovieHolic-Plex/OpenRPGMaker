import { setStartMap, setStartPos } from "@/editor/actions";
import { editorState } from "@/editor/editorState";
import { deleteEditorEvent } from "@/editor/eventDeletion";
import { openEventAiPromptPopover } from "@/editor/eventAiQueue/eventAiQueueView";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { openEventEditorModal, openNewEventEditorModal } from "@/editor/panels/eventEditor/modal";
import { openTransferPlayerDialog } from "@/editor/panels/eventEditor/transferPlayerDialog";
import { openTestPlayModal } from "@/editor/panels/testPlayModal";
import {
  openMapContextMenu,
  type MapContextMenuItem,
  type MapContextMenuPoint,
} from "@/editor/panels/mapContextMenu";
import { eventAtPoint, eventBodyFitsMap, eventBodyRect } from "@/project/eventFootprintQuery";
import { findStructureKit } from "@/editor/structurePlacementActions";
import { rectsOverlap } from "@/project/footprint";
import { structurePlacementAt } from "@/project/structurePlacements";
import { normalizeActionCombatConfig } from "@/project/actionCombat";
import { normalizeEnemyRecord } from "@/project/databaseEnemyTroopRecordModel";
import { store } from "@/project/store";
import type { Command, EventPage, GameEvent, MapId } from "@/project/types";
import { genId } from "@/util/id";
import { toast } from "@/util/toast";

/** 끌어 옮기기(DragOperationHandler)와 같은 문장. 카탈로그 키라 문구를 바꾸면 번역도 같이 고친다. */
const OCCUPIED_EVENT_CELL_MESSAGE = "이미 다른 이벤트가 있는 칸입니다.";
const OUTSIDE_EVENT_BODY_MESSAGE = "이벤트 몸이 맵 밖으로 나갑니다.";

export type EventLayerContextMenuTarget = {
  readonly mapId: MapId;
  readonly x: number;
  readonly y: number;
};

type OpenEventLayerContextMenuRequest = EventLayerContextMenuTarget & {
  readonly point: MapContextMenuPoint;
};

let eventClipboard: GameEvent | null = null;

export function openEventLayerContextMenu(request: OpenEventLayerContextMenuRequest): void {
  const map = store.getCurrent().maps[request.mapId];
  if (!map) return;
  if (request.x < 0 || request.y < 0 || request.x >= map.width || request.y >= map.height) return;
  const mapName = `${map.name} (${request.x},${request.y})`;
  const { primary, more } = eventLayerContextMenuShownItems(request);
  const moreItem: MapContextMenuItem = {
    action: () => openMapContextMenu({ items: more, mapId: request.mapId, mapName, point: request.point }),
    icon: "more",
    id: "more",
    label: "더 보기...",
    separatorBefore: true,
    testId: "event-layer-more",
  };
  openMapContextMenu({
    items: more.length > 0 ? [...primary, moreItem] : primary,
    mapId: request.mapId,
    mapName,
    point: request.point,
  });
}

/** 그 칸에 새 이벤트를 놓는 항목 — 이미 이벤트가 있는 칸에서는 거절되므로 보이지 않는다(refuseOccupiedCell). */
const CREATES_ON_CELL: ReadonlySet<string> = new Set([
  "create-event",
  "create-action-enemy",
  "create-action-boss",
  "create-transfer-event",
  "vehicle-start",
]);

/**
 * 메뉴에 실제로 그리는 항목.
 * 2026-12-01 개편: 기존 「더 보기...」 뒤에 숨겨 두었던 장소 이동·잘라내기·시작 위치·테스트를
 * 모두 첫 메뉴에 바로 노출한다(빈 칸에서 2개만 뜨던 답답함 해소). 쓸 수 없는 항목(빈 칸의 복사·삭제 등)만 숨긴다.
 * 해당 칸에 배치된 기물이 있으면 맨 아래에 「기물 편집 — <이름>」도 함께 제공한다.
 */
export function eventLayerContextMenuShownItems(target: EventLayerContextMenuTarget): {
  readonly primary: readonly MapContextMenuItem[];
  readonly more: readonly MapContextMenuItem[];
} {
  const existing = eventAtTarget(target);
  const shown = eventLayerContextMenuItems(target).filter((item) => !item.disabled && !(existing && CREATES_ON_CELL.has(item.id)));
  const openItem: readonly MapContextMenuItem[] = existing ? [{
    action: () => {
      const current = eventAtTarget(target);
      if (current) openEventEditorModal(target.mapId, current.id);
    },
    icon: "event",
    id: "open-event",
    label: "이벤트 편집...",
    shortcut: "Enter",
    testId: "event-layer-open-event",
  }] : [];
  const objectItem = placementObjectMenuItem(target);
  const combined = [...openItem, ...shown, ...(objectItem ? [objectItem] : [])];
  // 첫 항목 앞에는 구분선을 두지 않고, 나머지 항목의 그룹 구분선(separatorBefore)은 그대로 살린다.
  const primary = combined.map((item, index) => (index === 0 && item.separatorBefore ? { ...item, separatorBefore: false } : item));
  return { primary, more: [] };
}

function placementObjectMenuItem(target: EventLayerContextMenuTarget): MapContextMenuItem | null {
  const project = store.getCurrent();
  const map = project.maps[target.mapId];
  if (!map) return null;
  const placement = structurePlacementAt(map, target.x, target.y);
  if (!placement) return null;
  const kit = findStructureKit(project.tilesets[map.tilesetId], placement.kitId);
  if (!kit) return null;
  const kitLabel = kit.name ?? placement.kitId;
  return {
    action: () => {
      void import("@/editor/panels/structureObjectEditorDialog").then(({ openStructureObjectEditor }) => {
        openStructureObjectEditor({
          tilesetId: map.tilesetId,
          kitId: kit.id,
          mapId: target.mapId,
          placementId: placement.id,
          clickedCell: { x: target.x, y: target.y },
        });
      });
    },
    icon: "database",
    id: "edit-placed-object",
    label: `기물 편집 — ${kitLabel}`,
    separatorBefore: true,
    testId: "event-layer-edit-object",
  };
}

export function eventLayerContextMenuItems(target: EventLayerContextMenuTarget): readonly MapContextMenuItem[] {
  const existing = eventAtTarget(target);
  const project = store.getCurrent();
  const map = project.maps[target.mapId];
  const showActionPlacement = !existing && Boolean(
    project.system.actionCombat?.enabled === true
    || project.system.genre === "action-rpg"
    || map?.actionCombat === true,
  );
  return [
    // 2026-09-28: 빈 칸의 AI 는 편집기를 열지 않는다. 칸 옆 한 줄 입력창 → 작업함에 맡기고 곧바로
    // 다음 칸으로 간다(eventAiQueue). 이벤트가 있는 칸은 기존대로 편집기의 명령 도크로 고친다.
    // 맨 위에 두는 이유: 여러 칸을 연달아 부탁하는 흐름에서 가장 자주 누르는 항목이다(단축키 A).
    ...(existing ? [] : [{
      action: () => openEventAiPromptPopover(target.mapId, target.x, target.y),
      icon: "spark",
      id: "event-ai-queue",
      label: "AI로 여기에 이벤트...",
      shortcut: "A",
      testId: "event-layer-event-ai-queue",
    } satisfies MapContextMenuItem]),
    {
      action: () => {
        if (refuseOccupiedCell(target)) return;
        openNewEventEditorModal(target.mapId, target.x, target.y);
      },
      icon: "event",
      id: "create-event",
      label: "이벤트 생성...",
      shortcut: "Enter",
      testId: "event-layer-create-event",
    },
    ...(showActionPlacement ? [
      {
        action: () => {
          if (refuseOccupiedCell(target)) return;
          createDirectActionEnemyAt(target, false);
        },
        icon: "event",
        id: "create-action-enemy",
        label: "액션 적 바로 배치",
        testId: "event-layer-create-action-enemy",
      } satisfies MapContextMenuItem,
      {
        action: () => {
          if (refuseOccupiedCell(target)) return;
          createDirectActionEnemyAt(target, true);
        },
        icon: "spark",
        id: "create-action-boss",
        label: "액션 보스 배치 (2페이즈·강인도)",
        testId: "event-layer-create-action-boss",
      } satisfies MapContextMenuItem,
    ] : []),
    // 이벤트가 있는 칸: 편집기를 AI 명령 도크를 **펼친 채로** 열어 그 페이지를 고친다.
    // 자동 실행은 하지 않는다 — 의도와 다른 초안에 호출을 쓰지 않기 위해서다.
    ...(existing ? [{
      // 라벨은 메뉴를 세울 때의 점유를 따르지만, **실행 시점에 다시 읽는다**. 메뉴가 떠 있는
      // 동안 배경 갱신(다른 세션·자동 배치)이 그 칸에 이벤트를 놓으면, 세울 때의 `existing`
      // 은 낡아서 새 이벤트를 만들어 버린다 — 이벤트가 둘로 늘고 사용자는 고치려던 것을
      // 놓친다. 클릭 시점의 진실로 분기한다.
      action: () => openEventAiAuthoring(target),
      icon: "spark",
      id: "event-ai-author",
      label: "이 이벤트를 AI 로 고치기...",
      testId: "event-layer-event-ai-author",
    } satisfies MapContextMenuItem] : []),
    {
      action: () => cutEventAt(target),
      disabled: existing === undefined,
      icon: "copy",
      id: "cut",
      label: "잘라내기",
      separatorBefore: true,
      shortcut: "Ctrl+X",
      testId: "event-layer-cut",
    },
    {
      action: () => copyEventAt(target),
      disabled: existing === undefined,
      icon: "copy",
      id: "copy",
      label: "복사",
      shortcut: "Ctrl+C",
      testId: "event-layer-copy",
    },
    {
      action: () => pasteEventAt(target),
      disabled: eventClipboard === null,
      icon: "paste",
      id: "paste",
      label: "붙여넣기",
      shortcut: "Ctrl+V",
      testId: "event-layer-paste",
    },
    {
      action: () => deleteEventAt(target),
      disabled: existing === undefined,
      icon: "trash",
      id: "delete",
      label: "삭제",
      shortcut: "Del",
      testId: "event-layer-delete",
    },
    {
      action: () => {
        if (refuseOccupiedCell(target)) return;
        createTransferEvent(target);
      },
      icon: "event",
      id: "create-transfer-event",
      label: "장소 이동 이벤트 생성...",
      separatorBefore: true,
      testId: "event-layer-create-transfer-event",
    },
    {
      action: () => setPlayerStartingPosition(target),
      icon: "map-start",
      id: "player-start",
      label: "주인공 시작 위치 설정",
      separatorBefore: true,
      testId: "event-layer-set-player-start",
    },
    {
      action: () => {
        if (refuseOccupiedCell(target)) return;
        createVehicleLocationEvent(target);
      },
      icon: "map-start",
      id: "vehicle-start",
      label: "탈것 시작 위치 설정...",
      testId: "event-layer-set-vehicle-start",
    },
    {
      action: () => void openTestPlayModal({ mapId: target.mapId, x: target.x, y: target.y }),
      icon: "map-start",
      id: "test-here",
      label: "여기서 테스트",
      separatorBefore: true,
      testId: "event-layer-test-here",
    },
    // 2026-09-03 까지 전문가 클래식 툴바의 「이벤트 테스트」 버튼(선택 이벤트를 즉시 실행)이었다.
    // 그 행을 걷으면서 이 동작의 집은 이벤트를 우클릭한 자리가 됐다 — 이벤트 편집기 안의 「테스트」
    // 버튼과 같은 창(kind: selected-event)을 연다.
    {
      action: () => testEventAt(target),
      disabled: existing === undefined,
      icon: "play",
      id: "test-event",
      label: "이 이벤트 테스트",
      testId: "event-layer-test-event",
    },
  ];
}

function testEventAt(target: EventLayerContextMenuTarget): void {
  const event = eventAtTarget(target);
  if (!event || typeof window === "undefined") return;
  window.dispatchEvent(new CustomEvent("oprn:test-play-window", {
    detail: { kind: "selected-event", mapId: target.mapId, eventId: event.id },
  }));
}

/**
 * 우클릭 자리에 이벤트가 있으면 그 이벤트를 AI 로 고치고, 없으면 새로 만든다.
 * 둘 다 편집기의 AI 명령 도크를 펼친 채로 연다 — 사용자가 문장을 적는 것으로 시작한다.
 *
 * 점유는 **호출 시점에** 다시 읽는다(메뉴를 세운 시점이 아니라). 그 사이 배경 갱신이 그 칸을
 * 채웠다면, 낡은 판정은 이벤트를 하나 더 만들고 사용자가 고치려던 이벤트를 놓치게 한다.
 */
function openEventAiAuthoring(target: EventLayerContextMenuTarget): void {
  const current = eventAtTarget(target);
  if (current) {
    openEventEditorModal(target.mapId, current.id, { aiDock: true });
    return;
  }
  openNewEventEditorModal(target.mapId, target.x, target.y, undefined, { aiDock: true });
}

export function clearEventLayerClipboard(): void {
  eventClipboard = null;
}

function cutEventAt(target: EventLayerContextMenuTarget): void {
  if (!copyEventAt(target)) return;
  deleteEventAt(target);
}

export function copyEventAt(target: EventLayerContextMenuTarget): boolean {
  const event = eventAtTarget(target);
  if (!event) return false;
  eventClipboard = structuredClone(event);
  return true;
}

export function pasteEventAt(target: EventLayerContextMenuTarget): void {
  if (!eventClipboard) return;
  const map = store.getCurrent().maps[target.mapId];
  if (!map || !inBounds(target, map)) return;
  const event = cloneEventForPaste(eventClipboard, target);
  // 앵커만 맵 안이어도 2칸 이상 이벤트의 머리·옆 칸은 맵 밖일 수 있다. 끌어 옮기기와 같은 식.
  if (!eventBodyFitsMap(event, map.width, map.height)) {
    toast(OUTSIDE_EVENT_BODY_MESSAGE, "error");
    return;
  }
  // 앵커만 보면 2칸 이상 이벤트의 머리·옆 칸 위에 복제본이 숨는다. 클릭은 먼저 깔린
  // 이벤트를 집으므로 붙여넣은 쪽은 화면에 없는 것처럼 보인다. 끌어 옮기기와 같이 거절한다.
  if (placementOverlapsExisting(target, event)) {
    toast(OCCUPIED_EVENT_CELL_MESSAGE, "error");
    return;
  }
  recordProjectSnapshot();
  store.update((project) => {
    project.maps[target.mapId]?.events.push(event);
  });
  editorState.set({ selectedEventId: event.id, selectedEventPageId: latestPageId(event) });
}

function refuseOccupiedCell(target: EventLayerContextMenuTarget): boolean {
  const map = store.getCurrent().maps[target.mapId];
  if (!map || !eventAtPoint(map, target.x, target.y)) return false;
  toast(OCCUPIED_EVENT_CELL_MESSAGE, "error");
  return true;
}

function placementOverlapsExisting(target: EventLayerContextMenuTarget, incoming: GameEvent): boolean {
  const map = store.getCurrent().maps[target.mapId];
  if (!map) return false;
  const body = eventBodyRect(incoming);
  // 초안이 있어도 화면의 몸 사각은 라이브 이벤트에 있다. 맵 전체를 복제하지 않는다.
  return map.events.some((existing) => rectsOverlap(eventBodyRect(existing), body));
}

function deleteEventAt(target: EventLayerContextMenuTarget): void {
  const event = eventAtTarget(target);
  if (!event) return;
  // deleteEditorEvent 가 삭제 직전 맵 스냅샷을 한 칸 남긴다. 여기서 프로젝트
  // 스냅샷을 한 번 더 쌓으면 종류가 달라 합쳐지지 않고, 이벤트를 되돌린 뒤에도
  // 「편집」 빈 단계가 남아 그 다음 되돌리기를 삼킨다. 잘라내기도 이 경로다.
  deleteEditorEvent(target.mapId, event.id);
}

function createTransferEvent(target: EventLayerContextMenuTarget): void {
  openNewEventEditorModal(target.mapId, target.x, target.y, (eventId) => {
    const command: Command = {
      kind: "transfer",
      mapId: target.mapId,
      x: target.x,
      y: target.y,
      direction: "retain",
      fade: "black",
    };
    store.update((project) => {
      const event = project.maps[target.mapId]?.events.find((item) => item.id === eventId);
      const page = event?.pages?.[event.pages.length - 1];
      if (!event || !page) return;
      event.trigger = { kind: "playerTouch" };
      page.name = "장소 이동";
      page.trigger = { kind: "playerTouch" };
      page.commands = [command];
    });
    // Open the transfer player picker dialog immediately so the user can choose
    // the destination map/position right away.
    openTransferPlayerDialog({
      command,
      onApply: (updated) => {
        store.update((project) => {
          const event = project.maps[target.mapId]?.events.find((item) => item.id === eventId);
          const page = event?.pages?.[event.pages.length - 1];
          if (!event || !page) return;
          page.commands = [updated];
        });
      },
    });
  });
}

function createVehicleLocationEvent(target: EventLayerContextMenuTarget): void {
  openNewEventEditorModal(target.mapId, target.x, target.y, (eventId) => {
    store.update((project) => {
      const event = project.maps[target.mapId]?.events.find((item) => item.id === eventId);
      const page = event?.pages?.[event.pages.length - 1];
      if (!event || !page) return;
      page.name = "탈것 시작 위치";
      page.commands = [{
        kind: "m2Command",
        commandId: "m2-039-set-vehicle-location",
        fields: {
          target: "boat",
          mapId: target.mapId,
          x: target.x,
          y: target.y,
        },
      }];
    });
  });
}

function setPlayerStartingPosition(target: EventLayerContextMenuTarget): void {
  recordProjectSnapshot();
  setStartMap(target.mapId);
  setStartPos(target.x, target.y);
}

function createDirectActionEnemyAt(target: EventLayerContextMenuTarget, isBoss: boolean): void {
  recordProjectSnapshot();
  let createdEventId = "";
  let label = "";
  store.update((draft) => {
    const map = draft.maps[target.mapId];
    if (!map || !inBounds(target, map)) return;
    map.actionCombat = true;
    draft.system.actionCombat = normalizeActionCombatConfig({
      ...(draft.system.actionCombat ?? {}),
      enabled: true,
      hud: { stamina: true, ...(draft.system.actionCombat?.hud ?? {}) },
    });

    const targetEnemyId = isBoss ? "enemy_action_ruin_boss" : "enemy_action_sentry";
    let enemy = draft.database.enemies.find((entry) => entry.id === targetEnemyId);
    if (!enemy) {
      enemy = normalizeEnemyRecord({
        id: targetEnemyId,
        name: isBoss ? "고대 유적 거신" : "유적 파수병",
        stats: isBoss
          ? { maxHp: 220, maxMp: 30, attack: 22, defense: 6, mind: 14, agility: 12 }
          : { maxHp: 48, maxMp: 0, attack: 14, defense: 4, mind: 6, agility: 10 },
        rewards: isBoss
          ? { exp: 120, gold: 80, dropRatePercent: 0 }
          : { exp: 18, gold: 12, dropRatePercent: 0 },
        actionProfile: isBoss
          ? {
              boss: true,
              bossTitle: "고대 유적의 수호자",
              maxPoise: 90,
              phaseThresholds: [60],
              knockbackResist: 1,
              aggroRange: 9,
              moveIntervalMs: 420,
              attack: { kind: "melee", shape: "arc", windupMs: 560, recoverMs: 450, damage: 18, range: 1, cooldownMs: 1100 },
              extraAttacks: [
                { kind: "melee", shape: "circle", windupMs: 720, recoverMs: 520, damage: 22, range: 2, cooldownMs: 1500, hpBelowPercent: 60 },
                { kind: "projectile", windupMs: 480, recoverMs: 380, damage: 15, range: 7, cooldownMs: 1200, projectileSpeedTilesPerSec: 7 },
              ],
            }
          : {
              aggroRange: 7,
              moveIntervalMs: 460,
              attack: { kind: "melee", shape: "arc", windupMs: 520, recoverMs: 440, damage: 12, range: 1, cooldownMs: 1250 },
            },
      });
      draft.database.enemies.push(enemy);
    }

    const evId = genId(isBoss ? "ev_boss" : "ev_foe");
    const combatPage: EventPage = {
      id: genId("page"),
      name: isBoss ? "보스 교전" : "액션 적 교전",
      conditions: [],
      graphic: {
        sprite: { type: "bundled", id: "tex_easyrpg_charset_monster1" },
        direction: "down",
        pattern: 1,
        ...(isBoss ? { scale: 1.35, scaleMode: "manual" } : {}),
      },
      ...(isBoss ? { footprint: { width: 2, height: 2 }, passRows: 1 } : {}),
      trigger: { kind: "action" },
      priority: "same",
      actionEnemy: {
        enemyId: enemy.id,
        ...(isBoss ? { boss: true } : {}),
        onDefeatSelfSwitch: "A",
      },
      movement: { type: "approach", speed: isBoss ? 3 : 4, frequency: 5, sightRange: isBoss ? 9 : 7 },
      commands: [],
    };
    const defeatedPage: EventPage = {
      id: genId("page"),
      name: "처치됨",
      conditions: [{ kind: "selfSwitch", key: "A", value: true }],
      graphic: { transparent: true },
      trigger: { kind: "action" },
      priority: "below",
      overlapForbidden: false,
      movement: { type: "fixed", speed: 3, frequency: 3 },
      commands: [],
    };
    map.events.push({
      id: evId,
      name: enemy.name,
      x: target.x,
      y: target.y,
      trigger: { kind: "action" },
      commands: [],
      pages: [combatPage, defeatedPage],
    });
    createdEventId = evId;
    label = enemy.name;
  });
  if (createdEventId) {
    editorState.set({ selectedEventId: createdEventId, selectedEventPageId: null });
    toast(`${label} 배치 완료 (실시간 액션 전투 옵트인)`, "ok");
  }
}

function eventAtTarget(target: EventLayerContextMenuTarget): GameEvent | undefined {
  const map = store.getCurrent().maps[target.mapId];
  return map ? eventAtPoint(map, target.x, target.y) : undefined;
}

function cloneEventForPaste(source: GameEvent, target: EventLayerContextMenuTarget): GameEvent {
  const event = structuredClone(source);
  event.id = genId("ev");
  event.x = target.x;
  event.y = target.y;
  event.pages = event.pages?.map(clonePageForPaste);
  delete event.draft;
  return event;
}

function clonePageForPaste(page: EventPage): EventPage {
  return { ...page, id: genId("page") };
}

function latestPageId(event: GameEvent): string | null {
  const pages = event.pages ?? [];
  return pages[pages.length - 1]?.id ?? null;
}

function inBounds(target: EventLayerContextMenuTarget, map: { readonly width: number; readonly height: number }): boolean {
  return target.x >= 0 && target.y >= 0 && target.x < map.width && target.y < map.height;
}
