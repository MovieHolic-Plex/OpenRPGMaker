// project/lint/scenePolishLint.ts
// 장면 다듬기 검사 — 세 데모(「첫사랑」·Fallen Star·Astra Horizon)를 사람이 손으로 고친 결함 중 기계로 잡히는 것.
// 규칙과 이유의 정본은 assistant-skills/game-scene-polish/SKILL.md (조수는 read_assistant_skill 로 읽는다).
// 순수 함수. 전부 warning — 커밋을 막지 않는다. run_lint 는 전체를, 쓰기 도구는 «이번 변경이 새로 만든» 것만 받는다(newScenePolishIssues).
//
//  - scene-transfer-off-door       문형 이동 이벤트가 문·계단 그림 칸도, 맵 가장자리도, 자기 그림도 아니다(건물 정면 앞 보도 칸 포함)
//  - scene-transfer-pair           착지 칸이 돌아오는 문 앞(체비쇼프 1칸 안)이 아니다 / 착지 방향이 문을 향한다
//  - scene-transfer-facing         transfer 에 도착 방향이 없다
//  - scene-stair-direction         내려가는 계단 그림이 위층으로(또는 반대로) 이어진다
//  - scene-npc-vanish              NPC 가 출구까지 걷지 않고 제자리에서 사라진다(Erase Event·투명 «떠남» 페이지·경로 속 불투명도 0·단계 변수를 바꿔 보이던 페이지가 빈 페이지로).
//                                  장면이 붙잡아 둔 열차(정류장 departSwitch)의 몸 칸으로 들어가 사라지는 것은 출구로 본다
//  - scene-npc-vanish-short        출구 «한 칸 앞»에서 사라진다(문 칸 위까지 걸어 들어가지 않는다) → exitVia
//  - scene-dialogue-position-mixed 대사 위치(top·center·bottom·auto)가 한 게임 안에서 섞였다
//  - scene-dialogue-position-jump  이어지는 두 대사(사이에 창을 닫는 명령 없이)가 서로 다른 자리를 못박아 창이 위↔아래로 뛴다
//  - scene-dialogue-context-mixed  sign·system·letter 밖의 특수 대화창 모양을 둘 이상 섞거나 말풍선을 쓴다
//  - scene-map-no-bgm              이야기가 들르는 맵에 BGM 이 없다(명시 «없음» 은 의도로 본다)
//  - scene-moving-vehicle          움직이는 교통(map.transit)·움직이는 탈것 이벤트
//  - scene-actors-stacked          한 페이지가 두 인물을 같은 칸에 세운다
//  - scene-hang-on-floor           벽 걸이(액자·별자리표·시계…) 키트가 바닥 칸에 서 있다
//  - scene-speaker-absent / scene-talk-far / scene-talk-facing  인물 연출 — sceneStagingLint.ts
//  - stair-entrance-blocked / stair-misfacing / stair-trigger-off  계단 입구 계약 — stairEntranceLint.ts
//  - scene-ceiling-tile            천장 구역(방 밖·벽면도 벽 윗면도 아닌 칸)에 천장이 아닌 칸이 있다 — 바닥·소품이 얹혔거나, 방 밖에 고립 통행 바닥이 깔렸다
//  - scene-arrival-faces-exit      도착 방향이 막 지나온 문·계단(또는 다른 이동 칸)을 본다 — 들어서면 문을 등진다
//  - scene-speaker-faces-away      대사 줄의 화자가 곁(3칸 안)의 대화 상대 누구도 보지 않는다(걸어 온 쪽·벽·카메라를 본다)
//  - scene-bust-faces-away        원래 시선을 아는 흉상·전신(현대 연애 → 그림)에 flipHorizontally 를 줘서 대화 상대가 아니라 화면 바깥을 본다
//  - scene-text-during-picture-fade 거의 불투명하게 번지는(waitForPicture:false) 그림이 다 보이기 전에 대사가 뜬다 — 지도와 그림이 반투명으로 겹친다
//  - scene-seated-standing / scene-seated-off-chair  의자 칸의 선 그림 / 의자 아닌 칸의 앉은 그림 — seatedPoseLint.ts
//  - scene-seated-cannot-stand     의자·소품 칸(나가는 방향이 막힌 칸)에 앉힌 인물의 첫걸음이 통과 없이 그 칸을 나가려 한다 — 엔진이 첫걸음부터 막아 건너뛰기 경로가 통째로 사라지고 인물이 제자리에서 사라진다
//  - scene-tint-clears-fade        화면을 검게 덮은(fadeOut) 뒤 fadeIn 전에 「Tint Screen」 으로 색조를 바꾼다 — 페이드도 같은 색조 칸이라 검은 덮개가 걷혀 다음 장면 전에 화면이 드러난다
//  - scene-actor-head-under-upper  인물이 걸어가 선 칸 바로 위에 «항상 위» 위층 소품(★, 계산대 위 물건 등)이 있다 — 소품이 머리를 덮은 채 대화한다
//  - scene-bust-side-switch        한 장면(페이지, 장소 이동·fadeOut 사이) 안에서 같은 인물 흉상이 왼쪽·오른쪽을 오간다
//  - scene-exit-blocked            exitVia 가 출발하는 순간 서 있는 인물(주인공 포함)에 막혀 문까지 길이 없다 — 런타임은 제자리에서 사라졌다 다시 보인다
//  - scene-route-through-actor     장면 경로가 그 자리에 서 있는(움직이지 않는) 다른 인물의 칸을 지나간다 — 엔진이 그 걸음을 건너뛰어 엉뚱한 칸에서 멈춘다
//  - scene-actor-under-furniture   보이는 인물을 «위층(upper)» 가구 칸(의자 등받이·탁자처럼 인물보다 앞에 그려지는 막힌 칸)에 세운다 — 가구가 얼굴을 덮는다(위를 보고 앉힌 인물은 예외)
//  - scene-route-interrupted       기다리지 않는 긴 경로(퇴장 등)가 도는 인물에게 같은 장면이 다시 이동·돌기를 시킨다 — 뒤 명령이 앞 경로를 갈아 끼워 인물이 길 한가운데 멈춘다
//  - scene-vnlook-overrides-dialogue-style  system.dialogueStyle 이 명시됐는데 meta.oprnVnLook 이 다른 프리셋으로 덮어쓰고 있다
//  - scene-changeface-shadowed-resource     changeFace 에 appearanceId 와 비표정 resourceId 가 함께 있어 appearanceId 가 resourceId 를 가린다
//  - scene-river-diagonal-seam              물(강·호수) 타일이 직교 연결 없이 대각선으로만 맞닿아 계단 이음새가 생긴다
//  - scene-ending-duplicate-epilogue        맵 이벤트가 이미 showPicture+대사로 에필로그를 연출하고 triggerEnding 을 부르는데 endings[].epilogue 도 비어 있지 않아 이중 재생된다
//  - scene-event-name-dev-note              조사(action) 이벤트의 event.name 에 개발 메모(—·TODO·긴 id)가 남아 하단 «Z 조사 · …» 안내가 잘리거나 그대로 노출된다
//  - scene-action-on-empty-air              그림 없는 기물 조사(action) 이벤트가 아무 위층 기물도 없는 빈 통행 바닥(허공) 위에 놓여 있다 — 실물 기물 키트를 스탬프하고 막힌 기물 타일 위에 배치
//  - scene-portrait-mode-mixed              흉상(bust)·전신(full) 게임에 48×48 네모 얼굴(face)이 섞였거나, 필드에서 흉상이 있는 화자가 전투 이벤트(battleEventPages)에서 무초상으로 말한다

import { nestedCommandLists } from "../authoredCommandIndex";
import type { Command, Dir, EventPage, GameEvent, GameMap, MoveCommand, Project, TilesetDef } from "../types";
import { canMove, isPassable } from "../collision";
import { starSortsWithRowOnMap } from "../starPropDepth";
import { resolveMapCameraZoom } from "../cameraZoom";
import { passageMarkForTile } from "../tilesetPassage";
import { createTransitSim, transitPose, transitRectCells } from "../mapTransit";
import handInteriorSpec from "@/assets/handInteriorSpec.json" with { type: "json" };
import { sharedPortraitNativeGaze } from "@/assets/sharedPortraitAssets";
import { DEFAULT_DIALOGUE_STYLE_ID } from "../dialogueStyles";
import { isAppearanceExpressionResource } from "../characterAppearances";
import { isCombinedTownCompatibleTileset } from "../tilesetHarness/combinedTown";
import { isWaterChipsetTile } from "../defaults/chipsetMapping";
import { isLakeAutotileTile } from "../defaults/lakeAutotile";
import type { LintIssue } from "./projectLint";
import { listGallerySlots } from "../vnExtras";
import { usesRelationshipMenu } from "../relationshipMenu";
import { checkSceneStaging } from "./sceneStagingLint";
import { checkSeatedPose } from "./seatedPoseLint";
import { checkStairEntrances } from "./stairEntranceLint";
import { cellIs, doorCacheKey, LAYERS, type TileMetaLike } from "../staging/doorCells";

type Cell = { x: number; y: number };

const VEHICLE_WORDS = /자동차|승용차|택시|버스|트럭|오토바이|스쿠터|자전거|전차|열차|기차|\bcar\b|taxi|\bbus\b|truck|motorbike|motorcycle|scooter|bicycle|\bbike\b|train|tram/iu;
/** 문형 이동 페이지에 같이 있어도 되는 명령(소리·기다림·화면 효과·스위치). 대사·선택지가 있으면 이야기 장면 전환이다. */
const DOOR_PAGE_EXTRA: ReadonlySet<Command["kind"]> = new Set(["transfer", "playAudio", "stopAudio", "wait", "m2Command", "setSwitch", "setSelfSwitch", "setVariable"]);
const SPECIAL_CONTEXT_OK: ReadonlySet<string> = new Set(["sign", "system", "letter"]);

// ---------------------------------------------------------------------------- 공용

function* walk(commands: readonly Command[] | undefined): Generator<Command> {
  for (const command of commands ?? []) {
    if (!command || typeof command !== "object") continue;
    yield command;
    for (const branch of nestedCommandLists(command)) yield* walk(branch);
  }
}

function pagesOf(event: GameEvent): readonly EventPage[] {
  return event.pages ?? [];
}

function visibleGraphic(page: EventPage | undefined): boolean {
  const g = page?.graphic;
  if (!g || g.transparent) return false;
  return Boolean(g.sprite || g.appearanceId);
}

function onEdge(map: GameMap, x: number, y: number): boolean {
  return x <= 0 || y <= 0 || x >= map.width - 1 || y >= map.height - 1;
}

/**
 * 가장자리 출구: 맨 끝 칸이거나, 끝에서 2칸 안이고 끝까지 걸을 수 있는 칸이 곧게 이어진다
 * (필드 길 출구는 보통 끝에서 한두 칸 안쪽에 둔다 — Astra 숲·초원). 작은 실내의 벽 앞 칸은 아니다.
 */
function isEdgeExit(project: Project, map: GameMap, x: number, y: number): boolean {
  if (onEdge(map, x, y)) return true;
  for (const d of Object.values(STEP)) {
    let cx = x, cy = y;
    for (let i = 0; i < 2; i++) {
      cx += d.x; cy += d.y;
      if (cx < 0 || cy < 0 || cx >= map.width || cy >= map.height || !isPassable(project, map, cx, cy)) break;
      if (onEdge(map, cx, cy)) return true;
    }
  }
  return false;
}

function chebyshev(a: Cell, b: Cell): number {
  return Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
}

const STEP: Record<Dir, Cell> = { up: { x: 0, y: -1 }, down: { x: 0, y: 1 }, left: { x: -1, y: 0 }, right: { x: 1, y: 0 } };

function dirFromTo(from: Cell, to: Cell): Dir | null {
  const dx = to.x - from.x, dy = to.y - from.y;
  if (Math.abs(dx) + Math.abs(dy) !== 1) return null;
  return dx === 1 ? "right" : dx === -1 ? "left" : dy === 1 ? "down" : "up";
}

function m2Title(command: Command): string {
  if (command.kind !== "m2Command") return "";
  const id = command.commandId;
  if (id === "m2-086-erase-event") return "Erase Event";
  if (id === "m2-040-set-event-location") return "Set Event Location";
  if (id === "m2-058-wait-for-all-movement") return "Wait for All Movement";
  if (id === "m2-225-sprite-look") return "Sprite Look";
  return typeof (command as { title?: unknown }).title === "string" ? String((command as { title?: unknown }).title) : "";
}

function fieldStr(command: Command, key: string): string {
  if (command.kind !== "m2Command") return "";
  const v = (command.fields as Record<string, unknown> | undefined)?.[key];
  return typeof v === "string" ? v.trim() : typeof v === "number" ? String(v) : "";
}

function fieldNum(command: Command, key: string): number | null {
  if (command.kind !== "m2Command") return null;
  const v = Number((command.fields as Record<string, unknown> | undefined)?.[key]);
  return Number.isFinite(v) ? v : null;
}

// ---------------------------------------------------------------------------- 이동(transfer)

interface Gate {
  readonly map: GameMap;
  readonly event: GameEvent;
  readonly page: EventPage;
  readonly transfer: Extract<Command, { kind: "transfer" }>;
  /** 플레이어가 걸어 들어가 발동하는 문형(밟기·조사 + 이동만). 이야기 장면 전환은 false. */
  readonly doorLike: boolean;
}

function collectGates(project: Project): Gate[] {
  const gates: Gate[] = [];
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      for (const page of pagesOf(event)) {
        const top = page.commands ?? [];
        const transfer = top.find((c): c is Extract<Command, { kind: "transfer" }> => c?.kind === "transfer");
        if (!transfer) continue;
        const trig = page.trigger?.kind;
        const doorLike = (trig === "playerTouch" || trig === "eventTouch" || trig === "action")
          && top.every((c) => DOOR_PAGE_EXTRA.has(c.kind));
        gates.push({ map, event, page, transfer, doorLike });
      }
    }
  }
  return gates;
}

function mapFloor(map: GameMap | undefined): number | null {
  const name = `${map?.name ?? ""} ${map?.id ?? ""}`;
  if (/옥상|rooftop|\broof\b/iu.test(name)) return 1000;
  const under = name.match(/지하\s*(\d+)?|\bB(\d)\b|basement/iu);
  if (under) return -Number(under[1] ?? under[2] ?? 1);
  const floor = name.match(/(\d+)\s*(?:층|F\b|f\b)/u);
  return floor ? Number(floor[1]) : null;
}

function checkTransfers(project: Project, issues: LintIssue[], gates: readonly Gate[]): void {
  const seenFacing = new Set<string>();
  for (const gate of gates) {
    const { map, event, transfer } = gate;
    const where = `${map.id} ${event.id}(${event.x},${event.y})`;
    if (!transfer.direction && !seenFacing.has(`${map.id}|${event.id}`)) {
      seenFacing.add(`${map.id}|${event.id}`);
      issues.push({
        severity: "warning", code: "scene-transfer-facing", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
        message: `이동 ${where} → ${transfer.mapId}(${transfer.x},${transfer.y}) 에 도착 방향이 없다 — 문을 등지는 쪽을 direction 으로 준다(문이 착지 칸 위면 "down", 아래면 "up").`,
      });
    }
    if (!gate.doorLike) continue;

    // 1) 트리거 자리: 문·계단 그림 칸, 맵 가장자리, 자기 그림이 있는 문 이벤트.
    const onDoor = cellIs(project, map, event.x, event.y, "door");
    const ownArt = visibleGraphic(gate.page);
    const near = onDoor || ownArt || onEdge(map, event.x, event.y) ? undefined : (Object.values(STEP) as Cell[])
      .map((d) => ({ x: event.x + d.x, y: event.y + d.y }))
      .find((c) => cellIs(project, map, c.x, c.y, "door"));
    if (near) {
      // 문 그림이 바로 옆인데 트리거가 바닥 칸이다 — 가장자리 근처여도 «문 앞 보도에서 들어감» 이다.
      issues.push({
        severity: "warning", code: "scene-transfer-off-door", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
        message: `이동 ${where} 가 문 그림 칸 옆(${near.x},${near.y})의 바닥에서 발동한다 — 건물 앞 보도·문 앞 칸을 밟자마자 들어가 보인다. 트리거를 문 칸 (${near.x},${near.y}) 으로 옮기고(막힌 칸이면 priority:"same" 부딪힘 발동), 바깥 착지는 그 문 바로 앞 칸으로.`,
      });
    } else if (!onDoor && !ownArt && !isEdgeExit(project, map, event.x, event.y)) {
      issues.push({
        severity: "warning", code: "scene-transfer-off-door", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
        message: `이동 ${where} 가 문·계단·엘리베이터 그림도 맵 가장자리도 아닌 맨바닥에 있다 — 문 그림(place_door)이나 계단을 그 칸에 두거나, 출구를 가장자리 길 끝으로 옮긴다.`,
      });
    }

    // 2) 계단 방향.
    const target = project.maps[transfer.mapId];
    const from = mapFloor(map), to = mapFloor(target);
    if (from !== null && to !== null && from !== to) {
      const goingUp = to > from;
      const wrong = goingUp ? cellIs(project, map, event.x, event.y, "down") && !cellIs(project, map, event.x, event.y, "up")
        : cellIs(project, map, event.x, event.y, "up") && !cellIs(project, map, event.x, event.y, "down");
      if (wrong) {
        issues.push({
          severity: "warning", code: "scene-stair-direction", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
          message: `계단 ${where} 의 그림은 ${goingUp ? "내려가는" : "올라가는"} 계단인데 ${target?.name ?? transfer.mapId}(${goingUp ? "위층" : "아래층"})로 이어진다 — 칸 이름표를 읽고 ${goingUp ? "올라가는" : "내려가는"} 계단 그림으로 바꾼다.`,
        });
      }
    }

    // 3) 왕복 짝: 착지 칸이 돌아오는 문 앞인가, 문을 등지는가.
    if (!target) continue;
    const returns = gates.filter((g) => g.doorLike && g.map.id === target.id && g.transfer.mapId === map.id);
    if (returns.length === 0) continue;
    const landing = { x: transfer.x, y: transfer.y };
    const nearest = returns.reduce((best, g) => (chebyshev(g.event, landing) < chebyshev(best.event, landing) ? g : best));
    const d = chebyshev(nearest.event, landing);
    if (d > 1) {
      issues.push({
        severity: "warning", code: "scene-transfer-pair", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
        message: `이동 ${where} 의 착지 ${target.id}(${landing.x},${landing.y}) 가 돌아오는 문 ${nearest.event.id}(${nearest.event.x},${nearest.event.y}) 에서 ${d}칸 떨어져 있다 — 착지는 그 문 바로 앞 칸이어야 한다(create_transfer_pair 로 짝을 다시 짓거나 좌표를 고친다).`,
      });
    } else if (transfer.direction) {
      const away = dirFromTo(nearest.event, landing);
      if (away && transfer.direction !== away) {
        issues.push({
          severity: "warning", code: "scene-transfer-pair", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
          message: `이동 ${where} 의 도착 방향 "${transfer.direction}" 이 문을 등지지 않는다 — 돌아오는 문 (${nearest.event.x},${nearest.event.y}) 에서 착지 칸으로 향하는 "${away}" 로 바꾼다.`,
        });
      }
    }
  }
}

// ---------------------------------------------------------------------------- NPC 퇴장

function simulateRoute(start: Cell, moves: readonly MoveCommand[] | undefined, map: GameMap, doorOf?: (m: Extract<MoveCommand, { kind: "exitVia" | "enterVia" }>, from: Cell) => Cell | null): { end: Cell; fades: boolean; viaDoor: boolean } {
  let cur = { ...start };
  let fades = false;
  let viaDoor = false;
  // 여러 번에 나눠 옅어지는 퇴장(-85 ×3)도 사라짐이다 — 누적으로 본다.
  let fade = 0;
  for (const m of moves ?? []) {
    if (!m || typeof m !== "object") continue;
    // 문으로 나가기: 문 칸 위로 걸어 들어가 사라진다 — 문을 못 찾으면(런타임도 제자리에서 사라진다) 제자리.
    if (m.kind === "exitVia") { const door = doorOf?.(m, cur); if (door) { cur = door; viaDoor = true; } fades = true; continue; }
    if (m.kind === "enterVia") { const door = doorOf?.(m, cur); if (door) cur = door; fades = false; viaDoor = false; continue; }
    if (m.kind === "move") cur = { x: cur.x + STEP[m.dir].x, y: cur.y + STEP[m.dir].y };
    else if (m.kind === "moveDiagonal") cur = { x: cur.x + (m.horizontal === "left" ? -1 : 1), y: cur.y + (m.vertical === "up" ? -1 : 1) };
    else if (m.kind === "jump") cur = { x: cur.x + (m.dx || 0), y: cur.y + (m.dy || 0) };
    else if (m.kind === "changeOpacity") { fade = Math.min(0, fade + m.delta); if (fade <= -200) fades = true; }
    else if (m.kind === "npcTransfer") return { end: cur, fades: true, viaDoor: false };
  }
  cur = { x: Math.max(0, Math.min(map.width - 1, cur.x)), y: Math.max(0, Math.min(map.height - 1, cur.y)) };
  return { end: cur, fades, viaDoor };
}

function exitCells(project: Project, map: GameMap, gates: readonly Gate[]): (c: Cell) => boolean {
  const mapGates = gates.filter((g) => g.map.id === map.id).map((g) => ({ x: g.event.x, y: g.event.y }));
  return (c) => isEdgeExit(project, map, c.x, c.y)
    || mapGates.some((g) => chebyshev(g, c) <= 1)
    || [c, ...Object.values(STEP).map((d) => ({ x: c.x + d.x, y: c.y + d.y }))].some((n) => cellIs(project, map, n.x, n.y, "door"));
}

/** 사라져도 되는 «바로 그» 칸: 이동(문) 이벤트 칸·문 그림 칸·맵 끝 칸. exitCells 는 그 한 칸 앞까지 받아 준다. */
function exitCellsStrict(project: Project, map: GameMap, gates: readonly Gate[]): (c: Cell) => boolean {
  const mapGates = gates.filter((g) => g.map.id === map.id).map((g) => ({ x: g.event.x, y: g.event.y }));
  return (c) => onEdge(map, c.x, c.y) || mapGates.some((g) => g.x === c.x && g.y === c.y) || cellIs(project, map, c.x, c.y, "door");
}

/** exitVia·enterVia 의 문 칸(런타임 playSceneDoorway 와 같은 규칙: target 이벤트 → x,y → 가장 가까운 이동 이벤트). */
function doorCellFinder(map: GameMap, gates: readonly Gate[]): (m: Extract<MoveCommand, { kind: "exitVia" | "enterVia" }>, from: Cell) => Cell | null {
  const mapGates = gates.filter((g) => g.map.id === map.id).map((g) => g.event);
  return (m, from) => {
    const id = m.target?.trim();
    if (id) { const e = (map.events ?? []).find((ev) => ev.id === id); return e ? { x: e.x, y: e.y } : null; }
    if (typeof m.x === "number" && typeof m.y === "number") return { x: m.x, y: m.y };
    if (mapGates.length === 0) return null;
    const best = mapGates.reduce((a, b) => (chebyshev(b, from) < chebyshev(a, from) ? b : a));
    return { x: best.x, y: best.y };
  };
}

/** 이 이벤트를 가리키는 moveEvent 인가(""=자기 자신은 호스트 이벤트일 때). */
function routeTarget(command: Command, host: GameEvent | undefined): string | null {
  if (command.kind !== "moveEvent") return null;
  const id = command.eventId?.trim?.() ?? "";
  if (id === "@player") return null;
  return id === "" ? host?.id ?? null : id;
}

/**
 * 스위치를 켜면 사라지는 인물(스위치 id → 이벤트 id). 두 꼴:
 *  ① 첫 페이지가 보이고, 뒤 페이지 중 그 스위치 조건의 투명 «떠남» 페이지가 있다(strict 면 명령 없는 페이지만).
 *  ② 보이는 페이지 모두가 «스위치 S 꺼짐» 조건 — S 를 켜면 맞는 페이지가 없어 사라진다.
 */
function switchesThatHide(map: GameMap, strict: boolean): Map<string, GameEvent[]> {
  const out = new Map<string, GameEvent[]>();
  const add = (id: string, npc: GameEvent): void => { const list = out.get(id) ?? []; if (!list.includes(npc)) list.push(npc); out.set(id, list); };
  for (const npc of map.events ?? []) {
    const pages = pagesOf(npc);
    if (!visibleGraphic(pages[0])) continue;
    for (const p of pages.slice(1)) {
      if (visibleGraphic(p) || (strict && (p.commands ?? []).length > 0)) continue;
      for (const c of p.conditions ?? []) if (c.kind === "switch" && (c as { value?: boolean }).value !== false) add(c.switchId, npc);
    }
    const shown = pages.filter((p) => visibleGraphic(p));
    const offSwitches = (p: EventPage): string[] => (p.conditions ?? []).filter((c) => c.kind === "switch" && (c as { value?: boolean }).value === false).map((c) => (c as { switchId: string }).switchId);
    for (const id of offSwitches(shown[0]!)) if (shown.every((p) => offSwitches(p).includes(id))) add(id, npc);
  }
  return out;
}

type VarCondition = { kind: string; variableId?: string; op?: string; value?: unknown; switchId?: string };
function varConditions(page: EventPage, variableId: string): VarCondition[] {
  return ((page.conditions ?? []) as unknown as VarCondition[]).filter((c) => c?.kind === "variable" && c.variableId === variableId && typeof c.value === "number");
}
function holds(c: VarCondition, v: number): boolean {
  const x = c.value as number;
  switch (c.op) {
    case "==": case "=": return v === x;
    case "!=": return v !== x;
    case ">=": return v >= x;
    case ">": return v > x;
    case "<=": return v <= x;
    case "<": return v < x;
    default: return true;
  }
}
/** 이 페이지가 도는 동안 그 변수가 가질 수 있는 값 하나(== 이면 그 값, >= 이면 아래 끝). 모르면 null. */
function valueFromConditions(page: EventPage, variableId: string): number | null {
  const cs = varConditions(page, variableId);
  const eq = cs.find((c) => c.op === "==" || c.op === "=");
  if (eq) return eq.value as number;
  const lo = cs.find((c) => c.op === ">=");
  if (lo && cs.every((c) => holds(c, lo.value as number))) return lo.value as number;
  return null;
}
/**
 * 그 변수 값에서 켜질 페이지(뒤 페이지 우선). 그 변수를 조건으로 쓰지 않는 페이지·켜짐 스위치를 요구하는 페이지는
 * 판단 밖이라 건너뛴다(스위치는 꺼짐으로 본다). 결과 null = 맞는 페이지 없음.
 */
function activePageFor(event: GameEvent, variableId: string, value: number): EventPage | null {
  const pages = pagesOf(event);
  if (!pages.some((pg) => varConditions(pg, variableId).length > 0)) return null;
  for (let i = pages.length - 1; i >= 0; i--) {
    const pg = pages[i]!;
    const conds = (pg.conditions ?? []) as unknown as VarCondition[];
    if (conds.some((c) => c?.kind === "switch" && (c as { value?: unknown }).value === true)) continue;
    if (varConditions(pg, variableId).every((c) => holds(c, value))) return pg;
  }
  return null;
}

/**
 * 장면이 붙잡아 두는 열차(정류장 `departSwitch`)가 서는 자리의 몸 칸 — 그 문으로 들어가 사라지는 것은 «탄» 것이다.
 * 자동 운행만 하는 열차(붙잡지 않는 정류장)는 넣지 않는다: 그 열차는 장면과 상관없이 떠나 있을 수 있다.
 */
function heldTransitCells(map: GameMap): (c: Cell) => boolean {
  const routes = map.transit?.routes ?? [];
  if (!routes.some((r) => (r.stops ?? []).some((st) => st.departSwitch))) return () => false;
  const sim = createTransitSim(map.transit, { width: map.width, height: map.height }, 0);
  const cells = new Set<string>();
  sim.routes.forEach((r, routeIndex) => {
    const def = r.vehicles[0];
    if (!def) return;
    for (const st of r.stops) {
      if (!st.departSwitch) continue;
      const rect = transitPose(sim, { key: 0, routeIndex, def, pos: st.index, wait: 1, stopAt: st.index, served: [], blockedSec: 0 }).rect;
      // 차체 바로 앞 승강장 두 줄(안전선·탑승 표시 줄 — 3/4 시점의 지붕 그림 아래)에서 사라지는 것도 탑승이다.
      for (const c of transitRectCells(rect)) for (const dy of [-2, -1, 0, 1]) cells.add(`${c.x},${c.y + dy}`);
    }
  });
  return (c) => cells.has(`${c.x},${c.y}`);
}

function checkNpcVanish(project: Project, issues: LintIssue[], gates: readonly Gate[]): void {
  for (const map of Object.values(project.maps)) {
    const isDoorExit = exitCells(project, map, gates);
    const isHeldTrain = heldTransitCells(map);
    const isExit = (c: Cell): boolean => isDoorExit(c) || isHeldTrain(c);
    const isExitStrict = exitCellsStrict(project, map, gates);
    const doorOf = doorCellFinder(map, gates);
    /** 출구 «한 칸 앞»에서 경로가 끝나는 NPC → 그 끝 칸. 이 뒤에 지우거나 숨기면 한 칸 모자라게 사라진다. */
    const shortOfExit = new Map<string, Cell>();
    const reportShort = (npc: GameEvent): void => {
      const end = shortOfExit.get(npc.id);
      const key = `short|${npc.id}`;
      if (!end || reported.has(key)) return;
      reported.add(key);
      issues.push({
        severity: "warning", code: "scene-npc-vanish-short", mapId: map.id, eventId: npc.id, x: end.x, y: end.y,
        message: `NPC ${npc.name || npc.id}(${map.id}) 가 출구 한 칸 앞 (${end.x},${end.y}) 에서 사라진다 — 문·출구 칸 위까지 걸어 들어가야 한다. 걸음을 세지 말고 이동 경로 {kind:"exitVia"}(컷신 exitVia{actor,door?}) 로 내보낸다: 문 칸까지 걷고 문 소리와 함께 사라진다. 그 뒤에 지우기·«떠남» 스위치.`,
      });
    };
    const byId = new Map((map.events ?? []).map((e) => [e.id, e] as const));
    const routedToExit = new Set<string>();
    const routeEnd = new Map<string, Cell>();
    // 다가가기(approach)처럼 끝 칸을 여기서 셀 수 없는 걸음을 한 인물 — 그 뒤 끝 칸 추정은 믿지 않는다.
    const endUnknown = new Set<string>();
    const reported = new Set<string>();
    const report = (event: GameEvent, why: string): void => {
      if (reported.has(event.id)) return;
      reported.add(event.id);
      issues.push({
        severity: "warning", code: "scene-npc-vanish", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
        message: `NPC ${event.name || event.id}(${map.id}) 가 ${why} — moveEvent 경로로 문·계단·가장자리 출구 앞까지 걸어가 그쪽을 본 뒤 지운다(경로 끝에서 스위치를 켜 빈 페이지로). 화면이 검을 때 사라지는 것은 괜찮다.`,
      });
    };
    // 1) 경로 끝이 출구인 NPC 를 모은다. 경로 안에서 불투명도 0 이면 그 자리에서 사라지는 것이다.
    const lists: Array<{ host: GameEvent; page: EventPage; commands: readonly Command[] }> = [];
    for (const host of map.events ?? []) for (const page of pagesOf(host)) lists.push({ host, page, commands: page.commands ?? [] });
    for (const { host, commands } of lists) {
      for (const command of walk(commands)) {
        const id = routeTarget(command, host);
        const npc = id ? byId.get(id) : undefined;
        if (!npc || command.kind !== "moveEvent") continue;
        // 한 인물이 여러 번 걸으면 앞 걸음이 끝난 칸에서 이어 걷는다(옆자리로 갔다가 탕비실로 가는 지후).
        const { end, fades, viaDoor } = simulateRoute(routeEnd.get(npc.id) ?? npc, command.route?.moves, map, doorOf);
        // 사라지는 걸음 뒤에 같은 인물이 또 걸으면 그건 다른 갈래(엔딩 A·B 처럼 형제 분기)다 — 사라진 칸에서 잇지 않는다.
        if (fades) routeEnd.delete(npc.id); else routeEnd.set(npc.id, end);
        if ((command.route?.moves ?? []).some((m) => m && m.kind === "approach")) endUnknown.add(npc.id);
        if (isExit(end) || viaDoor) {
          routedToExit.add(npc.id);
          if (!viaDoor && !isExitStrict(end) && !isHeldTrain(end)) shortOfExit.set(npc.id, end); else shortOfExit.delete(npc.id);
          if (fades && !viaDoor && !isExitStrict(end) && !isHeldTrain(end)) reportShort(npc);
        } else if (fades) report(npc, `경로 끝 (${end.x},${end.y}) 에서 불투명도를 0 으로 내려 출구가 아닌 자리에서 사라진다`);
      }
    }
    // 2) 지우기(Erase Event)와 «떠남» 스위치를 켜는 자리를 이야기 순서대로 훑는다.
    //    제자리 사라짐으로 치지 않는 때: 화면이 검다 · 동료로 합류했다 · 전투 직후 대사 없이(쓰러진 필드 적) ·
    //    전투(battleProcessing)를 직접 치른 적/보스 이벤트 자신이 패배 후(패배 대사가 있더라도) 사라질 때.
    const goneSwitch = switchesThatHide(map, true);
    type Stage = { black: boolean; joined: boolean; battle: boolean; battleHostId: string | null; talkedSinceBattle: boolean; lastRouteTo: string | null; lastRouteWaits: boolean };
    const excused = (st: Stage, targetId?: string): boolean =>
      st.black || st.joined || (st.battle && (!st.talkedSinceBattle || (targetId !== undefined && st.battleHostId === targetId)));
    for (const { host, page, commands } of lists) {
      const visitList = (list: readonly Command[], inherited: Stage): void => {
        const st: Stage = { ...inherited };
        for (const [index, command] of list.entries()) {
          if (command.kind === "transfer") return; // 다른 맵으로 넘어가면 이 맵 무대는 끝.
          if (command.kind === "m2Command") {
            const key = `${command.commandId} ${fieldStr(command, "effect")}`;
            if (/fade-?out|hide-screen|m2-044/iu.test(key)) st.black = true;
            if (/fade-?in|show-screen|m2-045/iu.test(key)) st.black = false;
          }
          if ((command.kind === "changeParty" && command.action === "add") || command.kind === "addFollower") st.joined = true;
          if (command.kind === "text" && st.battle) st.talkedSinceBattle = true;
          const target = routeTarget(command, host);
          if (target) { st.lastRouteTo = target; st.lastRouteWaits = command.kind === "moveEvent" && command.route?.wait === true; }
          // 걸어 나가는 경로를 기다리지 않으면 다음 명령(지우기·떠남 스위치)이 걷기 시작과 함께 실행된다(r2 npc-walk-out).
          const leavesWithoutWaiting = (id: string): boolean => st.lastRouteTo === id && routedToExit.has(id) && !st.lastRouteWaits;
          if (command.kind === "setSelfSwitch" && command.value === true) {
            const key = (command as { key?: string }).key;
            const hides = pagesOf(host).some((p) => !visibleGraphic(p) && (p.conditions ?? []).some((c) => c.kind === "selfSwitch" && (c as { key?: string }).key === key && (c as { value?: boolean }).value !== false));
            if (hides && visibleGraphic(pagesOf(host)[0])) {
              if (leavesWithoutWaiting(host.id)) report(host, "출구로 가는 moveEvent 가 route.wait:true 없이 끝나, 걷기 시작하자마자 셀프 스위치가 켜져 투명 페이지로 사라진다 — route 안에 wait:true 를 넣는다");
              else if (!(st.lastRouteTo === host.id && routedToExit.has(host.id)) && !excused(st, host.id)) report(host, "셀프 스위치로 투명 페이지가 켜져 제자리에서 사라진다");
              else if (st.lastRouteTo === host.id && !excused(st, host.id)) reportShort(host);
            }
          }
          if (m2Title(command) === "Erase Event") {
            const id = fieldStr(command, "eventId") || host.id;
            const npc = byId.get(id);
            if (npc && visibleGraphic(pagesOf(npc)[0]) && leavesWithoutWaiting(id)) {
              report(npc, "출구로 가는 moveEvent 가 route.wait:true 없이 끝나, 걷기 시작하자마자 Erase Event 로 지워진다 — route 안에 wait:true 를 넣는다");
            } else if (npc && visibleGraphic(pagesOf(npc)[0]) && !excused(st, id) && !(st.lastRouteTo === id && routedToExit.has(id))) {
              report(npc, "Erase Event 로 제자리에서 지워진다");
            } else if (npc && visibleGraphic(pagesOf(npc)[0]) && !excused(st, id) && st.lastRouteTo === id) reportShort(npc);
          }
          // 주인공 대역(앉은 주인공을 위 층으로 그린 이벤트)이 꺼지는 바로 그 자리에서 감춰 둔 주인공이 나타나면 사라짐이 아니라 바통 넘기기다
          // (첫사랑 수요일: 앉은 서하 대역 → 일어선 주인공). 스위치 바로 뒤 두 명령 안에 주인공 «Sprite Look» 되돌리기가 있어야 한다.
          const handsToPlayer = list.slice(index + 1, index + 3).some((c) => m2Title(c) === "Sprite Look" && fieldStr(c, "target") === "player" && (c as { fields?: { reset?: unknown } }).fields?.reset === true);
          if (command.kind === "setSwitch" && command.value === true && !handsToPlayer) {
            for (const npc of goneSwitch.get(command.switchId) ?? []) {
              if (!routedToExit.has(npc.id) && !excused(st, npc.id)) report(npc, "스위치로 보이는 페이지가 꺼져 방 안에서 사라진다");
              else if (!excused(st, npc.id)) reportShort(npc);
            }
          }
          // 3) 장면 진행 변수(stage 등)를 바꾸는 순간, 그 값에 맞는 페이지가 빈(투명·그림 없음) 페이지라서 같은 맵의 인물이 눈앞에서 꺼진다.
          //    (첫사랑 r3: 탕비실 대화가 단계를 넘기자 책상 앞 지후가 페이드 없이 빈 자리 페이지로 바뀌었다.)
          if (command.kind === "setVariable" && command.op === "=" && typeof command.value === "number" && !excused(st)) {
            const before = valueFromConditions(page, command.variableId);
            if (before !== null && before !== command.value) {
              for (const npc of map.events ?? []) {
                if (npc.id === host.id || routedToExit.has(npc.id)) continue;
                const was = activePageFor(npc, command.variableId, before), now = activePageFor(npc, command.variableId, command.value);
                // 바꿔 끼우기는 사라짐이 아니다 — 그 인물이 걸어가 선 칸에 같은 순간 다른 이벤트(같은 인물의 다음 장면 판)가 나타난다.
                const at = routeEnd.get(npc.id) ?? npc;
                // 끝 칸을 모르면(다가가기를 거친 걸음) 같은 이름의 인물이 같은 순간 나타나는 것으로 바꿔 끼우기를 본다.
                const handoff = (map.events ?? []).some((o) => o.id !== npc.id && (endUnknown.has(npc.id) ? Boolean(npc.name) && o.name === npc.name : o.x === at.x && o.y === at.y)
                  && !visibleGraphic(activePageFor(o, command.variableId, before) ?? undefined) && visibleGraphic(activePageFor(o, command.variableId, command.value as number) ?? undefined));
                if (!handoff && was && visibleGraphic(was) && (!now || !visibleGraphic(now))) report(npc, `${command.variableId} 를 ${command.value} 로 바꾸는 순간 보이던 페이지가 빈 페이지로 바뀌어 방 안에서 꺼진다(바꾸기 전 화면을 어둡게 하거나 먼저 출구로 걸려 내보낸다)`);
              }
            }
          }
          if (command.kind === "battleProcessing") {
            const victorySt: Stage = { ...st, battle: true, battleHostId: host.id, talkedSinceBattle: false };
            const nonVictorySt: Stage = { ...st, battle: true, battleHostId: null, talkedSinceBattle: false };
            if (Array.isArray(command.victoryBranch)) visitList(command.victoryBranch, victorySt);
            if (Array.isArray(command.defeatBranch)) visitList(command.defeatBranch, nonVictorySt);
            if (Array.isArray(command.escapeBranch)) visitList(command.escapeBranch, nonVictorySt);
            st.battle = true;
            st.battleHostId = command.canLose || command.canEscape ? null : host.id;
            st.talkedSinceBattle = false;
            continue;
          }
          for (const branch of nestedCommandLists(command)) visitList(branch, st);
        }
      };
      visitList(commands, { black: false, joined: false, battle: false, battleHostId: null, talkedSinceBattle: false, lastRouteTo: null, lastRouteWaits: false });
    }
  }
}

// ---------------------------------------------------------------------------- 대화창

function checkDialogue(project: Project, issues: LintIssue[]): void {
  const positions = new Map<string, { count: number; where: string }>();
  const contexts = new Map<string, { count: number; where: string }>();
  const containers = new Map<string, { count: number; where: string }>();
  const bump = (bag: Map<string, { count: number; where: string }>, key: string, where: string): void => {
    const cur = bag.get(key);
    if (cur) cur.count += 1; else bag.set(key, { count: 1, where });
  };
  const scan = (commands: readonly Command[] | undefined, where: string): void => {
    for (const command of walk(commands)) {
      if (command.kind === "displayTextSettings") {
        bump(positions, command.preventObscuringPlayer && command.position === "bottom" ? "auto" : String(command.position), `${where} 문장 표시 설정`);
      }
      if (command.kind !== "text") continue;
      const ctx = command.context?.trim();
      if (ctx && !SPECIAL_CONTEXT_OK.has(ctx)) bump(contexts, ctx, where);
      const container = command.container?.trim();
      if (container && container !== "box") bump(containers, container, where);
      if (command.position && !(ctx && SPECIAL_CONTEXT_OK.has(ctx))) bump(positions, command.position, where);
    }
  };
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) for (const page of pagesOf(event)) scan(page.commands, `${map.id} ${event.id}`);
  for (const common of project.commonEvents ?? []) scan(common.commands, `공통 이벤트 ${common.id}`);
  const list = (bag: Map<string, { count: number; where: string }>): string => [...bag].map(([k, v]) => `${k} ${v.count}곳(예: ${v.where})`).join(", ");
  if (positions.size > 1) {
    issues.push({
      severity: "warning", code: "scene-dialogue-position-mixed",
      message: `대화창 위치가 섞였다: ${list(positions)} — 창이 위아래로 튄다. 한 위치(보통 bottom)로 맞추고, 시작 장면 첫 대사 전에 displayTextSettings{position:"bottom",preventObscuringPlayer:false} 를 둔다.`,
    });
  }
  if (contexts.size > 1) {
    issues.push({
      severity: "warning", code: "scene-dialogue-context-mixed",
      message: `특수 대화창 모양을 여러 가지 섞어 쓴다: ${list(contexts)} — 한 장면만 다른 테두리·띠가 된다. 창 모양은 하나로, 내레이션은 이름·얼굴 없는 같은 창(또는 narration 하나)으로, 특수 모양은 sign·system·letter 에만.`,
    });
  }
  if (containers.size > 0 && project.system.dialogueContainer !== "balloon") {
    issues.push({
      severity: "warning", code: "scene-dialogue-context-mixed",
      message: `말풍선 그릇을 쓴다: ${list(containers)} — 말풍선 게임이면 set_project_settings{dialogue:{container:"balloon"}} 으로 전체를 통일하고, 아니면 대사는 아래 대화창(container 생략)으로.`,
    });
  }
}

/** 대사 사이에 있어도 창이 닫히지 않는 명령 — 이 명령들만 끼면 두 대사는 같은 창 세션이다. */
const DIALOGUE_NEUTRAL: ReadonlySet<Command["kind"]> = new Set(["changeFace", "setSwitch", "setSelfSwitch", "setVariable", "playAudio", "stopAudio", "displayTextSettings", "label"]);

/**
 * 고정 틀(2026-10-22): 런타임은 열린 대화 세션의 창 자리·높이를 지킨다(주인공 가림 피하기도 세션 첫 창에서 한 번만).
 * 그래도 **저자가 줄마다 못박은 자리**는 따른다 — 이어지는 두 줄이 서로 다른 자리(top↔bottom, center)를 적으면 창이 뛴다.
 * 조수가 「이 줄만 위로」를 습관처럼 붙여 대화 도중 창이 오르내린 데모 결함을 잡는다. 이벤트 페이지마다 첫 한 곳만 알린다.
 */
function checkDialoguePositionJump(project: Project, issues: LintIssue[]): void {
  type Pos = "top" | "center" | "bottom" | "auto";
  const lineOf = (command: Command): boolean =>
    command.kind === "text" && !(command.context && SPECIAL_CONTEXT_OK.has(command.context.trim())) && (!command.container || command.container === "box");
  const scanList = (list: readonly Command[] | undefined, start: Pos, report: (from: Pos, to: Pos) => boolean): boolean => {
    let session: Pos = start;
    let previous: Pos | undefined;
    for (const command of list ?? []) {
      if (!command || typeof command !== "object") continue;
      if (command.kind === "displayTextSettings") {
        session = command.preventObscuringPlayer ? "auto" : command.position;
        continue;
      }
      if (lineOf(command) && command.kind === "text") {
        const pos: Pos = command.position && command.position !== "auto" ? command.position : command.position === "auto" ? "auto" : session;
        // auto 는 세션 자리를 물려받는다(대개 bottom). 못박은 top·center 와 auto 사이, 또는 서로 다른 두 못박음만 뛴다고 본다.
        const jumps = previous !== undefined && previous !== pos
          && !((previous === "auto" && pos === "bottom") || (previous === "bottom" && pos === "auto"));
        if (jumps && report(previous!, pos)) return true;
        previous = pos;
        continue;
      }
      if (command.kind === "choices") {
        // 선택지는 바로 앞 대사 상자 자리에 선다 — 자리를 바꾸지 않는다. 가지 안의 첫 줄은 그 자리에서 이어진다.
        for (const option of command.options ?? []) if (scanBranch(option.branch, previous ?? session, session, report)) return true;
        continue;
      }
      if (DIALOGUE_NEUTRAL.has(command.kind)) continue;
      // 창을 닫는 명령(기다림·이동·화면 효과·전투…) — 새 세션이다. 가지는 따로 훑는다.
      previous = undefined;
      for (const branch of nestedCommandLists(command)) if (scanList(branch, session, report)) return true;
    }
    return false;
  };
  const scanBranch = (list: readonly Command[] | undefined, previous: Pos, session: Pos, report: (from: Pos, to: Pos) => boolean): boolean => {
    const first = (list ?? []).find((command) => lineOf(command));
    if (first && first.kind === "text") {
      const pos: Pos = first.position && first.position !== "auto" ? first.position : first.position === "auto" ? "auto" : session;
      const jumps = previous !== pos && !((previous === "auto" && pos === "bottom") || (previous === "bottom" && pos === "auto"));
      if (jumps && report(previous, pos)) return true;
    }
    return scanList(list, session, report);
  };
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      for (const page of pagesOf(event)) {
        scanList(page.commands, "auto", (from, to) => {
          issues.push({
            severity: "warning", code: "scene-dialogue-position-jump", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
            message: `이어지는 대사가 창 자리를 ${from} → ${to} 로 바꾼다 — 대화 도중 창이 뛴다. 엔진은 열린 창의 자리·높이를 지키지만 줄에 못박은 position 은 따른다. 의도가 아니면 그 줄의 position 을 지우고(문장 표시 설정 한 곳으로), 정말 옮길 장면이면 사이에 화면 전환·기다림을 둔다.`,
          });
          return true;
        });
      }
    }
  }
}

// ---------------------------------------------------------------------------- 맵 음악

function playsBgm(commands: readonly Command[] | undefined): boolean {
  for (const command of walk(commands)) {
    if (command.kind === "playAudio" && ((command as { channel?: string }).channel === "bgm" || (command.loop && (command as { channel?: string }).channel === undefined))) return true;
    if (command.kind === "m2Command" && /play-bgm|play-memorized-bgm/u.test(command.commandId)) return true;
  }
  return false;
}

function checkMapBgm(project: Project, issues: LintIssue[], gates: readonly Gate[]): void {
  const visited = new Set<string>();
  if (project.startMapId) visited.add(project.startMapId);
  for (const gate of gates) visited.add(gate.transfer.mapId);
  // 이 맵으로 오는 이동 바로 앞에서 BGM 을 트는 경우(장면 전환 이벤트).
  const bgmBeforeTransfer = new Set<string>();
  const scanArrivals = (commands: readonly Command[] | undefined): void => {
    let played = false;
    for (const command of commands ?? []) {
      if (playsBgm([command])) played = true;
      if (command.kind === "transfer" && played) bgmBeforeTransfer.add(command.mapId);
      for (const branch of nestedCommandLists(command)) scanArrivals(branch);
    }
  };
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) for (const page of pagesOf(event)) scanArrivals(page.commands);
  for (const id of visited) {
    const map = project.maps[id];
    if (!map) continue;
    const mode = map.bgm?.mode;
    if (mode === "none" || (mode === "custom" && map.bgm?.resourceId)) continue;
    const autoPlays = (map.events ?? []).some((e) => pagesOf(e).some((p) => (p.trigger?.kind === "auto" || p.trigger?.kind === "parallel") && playsBgm(p.commands)));
    if (autoPlays || bgmBeforeTransfer.has(id)) continue;
    issues.push({
      severity: "warning", code: "scene-map-no-bgm", mapId: id,
      message: `맵 ${map.name || id} 에 BGM 이 없다 — 앞 맵 곡이 이어지거나 침묵한다. recommend_bgm 으로 장면에 맞는 곡을 골라 set_map_properties({mapId:"${id}",bgm:{mode:"custom",resourceId}}) 로 정한다. 일부러 조용한 맵이면 bgm.mode "none".`,
    });
  }
}

// ---------------------------------------------------------------------------- 탈것

function checkVehicles(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    // 승강장에 서는 열차(지하철·전철 노선에 정차역이 있다)는 역 장면의 요점이다 — 열차가 오지 않는 역이 더 어색하다(첫사랑 VQA r8).
    const stationTrain = (r: { kind?: string; stops?: readonly unknown[] }): boolean => (r.kind === "subway" || r.kind === "train") && (r.stops?.length ?? 0) > 0;
    const routes = (map.transit?.routes ?? []).filter((r) => r.enabled !== false && (r.vehicles?.length ?? 0) > 0 && !stationTrain(r));
    if (routes.length > 0) {
      issues.push({
        severity: "warning", code: "scene-moving-vehicle", mapId: map.id,
        message: `맵 ${map.name || map.id} 에 움직이는 교통 ${routes.length}노선(${routes.map((r) => r.kind).join("·")}) — 조용한 이야기 장면을 깬다. 교통이 장면의 요점이 아니면 set_map_transit 으로 지운다(세워 둔 차는 타일로 충분).`,
      });
    }
    for (const event of map.events ?? []) {
      const page = pagesOf(event)[0];
      if (!page || !VEHICLE_WORDS.test(event.name ?? "")) continue;
      const type = page.movement?.type;
      if (type && type !== "fixed") {
        issues.push({
          severity: "warning", code: "scene-moving-vehicle", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
          message: `탈것 이벤트 ${event.name}(${event.x},${event.y}) 가 움직인다(${type}) — 교통이 요점이 아니면 movement "fixed" 로 세우거나 지운다.`,
        });
      }
    }
  }
}

// ---------------------------------------------------------------------------- 같은 칸에 선 인물

function checkStacking(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const byId = new Map((map.events ?? []).map((e) => [e.id, e] as const));
    const hiddenBySwitch = switchesThatHide(map, false); // 스위치를 켜면 그 순간 무대에서 내려간다.
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        // 명령 순서대로 «지금 보이는» 인물의 칸만 둔다. 같은 출구 칸이라도 앞 인물이 사라진 뒤 도착하면 겹침이 아니다.
        const pos = new Map<string, Cell>();
        let hit: { a: string; b: string; at: Cell } | null = null;
        for (const command of walk(page.commands)) {
          if (command.kind === "transfer") break; // 다른 맵으로 넘어가면 이 맵 무대는 끝.
          let moved: string | null = null;
          if (m2Title(command) === "Erase Event") { pos.delete(fieldStr(command, "eventId") || host.id); continue; }
          if (command.kind === "setSwitch" && command.value === true) {
            for (const npc of hiddenBySwitch.get(command.switchId) ?? []) pos.delete(npc.id);
            continue;
          }
          if (m2Title(command) === "Set Event Location" && (!fieldStr(command, "mapId") || fieldStr(command, "mapId") === map.id)) {
            const id = fieldStr(command, "target") || host.id;
            const x = fieldNum(command, "x"), y = fieldNum(command, "y");
            if (byId.has(id) && x !== null && y !== null) { pos.set(id, { x, y }); moved = id; }
          }
          const routeId = routeTarget(command, host);
          if (routeId && command.kind === "moveEvent" && byId.has(routeId)) {
            const start = pos.get(routeId) ?? byId.get(routeId)!;
            const route = simulateRoute(start, command.route?.moves, map);
            if (route.fades) { pos.delete(routeId); continue; } // 경로 끝에서 투명해져 무대를 떠난다.
            pos.set(routeId, route.end);
            moved = routeId;
          }
          if (!moved) continue;
          const cell = pos.get(moved)!;
          for (const [other, at] of pos) {
            if (other !== moved && at.x === cell.x && at.y === cell.y) { hit = { a: moved, b: other, at: cell }; break; }
          }
          if (hit) break;
        }
        if (hit) {
          issues.push({
            severity: "warning", code: "scene-actors-stacked", mapId: map.id, eventId: host.id, x: hit.at.x, y: hit.at.y,
            message: `이벤트 ${host.id} 의 장면이 ${hit.a} 와 ${hit.b} 를 같은 칸 (${hit.at.x},${hit.at.y}) 에 세운다 — 인물은 서로 다른 빈 칸에, 두 열·2칸 간격으로 벌려 세운다. 말 거는 주인공은 한 칸 물러선다.`,
          });
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------- 벽 걸이가 바닥에

/** 손 도트 실내 걸이(kind hang) 물건 id — 칩셋 키트 id 는 "hand-interior:<id>". */
const HANG_OBJECTS: ReadonlySet<string> = new Set(
  Object.entries((handInteriorSpec as { objects: Record<string, { kind?: string }> }).objects)
    .filter(([, o]) => o.kind === "hang").map(([id]) => id),
);
const hangTileCache = new Map<string, Map<number, string>>();

function hangTiles(tileset: TilesetDef | undefined): Map<number, string> {
  const kits = (tileset as { structureKits?: Array<{ id: string; name?: string; rows?: Array<{ upperTiles?: number[] }> }> } | undefined)?.structureKits ?? [];
  const key = `${tileset?.id}|${kits.length}`;
  let out = hangTileCache.get(key);
  if (out) return out;
  out = new Map();
  for (const kit of kits) {
    if (!kit.id.startsWith("hand-interior:") || !HANG_OBJECTS.has(kit.id.slice("hand-interior:".length))) continue;
    for (const row of kit.rows ?? []) for (const tile of row.upperTiles ?? []) if (tile >= 0) out.set(tile, kit.name ?? kit.id);
  }
  if (hangTileCache.size > 32) hangTileCache.clear();
  hangTileCache.set(key, out);
  return out;
}

/** 걸이 그림은 벽면(막힌 칸) 위에만 — 걸을 수 있는 바닥 칸에 있으면 깃발처럼 홀로 선다(Fallen fs_observatory 별자리표). */
function checkHangOnFloor(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const tiles = hangTiles(project.tilesets[map.tilesetId]);
    if (tiles.size === 0) continue;
    const seen = new Set<string>();
    for (const layer of ["upperTiles", "upperOverlayTiles"] as const) {
      const grid = (map as unknown as Record<string, number[] | undefined>)[layer];
      if (!grid) continue;
      for (let i = 0; i < grid.length; i += 1) {
        const name = tiles.get(grid[i]!);
        // 아치·문틀은 벽 틈(통로) 위에 거는 것이 제자리다 — 가운데 칸이 걸을 수 있는 통로 칸이어도 바닥에 선 깃발이 아니다.
        if (!name || /문틀|door ?frame|arch/iu.test(name)) continue;
        const x = i % map.width, y = Math.floor(i / map.width);
        if (!isPassable(project, map, x, y) || seen.has(name)) continue;
        seen.add(name);
        issues.push({
          severity: "warning", code: "scene-hang-on-floor", mapId: map.id, x, y,
          message: `맵 ${map.name || map.id} 의 벽 걸이 ${name} 가 바닥 칸 (${x},${y}) 에 있다 — 깃발처럼 홀로 선다. 걸이는 벽면 두 줄(천장 띠 바로 아래) 윗줄에 건다.`,
        });
      }
    }
  }
}

// ---------------------------------------------------------------------------- 천장 구역에 천장 아닌 칸

const CEILING_WORDS = /천장|ceiling|공허|\bvoid\b/iu;
const ceilingTileCache = new Map<string, Set<number>>();

/** 이 타일셋에서 천장·공허(막힌 칸)로 이름 붙은 칸 번호. */
function ceilingTiles(tileset: TilesetDef | undefined): Set<number> {
  if (!tileset) return new Set();
  const key = doorCacheKey(tileset);
  let out = ceilingTileCache.get(key);
  if (out) return out;
  out = new Set();
  const meta = (tileset as { tileMeta?: unknown }).tileMeta;
  const entries: Array<[number, (TileMetaLike & { passage?: string }) | undefined]> = Array.isArray(meta)
    ? meta.map((m, i) => [i, m as TileMetaLike])
    : meta && typeof meta === "object" ? Object.entries(meta as Record<string, TileMetaLike>).map(([k, m]) => [Number(k), m]) : [];
  for (const [tile, m] of entries) {
    if (!m || typeof m !== "object") continue;
    // 천장 띠에 거는 그림(천문대 둥근 지붕·처마 띠 — 이름표 「천장 띠」「천장 줄」)과 던전 벽 윗변 입술(「벽 윗변 입술」)은
    // 위 층 걸이/덧그림이라 통행이 «passable»/«star» 이어도 천장 경계 그 자체다.
    const label = `${m.label ?? ""} ${(m.tags ?? []).join(" ")}`;
    if (/천장 ?띠|천장 ?줄|벽 ?윗변 ?입술|탑 ?\d+칸 ?계단 ?링/u.test(m.label ?? "")) { out.add(tile); continue; }
    if (m.passage && m.passage !== "solid") continue;
    if (CEILING_WORDS.test(label)) out.add(tile);
  }
  if (ceilingTileCache.size > 64) ceilingTileCache.clear();
  ceilingTileCache.set(key, out);
  return out;
}

/**
 * 천장 구역 = 방 안(걸을 수 있는 칸)도, 벽면·벽 윗면도 아닌 칸. 여기는 모든 층이 어두운 천장으로 보여야 한다.
 * ① 아래층이 천장 칸인데 어느 층이든 천장이 아닌 칸(바닥·소품·벽면 조각)이 얹혔다.
 * ② 천장 칸에 닿은 고립 통행 성분(이벤트도 시작 칸도 없음) — 방 밖에 바닥 값 칸을 깔아 천장 띠가 회색 바닥으로 읽힌다(Fallen fs_vault 암반).
 */
function checkCeilingTiles(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const ceil = ceilingTiles(project.tilesets[map.tilesetId]);
    if (ceil.size === 0) continue;
    const W = map.width, H = map.height, n = W * H;
    const grids = LAYERS.map((k) => (map as unknown as Record<string, number[] | undefined>)[k]);
    const lower = grids[0];
    if (!lower) continue;
    const isCeilCell = (i: number): boolean => ceil.has(lower[i] ?? -1);
    if (!lower.some((t) => ceil.has(t))) continue;
    // ① 얹힌 칸
    let first = -1, count = 0;
    const ids = new Set<number>();
    for (let i = 0; i < n; i += 1) {
      if (!isCeilCell(i)) continue;
      for (const g of grids) {
        const t = g?.[i] ?? -1;
        if (t >= 0 && !ceil.has(t)) { if (first < 0) first = i; count += 1; ids.add(t); break; }
      }
    }
    // ② 고립 통행 성분
    // 아래층 칸 자체의 통행만 본다 — 가구에 둘러싸인 방 안 칸은 아래층으로는 방 바닥과 이어져 있다.
    const passTable = (project.tilesets[map.tilesetId] as { passability?: unknown } | undefined)?.passability as
      Record<number, { up?: boolean; down?: boolean; left?: boolean; right?: boolean } | undefined> | undefined;
    const pass = new Uint8Array(n);
    for (let i = 0; i < n; i += 1) {
      const p = passTable?.[lower[i] ?? -1];
      pass[i] = p && (p.up || p.down || p.left || p.right) ? 1 : 0;
    }
    const anchors = new Set<number>((map.events ?? []).map((e) => e.y * W + e.x));
    if (project.startMapId === map.id && project.startPos) anchors.add(project.startPos.y * W + project.startPos.x);
    const seen = new Uint8Array(n);
    const comps: number[][] = [];
    for (let s = 0; s < n; s += 1) {
      if (!pass[s] || seen[s]) continue;
      const stack = [s]; seen[s] = 1; const cells: number[] = [];
      while (stack.length) {
        const i = stack.pop()!; cells.push(i);
        const x = i % W, y = Math.floor(i / W);
        for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]] as const) {
          const j = ny * W + nx;
          if (nx >= 0 && ny >= 0 && nx < W && ny < H && pass[j] && !seen[j]) { seen[j] = 1; stack.push(j); }
        }
      }
      comps.push(cells);
    }
    const main = comps.reduce((a, c) => (c.length > a.length ? c : a), [] as number[]);
    let orphanCells = 0, orphanFirst = -1;
    for (const c of comps) {
      if (c === main || c.some((i) => anchors.has(i))) continue;
      const touchesCeiling = c.some((i) => {
        const x = i % W, y = Math.floor(i / W);
        return [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]].some(([nx, ny]) => nx! >= 0 && ny! >= 0 && nx! < W && ny! < H && isCeilCell(ny! * W + nx!));
      });
      if (!touchesCeiling) continue;
      orphanCells += c.length;
      if (orphanFirst < 0) orphanFirst = c[0]!;
    }
    if (count === 0 && orphanCells === 0) continue;
    const at = first >= 0 ? first : orphanFirst;
    const parts: string[] = [];
    if (count > 0) parts.push(`천장 칸 ${count}곳에 천장이 아닌 칸(${[...ids].slice(0, 6).join(", ")}${ids.size > 6 ? "…" : ""})이 얹혔다`);
    if (orphanCells > 0) parts.push(`방 밖 천장 띠에 걸을 수 있는 바닥 칸 ${orphanCells}곳이 고립되어 깔렸다`);
    issues.push({
      severity: "warning", code: "scene-ceiling-tile", mapId: map.id, x: at % W, y: Math.floor(at / W),
      message: `맵 ${map.name || map.id} 의 천장 구역(방 밖, 벽면·벽 윗면이 아닌 칸) — ${parts.join(" · ")}. 1배 화면에서 방 사이가 회색 바닥 띠로 읽힌다. 그 칸의 모든 층을 지우고 어두운 천장 칸만 남긴다(바위 덩어리·바닥 값 칸으로 허공을 채우지 않는다).`,
    });
  }
}


// ---------------------------------------------------------------------------- 바라보는 방향

const FACE_RADIUS = 3;

/** from 에서 to 를 «보는» 방향들 — 주축이 하나면 그것, 대각선 같은 거리면 둘 다. */
function facingToward(from: Cell, to: Cell): Dir[] {
  const dx = to.x - from.x, dy = to.y - from.y;
  if (Math.abs(dx) > Math.abs(dy)) return [dx > 0 ? "right" : "left"];
  if (Math.abs(dy) > Math.abs(dx)) return [dy > 0 ? "down" : "up"];
  const out: Dir[] = [];
  if (dx) out.push(dx > 0 ? "right" : "left");
  if (dy) out.push(dy > 0 ? "down" : "up");
  return out;
}

/**
 * 도착 방향이 막 지나온 문을 본다. 문형 왕복 짝은 scene-transfer-pair 가 따지므로, 여기서는 짝 없는 한쪽 이동
 * (지하철 입구 → 승강장, 장면 전환)의 착지 앞 1~2칸에 문·계단 그림이나 이동 칸이 있는지만 본다.
 * 실측(첫사랑 r2): 밤 승강장에 «up» 으로 내려 계단 벽을 보고 선 서하 — 아침 승강장은 «down» 이었다.
 */
function checkArrivalFacing(project: Project, issues: LintIssue[], gates: readonly Gate[]): void {
  const seen = new Set<string>();
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      for (const page of pagesOf(event)) {
        for (const command of walk(page.commands)) {
          if (command.kind !== "transfer" || !command.direction) continue;
          const dest = project.maps[command.mapId];
          if (!dest) continue;
          const pairedDoor = gates.some((g) => g.doorLike && g.event === event)
            && gates.some((g) => g.doorLike && g.map.id === dest.id && g.transfer.mapId === map.id);
          if (pairedDoor) continue;
          // 승강기 칸·탈것 안(막힌 그림 칸)에 내리는 이동 — 문을 보고 서 있다가 장면이 걸어 나오게 한다(도착 연출).
          if (!isPassable(project, dest, command.x, command.y)) continue;
          const step = STEP[command.direction as Dir];
          if (!step) continue;
          for (let i = 1; i <= 2; i += 1) {
            const cx = command.x + step.x * i, cy = command.y + step.y * i;
            const gate = gates.find((g) => g.map.id === dest.id && g.event.x === cx && g.event.y === cy);
            const art = cellIs(project, dest, cx, cy, "door") || cellIs(project, dest, cx, cy, "up") || cellIs(project, dest, cx, cy, "down");
            if (!gate && !art) continue;
            const key = `${dest.id}|${command.x}|${command.y}|${command.direction}`;
            if (seen.has(key)) break;
            seen.add(key);
            issues.push({
              severity: "warning", code: "scene-arrival-faces-exit", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
              message: `이동 ${event.id} 이(가) ${dest.name || dest.id} (${command.x},${command.y}) 에 «${command.direction}» 로 내려 ${gate ? `이동 칸 ${gate.event.id}` : "문·계단 그림"} (${cx},${cy}) 을 보고 선다 — 들어서면 지나온 문을 등진다(문 → 착지 칸 방향).`,
            });
            break;
          }
        }
      }
    }
  }
}

type Stage = Map<string, { at: Cell; dir: Dir | null }>;

function pageDirection(event: GameEvent): Dir | null {
  const page = pagesOf(event).find((p) => visibleGraphic(p));
  const d = page?.graphic?.direction as Dir | undefined;
  return d && STEP[d] ? d : null;
}

/** 이 맵에 내리는 모든 이동이 같은 칸·방향이면 그곳이 자동 장면의 주인공 자리다. 여러 곳이면 모른다. */
function knownArrivals(project: Project): Map<string, { at: Cell; dir: Dir | null } | null> {
  const out = new Map<string, { at: Cell; dir: Dir | null } | null>();
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) for (const page of pagesOf(event)) {
    for (const c of walk(page.commands)) {
      if (c.kind !== "transfer") continue;
      const here = { at: { x: c.x, y: c.y }, dir: (c.direction as Dir | undefined) ?? null };
      if (!out.has(c.mapId)) { out.set(c.mapId, here); continue; }
      const prev = out.get(c.mapId);
      if (prev && (prev.at.x !== here.at.x || prev.at.y !== here.at.y)) out.set(c.mapId, null);
    }
  }
  if (project.startMapId && project.startPos) {
    const prev = out.get(project.startMapId);
    const start = { at: { x: project.startPos.x, y: project.startPos.y }, dir: null };
    if (!out.has(project.startMapId)) out.set(project.startMapId, start);
    else if (prev && (prev.at.x !== start.at.x || prev.at.y !== start.at.y)) out.set(project.startMapId, null);
  }
  return out;
}

/**
 * 대사 줄의 화자가 곁의 대화 상대 누구도 보지 않는다. 장면이 직접 다루는 인물(경로·돌기·화자)과 주인공만 무대에 둔다.
 * 경로를 걸은 인물은 마지막 걸음 쪽을, 돌기는 그 쪽을 본다고 따라간다. 분기는 첫 갈래를 따라 이어 간다.
 * 실측(첫사랑 r2): 「나 먼저 가요!」 민호가 옆 책상을, 발표를 넘기는 지후가 본부장 쪽을 본 채 서하에게 말했다.
 */
function checkSpeakerFacing(project: Project, issues: LintIssue[]): void {
  const arrivals = knownArrivals(project);
  const heroId = project.system?.startActorIds?.[0];
  const heroName = project.database?.actors?.find((a) => a.id === heroId)?.name?.trim() ?? "";
  for (const map of Object.values(project.maps)) {
    const byId = new Map((map.events ?? []).map((e) => [e.id, e] as const));
    const hiddenBySwitch = switchesThatHide(map, false);
    const actorEvents = (map.events ?? []).filter((e) => pagesOf(e).some((p) => visibleGraphic(p)));
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        const trig = page.trigger?.kind;
        if (trig !== "auto" && trig !== "parallel") continue;
        const arrival = arrivals.get(map.id);
        const stage: Stage = new Map();
        if (arrival) stage.set("@player", { at: { ...arrival.at }, dir: arrival.dir });
        const touched = new Set<string>();
        for (const c of walk(page.commands)) { const id = routeTarget(c, host); if (id && byId.has(id)) touched.add(id); }
        const join = (id: string, into: Stage = stage): void => {
          if (into.has(id) || !byId.has(id)) return;
          const e = byId.get(id)!;
          if (!actorEvents.includes(e)) return;
          into.set(id, { at: { x: e.x, y: e.y }, dir: pageDirection(e) });
        };
        for (const id of touched) join(id);
        const speakerActor = (speaker: string, stage: Stage): string | null => {
          const name = speaker.trim();
          if (!name) return null;
          // 이름표 «오 팀장» ↔ 이벤트 «오정민 팀장»: 낱말이 모두 들어 있으면 같은 사람. 정확히 같은 이름이 먼저, 주인공이 그다음.
          const tokens = name.split(/\s+/u).filter(Boolean);
          const exact = actorEvents.find((e) => (e.name ?? "").trim() === name);
          const pick = (e: GameEvent | undefined): string | null => { if (!e) return null; join(e.id, stage); return stage.has(e.id) ? e.id : null; };
          if (exact) return pick(exact);
          if (heroName && (heroName === name || heroName.includes(name)) && stage.has("@player")) return "@player";
          const hits = actorEvents.filter((e) => { const n = (e.name ?? "").trim(); return n.length >= 2 && tokens.every((t) => n.includes(t)); });
          return pick(hits.find((e) => touched.has(e.id)) ?? (hits.length === 1 ? hits[0] : undefined));
        };
        const reported = new Set<string>();
        const clone = (st: Stage): Stage => new Map([...st].map(([k, v]) => [k, { at: { ...v.at }, dir: v.dir }]));
        // 분기(선택지·조건)는 갈래마다 갈라 진 무대로 따로 따라간다. 갈래 뒤는 첫 갈래의 무대로 잇는다.
        const run = (commands: readonly Command[] | undefined, st: Stage): Stage | "transfer" => {
          for (const command of commands ?? []) {
            if (!command || typeof command !== "object") continue;
            if (command.kind === "transfer") return "transfer";
            const branches = nestedCommandLists(command);
            if (branches.length) {
              let next: Stage | null = null;
              for (const b of branches) { const out = run(b, clone(st)); if (next === null && out !== "transfer") next = out; }
              if (next) { st.clear(); for (const [k, v] of next) st.set(k, v); }
              continue;
            }
            step(command, st);
          }
          return st;
        };
        const step = (command: Command, st: Stage): void => {
          if (command.kind === "setSwitch" && command.value === true) { for (const npc of hiddenBySwitch.get(command.switchId) ?? []) st.delete(npc.id); return; }
          if (m2Title(command) === "Erase Event") { st.delete(fieldStr(command, "eventId") || host.id); return; }
          if (command.kind === "moveEvent") {
            const id = command.eventId?.trim?.() === "@player" ? "@player" : routeTarget(command, host);
            const cur = id ? st.get(id) : undefined;
            if (!id || !cur) return;
            let faded = 0;
            for (const m of command.route?.moves ?? []) {
              if (!m || typeof m !== "object") continue;
              if (m.kind === "move") { cur.at = { x: cur.at.x + STEP[m.dir].x, y: cur.at.y + STEP[m.dir].y }; cur.dir = m.dir; }
              else if (m.kind === "turn") cur.dir = m.dir;
              else if (m.kind === "turnTowardPlayer" || m.kind === "turnAwayFromPlayer") {
                const hero = st.get("@player");
                const toward = hero && id !== "@player" ? facingToward(cur.at, hero.at)[0] ?? null : null;
                cur.dir = toward && m.kind === "turnAwayFromPlayer" ? ({ up: "down", down: "up", left: "right", right: "left" } as const)[toward] : toward;
              } else if (m.kind === "turnToward") {
                // 인물 연출 기본기(faceToward·faceEachOther): 대상의 지금 칸 쪽으로.
                const at = m.target ? st.get(m.target.trim() === "@player" ? "@player" : m.target)?.at
                  : typeof m.x === "number" && typeof m.y === "number" ? { x: m.x, y: m.y } : undefined;
                cur.dir = at ? facingToward(cur.at, at)[0] ?? null : null;
              } else if (m.kind === "approach" || m.kind === "exitVia" || m.kind === "enterVia") cur.dir = null; // 실행 순간 길 찾기 — 끝 칸·방향은 모른다
              else if (m.kind === "turnRelative" || m.kind === "turnRandom") cur.dir = null;
              else if (m.kind === "changeOpacity") { faded += m.delta; if (faded <= -200) { st.delete(id); break; } }
            }
            return;
          }
          if (command.kind !== "text" || !command.speaker) return;
          const sid = speakerActor(command.speaker, st);
          const me = sid ? st.get(sid) : undefined;
          if (!sid || !me || !me.dir) return;
          const near = [...st.entries()].filter(([id, v]) => id !== sid && chebyshev(v.at, me.at) <= FACE_RADIUS && chebyshev(v.at, me.at) > 0);
          // 방 건너편 상대를 보고 말해도 된다(팀장에게 보고) — 무대의 누구도 보지 않을 때만 문제.
          if (!near.length || [...st.entries()].some(([id, v]) => id !== sid && facingToward(me.at, v.at).includes(me.dir!))) return;
          const key = `${sid}|${me.at.x},${me.at.y}|${me.dir}`;
          if (reported.has(key)) return;
          reported.add(key);
          const [nid, nv] = near.find(([id]) => id === "@player") ?? near.sort((a, b) => chebyshev(a[1].at, me.at) - chebyshev(b[1].at, me.at))[0]!;
          issues.push({
            severity: "warning", code: "scene-speaker-faces-away", mapId: map.id, eventId: host.id, x: me.at.x, y: me.at.y,
            message: `이벤트 ${host.id} 의 대사 «${String(command.body ?? "").slice(0, 24)}» 에서 화자 ${command.speaker}(${sid}) 가 «${me.dir}» 를 보며 말한다 — 곁의 ${nid === "@player" ? "주인공" : nid} (${nv.at.x},${nv.at.y}) 쪽(${facingToward(me.at, nv.at).join("/")})으로 먼저 돌린다(걸어 온 끝 방향이 아니라 상대를 본다).`,
          });
        };
        run(page.commands, stage);
      }
    }
  }
}

// ---------------------------------------------------------------------------- 진입점

// ---------------------------------------------------------------------------- 도는 경로를 덮어씀

/**
 * moveEvent 는 그 인물의 지금 경로를 갈아 끼운다. 기다리지 않는(wait:false) 긴 경로 — 퇴장 걷기 — 가 끝나기 전에
 * 같은 인물에게 「돌아봐」 한 줄만 줘도 퇴장이 그 자리에서 끊기고 인물이 복도 한가운데 영영 선다(첫사랑 금요일 본부장, 2026-10-21).
 * 장면 순서대로 걷고, 「Wait for All Movement」 를 만나면 도는 경로를 비운다.
 */
function checkRouteInterrupted(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        const running = new Map<string, number>();
        const reported = new Set<string>();
        for (const command of walk(page.commands)) {
          if (command.kind === "transfer") break;
          if (m2Title(command) === "Wait for All Movement") { running.clear(); continue; }
          const id = routeTarget(command, host);
          if (!id || command.kind !== "moveEvent") continue;
          const steps = (command.route?.moves ?? []).filter((m) => m?.kind === "move").length;
          if (running.has(id) && !reported.has(id)) {
            reported.add(id);
            issues.push({
              severity: "warning", code: "scene-route-interrupted", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
              message: `이벤트 ${host.id} 의 장면이 아직 걷는 중인 ${id}(기다리지 않는 ${running.get(id)}걸음 경로)에게 다시 moveEvent 를 준다 — 뒤 명령이 앞 경로를 갈아 끼워 그 인물이 길 한가운데 멈춘다. 돌기는 걷기 전에 주거나, 경로 끝(routeTail)에 넣거나, 앞 경로를 wait:true 로 바꾼다.`,
            });
          }
          if (command.route?.wait !== true && steps >= 3) running.set(id, steps);
          else running.delete(id);
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------- 앉은 자리에서 일어서기

/**
 * 의자·소품 칸처럼 «나가는 방향» 비트가 닫힌 칸에 인물을 앉히면, 그 칸을 떠나는 첫걸음이 엔진 통행 검사(canMove 의 출발 칸)에 막힌다.
 * 건너뛰기(skippable) 경로는 막힌 걸음을 차례로 버려 인물이 한 칸도 못 움직이고, 뒤이은 퇴장 연출(승강기 등)만 엉뚱한 곳에서 돈다
 * (첫사랑 금요일 본부장: 북쪽 의자에서 못 일어나 벽 속으로 «탑승», VQA r5). 첫걸음만 setThrough 로 감싼다.
 * 장면 순서대로 각 인물의 칸을 따라가며(통과 켜짐·꺼짐 포함) 첫 막힌 걸음만 본다.
 */
function checkSeatedCannotStand(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const byId = new Map((map.events ?? []).map((e) => [e.id, e] as const));
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        const reported = new Set<string>();
        const step = (command: Command, at: Map<string, Cell>): void => {
          const id = routeTarget(command, host);
          if (!id || command.kind !== "moveEvent") return;
          const actor = byId.get(id);
          if (!actor) return;
          let cell = at.get(id) ?? { x: actor.x, y: actor.y };
          let through = false;
          for (const move of command.route?.moves ?? []) {
            if (move?.kind === "setThrough") { through = Boolean((move as { enabled?: boolean }).enabled); continue; }
            // 문으로 들어오기: 문 칸(좌표를 준 경우)에서 dir(준 경우) 한 걸음 안 — 통과로 걷는다.
            if (move?.kind === "enterVia") {
              const ev = move as { x?: number; y?: number; dir?: Dir };
              if (typeof ev.x === "number" && typeof ev.y === "number") cell = ev.dir && STEP[ev.dir] ? { x: ev.x + STEP[ev.dir].x, y: ev.y + STEP[ev.dir].y } : { x: ev.x, y: ev.y };
              continue;
            }
            if (move?.kind !== "move") continue;
            const dir = (move as { dir?: Dir }).dir;
            if (!dir || !STEP[dir]) continue;
            const next = { x: cell.x + STEP[dir].x, y: cell.y + STEP[dir].y };
            if (!through && !canMove(project, map, cell.x, cell.y, next.x, next.y) && !isPassable(project, map, cell.x, cell.y)
              && isPassable(project, map, next.x, next.y) && !reported.has(id)) {
              reported.add(id);
              issues.push({
                severity: "warning", code: "scene-seated-cannot-stand", mapId: map.id, eventId: host.id, x: cell.x, y: cell.y,
                message: `이벤트 ${host.id} 의 장면이 ${id} 를 (${cell.x},${cell.y}) 에서 ${dir} 로 걷게 하는데, 그 칸은 의자·소품 칸이라 나가는 걸음이 엔진에서 막힌다 — 경로가 통째로 건너뛰어져 인물이 제자리에 서 있다가 엉뚱한 곳에서 사라진다. 첫걸음을 setThrough 켜기/끄기로 감싸 일어서게 한다.`,
              });
            }
            cell = next;
          }
          at.set(id, cell);
        };
        // 선택지·조건 갈래는 갈래마다 갈래 앞 자리에서 따로 걷는다 — 한 줄로 이어 읽으면 둘째 갈래의 걸음이 첫 갈래가 끝난 자리에서
        // 출발한 것으로 잘못 계산돼 엉뚱한 칸에서 «못 일어선다»고 했다(첫사랑 수요일 두 갈래, VQA r25 작업). 갈래 뒤는 첫 갈래의 끝 자리로 잇는다.
        // 이동(transfer) 뒤는 그 갈래(맨 위면 장면)가 끝난 것으로 본다.
        const replay = (commands: readonly Command[] | undefined, at: Map<string, Cell>): boolean => {
          for (const command of commands ?? []) {
            if (!command || typeof command !== "object") continue;
            if (command.kind === "transfer") return true;
            step(command, at);
            const branches = nestedCommandLists(command);
            if (!branches.length) continue;
            let first: Map<string, Cell> | undefined;
            for (const branch of branches) {
              const copy = new Map(at);
              replay(branch, copy);
              first ??= copy;
            }
            if (first) { at.clear(); for (const [k, v] of first) at.set(k, v); }
          }
          return false;
        };
        replay(page.commands, new Map());
      }
    }
  }
}

// ---------------------------------------------------------------------------- 검은 화면 위 색조

const FADE_BLACK = "0,0,0,1";
/**
 * 「화면 효과」 fadeOut 은 색조 칸에 검정(0,0,0,1)을 칠하는 것이고 「Tint Screen」 도 같은 칸을 덮어쓴다. 검게 덮은 채로
 * 회상 세피아를 걷으려고 neutral 색조를 주면 덮개까지 걷혀, 옮기기 전 한 장면이 원색으로 드러난다(첫사랑 r6: 10년 전 복도에 어른 서하).
 * 페이지를 차례로 읽어 덮인 동안의 색조 명령을 잡는다. 검정 그대로 칠하는 색조(value 0,0,0,1)는 덮개를 지키므로 통과.
 */
function checkTintClearsFade(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        let covered = false;
        for (const command of walk(page.commands)) {
          if (command.kind !== "m2Command") continue;
          const id = command.commandId ?? "";
          if (id === "m2-202-screen-effect" || m2Title(command) === "Screen Effect") {
            const effect = fieldStr(command, "effect");
            if (effect === "fadeOut") covered = true;
            else if (effect === "fadeIn") covered = false;
            continue;
          }
          if (!covered || !(id === "m2-046-tint-screen" || m2Title(command) === "Tint Screen")) continue;
          if (fieldStr(command, "value").replace(/\s+/g, "") === FADE_BLACK) continue;
          issues.push({
            severity: "warning", code: "scene-tint-clears-fade", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
            message: `이벤트 ${host.id} 가 화면을 검게 덮은(fadeOut) 채 「Tint Screen」(${fieldStr(command, "value") || fieldStr(command, "color") || "neutral"}) 을 준다 — 페이드도 같은 색조라 검은 덮개가 걷혀 다음 장면 전에 화면(감춰 둔 인물 포함)이 드러난다. 색조는 fadeIn 뒤 새 장면에서 걷거나, 덮인 동안엔 value "0,0,0,1"(검정 그대로)로 필터만 걷는다.`,
          });
          break;
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------- 가구 밑에 선 인물

/**
 * upper 우선순위 타일은 인물보다 앞에 그려진다. 의자·탁자처럼 막힌 가구 칸에 인물을 세우면(«앉힌» 셈) 등받이가 얼굴을 덮어
 * 장면 내내 얼굴이 안 보인다(첫사랑 r7 금요일 회의: 본부장·민호). 앉는 자세 그림이 없으면 가구 옆 빈 바닥에 세운다.
 */
function checkActorUnderFurniture(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const tileset = project.tilesets?.[map.tilesetId];
    const upper = (map as { upperTiles?: readonly number[] }).upperTiles;
    if (!tileset || !upper) continue;
    for (const event of map.events ?? []) {
      if (!pagesOf(event).some((p) => visibleGraphic(p))) continue;
      const tile = upper[event.y * map.width + event.x];
      if (tile === undefined || tile < 0 || tileset.priority?.[tile] !== "upper") continue;
      const tags = tileset.tileMeta?.[tile]?.tags ?? [];
      // 지나갈 수 있는 위층 칸(★)도 그림이 늘 인물 위에 그려진다 — 밟고 오르는 계단·밑동 정렬 기물만 빼고 같은 문제다(첫사랑 수요일 의자, VQA r22).
      if (isPassable(project, map, event.x, event.y) && tags.some((tag) => /stair/i.test(tag) || tag.includes("계단") || tag.includes("사다리") || /^foot-dy:/.test(tag))) continue;
      // 위를 보고 앉힌 인물도 같은 층이면 등받이가 머리를 가로질러 고글을 쓴 것처럼 보였다(첫사랑 r28 중대) — 방향으로 면제하지 않는다.
      // 「위 층」 쪽 인물은 가구 위에 그려진다 — 의자에 앉힌 모습(첫사랑 수요일 야근, VQA r25). 같은 이벤트에 «일어선 뒤» 쪽(스위치가 켜져야
      // 보이는 같은 층 쪽)이 더 있으면 그 쪽은 장면이 옆 바닥으로 걸어 나온 뒤에야 켜지므로 시작 칸에서 그려지지 않는다고 본다.
      const drawnHere = pagesOf(event).filter((p) => visibleGraphic(p)).filter((p) => {
        if ((p as { priority?: string }).priority === "above") return false;
        const conds = ((p as { conditions?: Array<{ kind?: string; value?: unknown }> }).conditions ?? []);
        const seatedTwin = pagesOf(event).some((q) => q !== p && (q as { priority?: string }).priority === "above" && visibleGraphic(q));
        return !(seatedTwin && conds.some((c) => c.kind === "switch" && c.value === true));
      });
      if (drawnHere.length === 0) continue;
      issues.push({
        severity: "warning", code: "scene-actor-under-furniture", mapId: map.id, eventId: event.id, x: event.x, y: event.y,
        message: `인물 ${event.id} 가 (${event.x},${event.y}) 의 위층 가구(지나갈 수 없는 칸, 인물보다 앞에 그려짐) 위에 서 있다 — 등받이·탁자가 얼굴을 덮는다. 가구 옆 빈 바닥 칸에 세운다. 앉힌 것이면 책상 아래쪽(화면 쪽) 의자에 위를 보고 세우고 그 쪽을 priority \"above\"(의자 위에 그림)로 둔다 — 같은 층이면 등받이가 머리를 가로지른다. 일어설 때 스위치로 같은 층 쌍둥이 쪽으로 바꾼다.`,
      });
    }
    // 시간표(schedule)에 적힌 이동 좌표도 같이 검사한다 — 밤 번화가 뽑기 기계 뒤 오버행처럼
    // 스케줄 칸이 위층 가구·기계 위에 떨어져 NPC가 기물 속에 반쯤 묻히는 사고를 막는다(festival-heart R14).
    for (const event of map.events ?? []) {
      const sched = (event as { schedule?: ReadonlyArray<{ at?: { mapId?: string; x?: number; y?: number } }> }).schedule;
      if (!Array.isArray(sched) || sched.length === 0) continue;
      if (!pagesOf(event).some((p) => visibleGraphic(p))) continue;
      for (const entry of sched) {
        const at = entry?.at;
        if (!at || typeof at.mapId !== "string" || typeof at.x !== "number" || typeof at.y !== "number") continue;
        const targetMap = project.maps[at.mapId];
        const targetTs = targetMap ? project.tilesets?.[targetMap.tilesetId] : undefined;
        const targetUpper = (targetMap as { upperTiles?: readonly number[] } | undefined)?.upperTiles;
        if (!targetMap || !targetTs || !targetUpper) continue;
        const tile = targetUpper[at.y * targetMap.width + at.x];
        if (tile === undefined || tile < 0 || targetTs.priority?.[tile] !== "upper") continue;
        const tags = targetTs.tileMeta?.[tile]?.tags ?? [];
        if (isPassable(project, targetMap, at.x, at.y) && tags.some((tag) => /stair/i.test(tag) || tag.includes("계단") || tag.includes("사다리") || /^foot-dy:/.test(tag))) continue;
        issues.push({
          severity: "warning", code: "scene-actor-under-furniture", mapId: targetMap.id, eventId: event.id, x: at.x, y: at.y,
          message: `인물 ${event.id} 의 시간표 좌표 (${targetMap.id} ${at.x},${at.y}) 가 위층 기물·오버행 위에 겹친다 — NPC 가 기물 뒤로 숨어 투명 오브젝트처럼 보인다. upperTiles < 0 인 열린 바닥 칸으로 옮긴다.`,
        });
      }
    }
  }
}

/**
 * 인물 그림은 한 칸보다 키가 커서 머리가 바로 위 칸에 걸친다. 그 칸에 「항상 위」(★) 위층 소품(계산대 위 물건 등)이 있으면
 * 소품이 머리를 덮는다(첫사랑 r15 편의점: 계산대 앞 지후). 장면 경로가 인물을 세우는 칸(시작 칸·걸음 끝 칸)마다 본다.
 */
function checkActorHeadUnderUpper(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const tileset = project.tilesets?.[map.tilesetId];
    const upper = (map as { upperTiles?: readonly number[] }).upperTiles;
    if (!tileset || !upper) continue;
    const covered = (c: Cell): boolean => {
      if (c.y <= 0) return false;
      // 막힌(×) 위층 가구·벽면·밑동 없는 실내 ★ 소품은 제 줄로 y 정렬되어 아래 줄 인물이 앞에 그려진다(starSortsWithRowOnMap).
      if (starSortsWithRowOnMap(map, tileset, c.x, c.y - 1)) return false;
      const at = (c.y - 1) * map.width + c.x;
      const overlay = (map as { upperOverlayTiles?: readonly number[] }).upperOverlayTiles;
      return [upper[at], overlay?.[at]].some((tile) => {
        if (tile === undefined || tile < 0 || passageMarkForTile(tileset, tile) !== "star") return false;
        const tags = tileset.tileMeta?.[tile]?.tags ?? [];
        return !tags.some((t) => /stair|^foot-dy:/i.test(t) || t.includes("계단") || t.includes("사다리"));
      });
    };
    const byId = new Map((map.events ?? []).map((e) => [e.id, e] as const));
    const seen = new Set<string>();
    const report = (id: string, at: Cell, host: string): void => {
      const key = `${id}@${at.x},${at.y}`;
      if (seen.has(key)) return;
      seen.add(key);
      issues.push({
        severity: "warning", code: "scene-actor-head-under-upper", mapId: map.id, eventId: host, x: at.x, y: at.y,
        message: `인물 ${id} 가 (${at.x},${at.y}) 에 서는데 바로 위 칸에 인물보다 항상 위에 그려지는 위층 소품(★, 처마·수관 등)이 있다 — 소품이 머리를 덮는다. 위 칸이 비었거나 막힌 가구(y 정렬)인 칸에 세운다.`,
      });
    };
    for (const host of map.events ?? []) {
      const hasTransfer = pagesOf(host).some((p) => [...walk(p.commands)].some((cmd) => cmd.kind === "transfer"));
      if (!hasTransfer && pagesOf(host).some((p) => visibleGraphic(p)) && isPassable(project, map, host.x, host.y) && covered(host)) {
        report(host.id, { x: host.x, y: host.y }, host.id);
      }
      for (const page of pagesOf(host)) {
        const pos = new Map<string, Cell>();
        for (const command of walk(page.commands)) {
          if (command.kind === "transfer") break;
          const routeId = routeTarget(command, host);
          if (!routeId || command.kind !== "moveEvent" || !byId.has(routeId) || routeId === "@player") continue;
          const target = byId.get(routeId)!;
          if (!pagesOf(target).some((p) => visibleGraphic(p))) continue;
          const route = simulateRoute(pos.get(routeId) ?? target, command.route?.moves, map);
          if (route.fades) { pos.delete(routeId); continue; }
          pos.set(routeId, route.end);
          // 승강기·문 안으로 들어가는 걸음(지나갈 수 없는 칸에서 끝남)은 무대를 떠나는 것이다.
          if (isPassable(project, map, route.end.x, route.end.y) && covered(route.end)) report(routeId, route.end, host.id);
        }
      }
    }
  }
}

/**
 * 흉상 자리는 한 장면 안에서 고정이다. 상대가 선 쪽을 대사마다 따라가면 주인공 흉상이 왼쪽·오른쪽을 오가 시선이 흔들린다
 * (첫사랑 VQA r16 메이저: 첫 출근·수요일 사무실). 장면 경계는 장소 이동과 fadeOut 으로 본다. 인물은 흉상 id 에서 표정 꼬리를 뗀 것.
 */
function checkBustSideSwitch(project: Project, issues: LintIssue[]): void {
  const person = (resourceId: string): string => resourceId.replace(/-[a-z]+$/, "");
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        let sides = new Map<string, string>();
        const reported = new Set<string>();
        for (const command of walk(page.commands)) {
          if (command.kind === "transfer") { sides = new Map(); continue; }
          if (command.kind === "m2Command" && (command.commandId === "m2-202-screen-effect" || m2Title(command) === "Screen Effect")) {
            if (fieldStr(command, "effect") === "fadeOut") sides = new Map();
            continue;
          }
          if (command.kind !== "changeFace") continue;
          const face = command as { resourceId?: string; position?: string; presentation?: string };
          if (!face.resourceId || face.presentation !== "bust" || (face.position !== "left" && face.position !== "right")) continue;
          const who = person(face.resourceId);
          const before = sides.get(who);
          if (before && before !== face.position && !reported.has(who)) {
            reported.add(who);
            issues.push({
              severity: "warning", code: "scene-bust-side-switch", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
              message: `이벤트 ${host.id} 의 한 장면 안에서 흉상 ${who} 가 ${before} → ${face.position} 로 자리를 바꾼다 — 흉상 자리는 장면 내내 고정한다(주인공 한쪽, 상대 반대쪽). 상대가 선 쪽이 맞지 않으면 인물 자리를 옮긴다.`,
            });
          }
          sides.set(who, face.position);
        }
      }
    }
  }
}

/**
 * 경로 걸음은 막히면 건너뛰어진다(skippable). 그 자리에 서 있는 인물의 칸을 지나는 경로는 걸음 몇 개가 빠져 엉뚱한 칸에서 멈추고,
 * 다음 장면이 기대한 자리에 인물이 없다(첫사랑 r40: 팀장 오른쪽에 선 민호가 팀장 칸을 지나 탕비실로 가다 복도에 멈춰 탕비실 장면이 안 열림).
 * 기다리지 않는 경로로 함께 걷고 있는 인물은 비켜 갈 수 있으므로 세지 않는다. 지나감(through) 구간도 세지 않는다.
 */
function checkRouteThroughActor(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const byId = new Map((map.events ?? []).map((e) => [e.id, e] as const));
    const hiddenBySwitch = switchesThatHide(map, false);
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        // 이 장면이 움직인 인물만 센다 — 페이지 조건(단계)으로 지금 안 보이는 인물을 서 있다고 여기지 않는다.
        const pos = new Map<string, Cell>();
        const moving = new Set<string>();
        const reported = new Set<string>();
        for (const command of walk(page.commands)) {
          if (command.kind === "transfer") break;
          if (m2Title(command) === "Wait for All Movement") { moving.clear(); continue; }
          if (m2Title(command) === "Erase Event") { pos.delete(fieldStr(command, "eventId") || host.id); continue; }
          if (command.kind === "setSwitch" && command.value === true) {
            for (const npc of hiddenBySwitch.get(command.switchId) ?? []) pos.delete(npc.id);
            continue;
          }
          const routeId = routeTarget(command, host);
          if (!routeId || command.kind !== "moveEvent" || !byId.has(routeId)) continue;
          let cur = pos.get(routeId) ?? { x: byId.get(routeId)!.x, y: byId.get(routeId)!.y };
          let through = false;
          for (const m of command.route?.moves ?? []) {
            if (!m || typeof m !== "object") continue;
            if (m.kind === "setThrough") { through = m.enabled; continue; }
            if (m.kind !== "move") continue;
            cur = { x: cur.x + STEP[m.dir].x, y: cur.y + STEP[m.dir].y };
            if (through) continue;
            for (const [other, at] of pos) {
              if (other === routeId || moving.has(other) || at.x !== cur.x || at.y !== cur.y || reported.has(routeId + other)) continue;
              reported.add(routeId + other);
              issues.push({
                severity: "warning", code: "scene-route-through-actor", mapId: map.id, eventId: host.id, x: cur.x, y: cur.y,
                message: `이벤트 ${host.id} 의 경로가 ${routeId} 를 (${cur.x},${cur.y}) 에 서 있는 ${other} 의 칸으로 지나가게 한다 — 막힌 걸음은 건너뛰어져 ${routeId} 가 엉뚱한 칸에서 멈춘다. 경로의 피할 칸에 그 인물 자리를 넣거나, 그 인물이 먼저 비키게 한다.`,
              });
            }
          }
          const end = simulateRoute(pos.get(routeId) ?? byId.get(routeId)!, command.route?.moves, map);
          if (end.fades) pos.delete(routeId); else pos.set(routeId, end.end);
          if (command.route?.wait === false) moving.add(routeId); else moving.delete(routeId);
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------- 문까지 길이 막힌 퇴장

/** 이 맵으로 들어오는 이동이 모두 같은 칸이면 그 칸이 주인공이 장면을 시작하는 자리다(아니면 모름). */
function playerArrival(project: Project, mapId: string, gates: readonly Gate[]): Cell | null {
  const cells = new Set(gates.filter((g) => g.transfer.mapId === mapId).map((g) => `${g.transfer.x},${g.transfer.y}`));
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      for (const page of pagesOf(event)) {
        for (const c of walk(page.commands)) if (c.kind === "transfer" && c.mapId === mapId) cells.add(`${c.x},${c.y}`);
      }
    }
  }
  if (cells.size !== 1) return null;
  const [x, y] = [...cells][0]!.split(",").map(Number);
  return { x: x!, y: y! };
}

/**
 * exitVia 는 출발하는 순간 문까지 길을 찾고, 그때 서 있는 인물(주인공 포함)을 벽으로 본다. 길이 없으면 «가장 가까운 칸에서 사라진다» —
 * 실제로는 제자리에서 깜박 사라졌다가 다시 보이고 그대로 선다(첫사랑 엔딩 C: 팀장 오른쪽 민호와 회의석 주인공이 유일한 두 길을 막아
 * 팀장이 0.6초 사라졌다 다시 나타나 문 쪽을 보지도 않고 남았다, VQA r34 중대). 장면 순서대로 인물 칸을 따라가 퇴장 순간 길을 본다.
 * 기다리지 않는 경로로 함께 걷는 인물은 비켜 가므로 막힘으로 세지 않는다. 문에 가까운 사람부터 내보내면 풀린다.
 */
function checkExitBlocked(project: Project, issues: LintIssue[], gates: readonly Gate[]): void {
  for (const map of Object.values(project.maps)) {
    const byId = new Map((map.events ?? []).map((e) => [e.id, e] as const));
    const hiddenBySwitch = switchesThatHide(map, false);
    const doorOf = doorCellFinder(map, gates);
    const hero = playerArrival(project, map.id, gates);
    const W = map.width, H = map.height;
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        type St = { pos: Map<string, Cell>; moving: Set<string> };
        const reported = new Set<string>();
        const step = (command: Command, { pos, moving }: St): void => {
          if (m2Title(command) === "Wait for All Movement") { moving.clear(); return; }
          if (m2Title(command) === "Erase Event") { pos.delete(fieldStr(command, "eventId") || host.id); return; }
          if (command.kind === "setSwitch" && command.value === true) {
            for (const npc of hiddenBySwitch.get(command.switchId) ?? []) pos.delete(npc.id);
            return;
          }
          if (command.kind !== "moveEvent") return;
          const isHero = command.eventId?.trim?.() === "@player";
          const routeId = isHero ? "@player" : routeTarget(command, host);
          if (!routeId || (!isHero && !byId.has(routeId))) return;
          const start = pos.get(routeId) ?? (isHero ? null : { x: byId.get(routeId)!.x, y: byId.get(routeId)!.y });
          if (!start) return;
          let cur = { ...start };
          let gone = false;
          for (const m of command.route?.moves ?? []) {
            if (!m || typeof m !== "object") continue;
            if (m.kind === "move") { cur = { x: cur.x + STEP[m.dir].x, y: cur.y + STEP[m.dir].y }; continue; }
            if (m.kind === "placeAt" && typeof (m as { x?: number }).x === "number") { cur = { x: (m as { x: number }).x, y: (m as { y: number }).y }; continue; }
            if (m.kind === "changeOpacity" && m.delta <= -200) { gone = true; continue; }
            if (m.kind !== "exitVia") continue;
            gone = true;
            const door = doorOf(m, cur);
            if (!door || reported.has(routeId)) break;
            const blocked = new Set([...pos].filter(([id]) => id !== routeId && !moving.has(id)).map(([, c]) => `${c.x},${c.y}`));
            const seen = new Set([`${cur.x},${cur.y}`]);
            const queue: Cell[] = [cur];
            let found = cur.x === door.x && cur.y === door.y;
            while (queue.length && !found) {
              const a = queue.shift()!;
              for (const d of Object.values(STEP)) {
                const b = { x: a.x + d.x, y: a.y + d.y };
                const k = `${b.x},${b.y}`;
                if (b.x < 0 || b.y < 0 || b.x >= W || b.y >= H || seen.has(k)) continue;
                const isDoor = b.x === door.x && b.y === door.y;
                if (!isDoor && (blocked.has(k) || !canMove(project, map, a.x, a.y, b.x, b.y))) continue;
                if (isDoor) { found = true; break; }
                seen.add(k);
                queue.push(b);
              }
            }
            if (!found) {
              reported.add(routeId);
              const who = [...pos].filter(([id]) => id !== routeId && !moving.has(id)).map(([id, c]) => `${id === "@player" ? "주인공" : id}(${c.x},${c.y})`).join("·");
              issues.push({
                severity: "warning", code: "scene-exit-blocked", mapId: map.id, eventId: host.id, x: cur.x, y: cur.y,
                message: `이벤트 ${host.id} 의 장면이 ${routeId} 를 (${cur.x},${cur.y}) 에서 문 (${door.x},${door.y}) 으로 내보내는데(exitVia), 그 순간 서 있는 인물 ${who || "—"} 에 막혀 길이 없다 — 런타임은 제자리에서 깜박 사라졌다가 다시 보이고 그대로 선다. 문 쪽 길을 막은 사람을 먼저 내보내거나(기다리지 않는 경로로 먼저 출발), 막은 사람을 비키게 한 뒤 내보낸다.`,
              });
            }
            break;
          }
          if (gone) pos.delete(routeId); else pos.set(routeId, cur);
          if (command.route?.wait === false) moving.add(routeId); else moving.delete(routeId);
        };
        // 선택지·조건 갈래는 갈래 앞 무대에서 따로 따라간다(한 줄로 읽으면 앞 갈래의 퇴장·걸음이 뒤 갈래 무대를 어지럽힌다).
        const replay = (commands: readonly Command[] | undefined, st: St): boolean => {
          for (const command of commands ?? []) {
            if (!command || typeof command !== "object") continue;
            if (command.kind === "transfer") return true;
            step(command, st);
            const branches = nestedCommandLists(command);
            if (!branches.length) continue;
            let first: St | undefined;
            for (const branch of branches) {
              const copy: St = { pos: new Map([...st.pos].map(([k, v]) => [k, { ...v }])), moving: new Set(st.moving) };
              replay(branch, copy);
              first ??= copy;
            }
            if (first) { st.pos = first.pos; st.moving = first.moving; }
          }
          return false;
        };
        replay(page.commands, { pos: new Map(hero ? [["@player", { ...hero }]] : []), moving: new Set() });
      }
    }
  }
}

// ---------------------------------------------------------------------------- 흉상 시선

/**
 * 대화창은 원래 시선을 아는 초상을 자리에 맞춰 스스로 거울로 돌린다(왼쪽 자리 → 오른쪽을, 오른쪽 자리 → 왼쪽을 본다 —
 * dialogue.ts portraitLooksOutward). 그 위에 저작으로 flipHorizontally 를 주면 다시 뒤집혀 상대가 아니라 화면 바깥을 본다.
 */
function checkBustFacing(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      const seen = new Set<string>();
      for (const page of pagesOf(host)) {
        for (const command of walk(page.commands)) {
          if (command.kind !== "changeFace" || !command.flipHorizontally) continue;
          const nativeGaze = sharedPortraitNativeGaze(command.resourceId)
            ?? project.assets?.uploaded?.[command.resourceId]?.meta?.nativeGaze
            ?? null;
          if (!nativeGaze) continue;
          if (seen.has(command.resourceId)) continue;
          seen.add(command.resourceId);
          issues.push({
            severity: "warning", code: "scene-bust-faces-away", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
            message: `이벤트 ${host.id} 의 흉상 ${command.resourceId}(${command.position ?? "left"}) 에 flipHorizontally 가 있다 — 대화창이 자리에 맞춰 이미 상대 쪽으로 돌려 놓으므로, 뒤집으면 대화 상대가 아니라 화면 바깥을 본다. 뒤집기를 지우고 자리(left/right)만 정한다.`,
          });
        }
      }
    }
  }
}

/**
 * system.dialogueStyle 을 명시했는데 meta.oprnVnLook 이 다른 프리셋으로 남아 있으면 CSS 특이도상 vnLook 이 이겨서
 * 대사창 스타일 교체가 화면에 전혀 반영되지 않는다(프리렌 1화 실측 2026-12-04).
 */
function checkVnLookDialogueStyleConflict(project: Project, issues: LintIssue[]): void {
  const style = project.system?.dialogueStyle;
  const vnLook = project.meta?.oprnVnLook;
  if (!style || style === DEFAULT_DIALOGUE_STYLE_ID || !vnLook) return;
  if (vnLook.preset === style) return;
  issues.push({
    severity: "warning",
    code: "scene-vnlook-overrides-dialogue-style",
    message: `system.dialogueStyle("${style}")가 설정됐지만 meta.oprnVnLook("${vnLook.preset}")이 대사창 CSS를 덮어쓰고 있어 화면에 반영되지 않는다 — set_project_settings(dialogue.style) 또는 set_vn_look(preset:"default")로 vnLook을 해제한다.`,
  });
}

/**
 * changeFace 에 appearanceId 와 비표정 resourceId 가 동시에 있으면 런타임은 appearanceId 기본 슬롯을 우선한다
 * (프리렌 1화 실측 2026-12-04). 표정 교체는 resourceId 단독 또는 appearanceId + expression 으로 지정한다.
 */
function checkChangeFaceShadowedResource(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      let reported = false;
      for (const page of pagesOf(host)) {
        if (reported) break;
        for (const command of walk(page.commands)) {
          if (command.kind !== "changeFace") continue;
          if (!command.appearanceId || !command.resourceId?.trim() || command.expression) continue;
          if (isAppearanceExpressionResource(project, command.appearanceId, command.resourceId)) continue;
          reported = true;
          issues.push({
            severity: "warning",
            code: "scene-changeface-shadowed-resource",
            mapId: map.id,
            eventId: host.id,
            x: host.x,
            y: host.y,
            message: `이벤트 ${host.id} 의 changeFace 에 appearanceId("${command.appearanceId}")와 resourceId("${command.resourceId}")가 함께 있어 기본 외형이 명시 그림을 가린다 — 표정 교체는 resourceId 단독 또는 appearanceId + expression 으로 지정한다.`,
          });
          break;
        }
      }
    }
  }
}

const WATER_TILE_LABEL = /(?:물|강|호수|바다|연못|하천|수면|\bwater\b|\briver\b|\blake\b|\bsea\b|\bocean\b)/iu;
const WATER_TILE_EXCLUDE = /다리|교량|부두|선착장|배|보트|데크|폭포|bridge|dock|pier|boat|deck|waterfall/iu;

function waterTileSet(tileset: TilesetDef | undefined): Set<number> {
  const out = new Set<number>();
  if (!tileset) return out;
  const combined = isCombinedTownCompatibleTileset(tileset);
  const metaMap = (tileset as { tileMeta?: Record<number, (TileMetaLike & { category?: string }) | undefined> }).tileMeta;
  if (metaMap) {
    for (const [k, m] of Object.entries(metaMap)) {
      if (!m) continue;
      const id = Number(k);
      if (!Number.isFinite(id)) continue;
      const text = `${m.label ?? ""} ${(m.tags ?? []).join(" ")} ${m.category ?? ""}`;
      if (WATER_TILE_EXCLUDE.test(text)) continue;
      if (m.category === "water" || WATER_TILE_LABEL.test(text)) out.add(id);
    }
  }
  for (const group of tileset.autotileGroups ?? []) {
    const label = `${group.id ?? ""} ${group.name ?? ""}`;
    if (WATER_TILE_EXCLUDE.test(label)) continue;
    if (WATER_TILE_LABEL.test(label)) {
      for (const id of group.memberTileIds ?? []) out.add(id);
    }
  }
  if (combined) {
    // 합본 마을 시트의 물·호수 오토타일 id
    for (let id = 0; id < 960; id += 1) {
      if (isWaterChipsetTile(id) || isLakeAutotileTile(id, tileset)) out.add(id);
    }
  }
  return out;
}

/**
 * 물 타일이 직교 연결 없이 2×2 체커보드(대각선)로만 닿으면 1칸 계단 이음새가 드러난다(프리렌 1화 맵 4·5 강 실측 2026-12-04).
 * 의도된 작은 웅덩이 1곳은 넘어가고, 같은 맵에 대각 계단 이음새가 2곳 이상이면 경고한다.
 */
function checkRiverDiagonalSeam(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const tileset = project.tilesets[map.tilesetId];
    const waters = waterTileSet(tileset);
    if (waters.size === 0) continue;
    const W = map.width, H = map.height;
    const lower = map.lowerTiles;
    const upper = map.upperTiles;
    if (!lower || W < 2 || H < 2) continue;
    const isWater = (x: number, y: number): boolean => {
      const i = y * W + x;
      if ((upper?.[i] ?? -1) >= 0) return false;
      return waters.has(lower[i] ?? -1);
    };
    let count = 0;
    let fx = -1, fy = -1;
    for (let y = 0; y < H - 1; y += 1) {
      for (let x = 0; x < W - 1; x += 1) {
        const a = isWater(x, y);
        const b = isWater(x + 1, y);
        const c = isWater(x, y + 1);
        const d = isWater(x + 1, y + 1);
        if ((a && d && !b && !c) || (!a && !d && b && c)) {
          if (fx < 0) { fx = x; fy = y; }
          count += 1;
        }
      }
    }
    if (count < 2) continue;
    issues.push({
      severity: "warning",
      code: "scene-river-diagonal-seam",
      mapId: map.id,
      x: fx,
      y: fy,
      message: `맵 ${map.name || map.id} 에 물 타일 대각선 계단 이음새가 ${count}곳 있다(첫 위치 ${fx},${fy}) — 직교(상하좌우)로 폭 2칸 이상 이어지게 강·해안선을 곧게 다듬는다.`,
    });
  }
}

// ---------------------------------------------------------------------------- 화면보다 작은 맵

/** 화면 둘레 검정이 이만큼을 넘으면 «반쯤 빈 화면»(루브릭 축 1: 빈 바닥·검정 ≤ 15%). */
const MAX_VOID_SHARE = 0.15;

/**
 * 맵이 화면(playResolution ÷ 칸 크기)보다 좁거나 낮으면 카메라가 맵을 가운데 두고 둘레를 검게 비운다(첫사랑: 아침 승강장 18×10,
 * 옥상 24칸 폭 = 화면 20% 검정). 장면이 있는 맵(이벤트가 있는 맵)만 본다. 배경 그림을 둔 맵은 건너뛴다.
 * 고치기: 바깥 풍경·벽 줄을 덧대 맵을 화면 크기까지 넓힌다(좌표가 박힌 앵커는 덧댄 만큼 민다).
 *
 * 첫사랑 r7(블라인드 3차): 편의점 방은 26×19칸이라 맵 크기로는 검정 13% 로 통과했지만, 바깥 열·아랫줄을 배경 자리로 비워(clearMapCellForBackground)
 * 그려진 부분이 20×16칸뿐이라 실제 화면의 37% 가 검었다. 그래서 «맵 크기»가 아니라 «그려진 칸(어느 층이든 타일이 있는 칸)의 경계 상자»로 재고,
 * 화면은 맵의 기본 카메라 배율(map.cameraZoom → system.cameraZoom)로 나눈다(배율 2 면 화면이 절반 칸만 담는다). 연출 명령(panTo)의 일시 배율은 모른다.
 */
function drawnBox(map: GameMap): { w: number; h: number } | null {
  const layers = [map.lowerTiles, map.lowerOverlayTiles, map.upperTiles, map.upperOverlayTiles] as readonly (ArrayLike<number> | undefined)[];
  let x0 = map.width, y0 = map.height, x1 = -1, y1 = -1;
  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      const i = y * map.width + x;
      if (!layers.some((layer) => (layer?.[i] ?? -1) >= 0)) continue;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
    }
  }
  return x1 < 0 ? null : { w: x1 - x0 + 1, h: y1 - y0 + 1 };
}

function checkMapSmallerThanScreen(project: Project, issues: LintIssue[]): void {
  const res = (project.system as { playResolution?: { width?: number; height?: number } } | undefined)?.playResolution;
  const sw = res?.width ?? 0, sh = res?.height ?? 0;
  if (sw <= 0 || sh <= 0) return;
  for (const map of Object.values(project.maps)) {
    if (!(map.events ?? []).length) continue;
    if ((map as { background?: unknown }).background) continue;
    const ts = map.tileSize ?? 16;
    const box = drawnBox(map) ?? { w: map.width, h: map.height };
    const zoom = resolveMapCameraZoom(project.system, map);
    const covered = Math.min(1, (box.w * ts * zoom) / sw) * Math.min(1, (box.h * ts * zoom) / sh);
    const voidShare = 1 - covered;
    // 오너 결정(2026-11-04 · 2026-12-07): 14×10 이상 일반 실내 방은 1× 자연 배율로 가운데 배치한다 — zoom:2 과대 확대를 유도하지 않는다.
    if (box.w >= 14 && box.h >= 10) continue;
    if (voidShare <= MAX_VOID_SHARE) continue;
    issues.push({
      severity: "warning", code: "scene-map-smaller-than-screen", mapId: map.id,
      message: `맵 ${map.id}(그려진 칸 ${box.w}×${box.h}, 기본 배율 ${zoom}배) 이 화면 ${sw}×${sh}(${Math.ceil(sw / (ts * zoom))}×${Math.ceil(sh / (ts * zoom))}칸) 보다 지나치게 작아 화면의 ${Math.round(voidShare * 100)}% 가 검은 둘레다 — zoom을 억지로 키우지 말고 바깥 풍경·벽·방 공간을 16×12 이상으로 넓힌다.`,
    });
  }
}

// ---------------------------------------------------------------------------- 그림이 번지는 동안의 대사

/**
 * 첫사랑 r7(블라인드 3차 S1): 고백 정점의 회상 그림이 `waitForPicture:false`·1.8초 페이드인이라 첫 대사가 그림이 반쯤 보일 때 떠, 승강장 지도와
 * 회상 그림이 반투명으로 겹친 «깨진 화면»이 대사 내내 보였다(두 리뷰어 모두 지적). 거의 불투명하게(opacity ≥ 200) 번지는 그림은
 * 다 보인 뒤(durationMs 이상 wait 하거나 waitForPicture:true) 대사를 낸다. 처음부터 흐린 겹침(opacity < 200)은 의도라 건너뛴다.
 * 걷기 순서대로 본다: showPicture(번짐 시작) 뒤 wait 없이 나온 첫 text 를 알린다. waitForPicture 가 켜진 showPicture 는 번짐이 끝난 것으로 본다.
 */
const PICTURE_FADE_MIN_OPACITY = 200;
/**
 * 연애 게임인데 화면 가득 CG 장면(showPicture recordInGallery)이 거의 없다 — 도트 지도와 대사만으로는 설레는 순간이 «글»로만 남는다
 * (첫사랑 2026-11-04: 오너 「연애물이니까 컷씬이 최소 생성형 이미지로 한 10장쯤 이상」). 첫 만남·고백·엔딩마다 한 장씩, 8장 이상을 목표로 한다.
 * 갤러리에 기록되는 CG 만 센다 — 엔딩 카드나 타이틀 그림은 세지 않는다. 하한 5장은 린트가 경고하는 선이고 목표는 8장 이상이다.
 * 아직 초안인 프로젝트(엔딩이 없고 이벤트가 열 개 미만)에는 알리지 않는다.
 */
const ROMANCE_MIN_CG_SCENES = 50;
const ROMANCE_CG_LINT_MIN_EVENTS = 10;
function checkRomanceFewCgScenes(project: Project, issues: LintIssue[]): void {
  if (!usesRelationshipMenu(project)) return;
  const sceneCount = Object.values(project.maps ?? {}).reduce((n, map) => n + (map.events?.length ?? 0), 0);
  if ((project.endings?.length ?? 0) === 0 && sceneCount < ROMANCE_CG_LINT_MIN_EVENTS) return;
  const cg = listGallerySlots(project).length;
  if (cg >= ROMANCE_MIN_CG_SCENES) return;
  issues.push({
    severity: "warning", code: "romance-few-cg-scenes",
    message: `연애 시뮬레이션 게임인데 갤러리에 기록되는 고유 CG 장면이 ${cg}장뿐이다(최소 기준 ${ROMANCE_MIN_CG_SCENES}장 이상). 오프닝·일상·공략 인물별 단계별 데이트·선물·갈등/화해·고백·멀티엔딩·쿠키 컷마다 고유 16:9 그림(showPicture, recordInGallery:true, 페이드 인 뒤 대사)을 50장 이상 배치한다 — 인물 일관성은 기존 고해상 초상화·선행 CG를 참고 이미지로 고정한다. skill game-scene-polish 58번.`,
  });
}

function checkTextDuringPictureFade(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        let remaining = 0;
        let reported = false;
        for (const command of walk(page.commands)) {
          if (command.kind === "showPicture") {
            const c = command as Extract<Command, { kind: "showPicture" }>;
            const fading = c.waitForPicture === false && (c.durationMs ?? 0) > 0 && (c.opacity ?? 255) >= PICTURE_FADE_MIN_OPACITY;
            if (fading) remaining = Math.max(remaining, c.durationMs ?? 0);
            else if (c.waitForPicture !== false) remaining = 0;
            continue;
          }
          if (command.kind === "wait") { remaining = Math.max(0, remaining - ((command as { ms?: number }).ms ?? 0)); continue; }
          if (command.kind !== "text" || remaining <= 0 || reported) continue;
          reported = true;
          issues.push({
            severity: "warning", code: "scene-text-during-picture-fade", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
            message: `이벤트 ${host.id} 가 그림이 아직 ${remaining}ms 더 번지는 동안(waitForPicture:false) 대사를 띄운다 — 지도와 그림이 반투명으로 겹친 «깨진 화면»이 대사 내내 보인다. 그림은 600ms 안팎으로 짧게 띄우고 그만큼 wait 한 뒤 대사를 낸다(또는 waitForPicture:true).`,
          });
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------- 레터박스 속 대사

/**
 * 「화면 효과」 letterbox 를 켠 채 대사를 띄우면 대화창이 띠를 피해 위로 올라가(첫사랑 r9: y192→158) 장면 사이에 창이 뛰고,
 * 띠와 올라간 창이 함께 화면 대부분(회상 복도의 두 사람)을 가린다. 레터박스는 대사 없는 연출 컷에만 쓰고, 대사 전에 걷는다.
 */
function checkLetterboxDialogue(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        let boxed = false;
        for (const command of walk(page.commands)) {
          if (command.kind === "m2Command" && (command.commandId === "m2-202-screen-effect" || m2Title(command) === "Screen Effect")) {
            const effect = fieldStr(command, "effect");
            if (effect === "letterbox") boxed = true;
            else if (effect === "clearLetterbox") boxed = false;
            continue;
          }
          if (!boxed || command.kind !== "text") continue;
          issues.push({
            severity: "warning", code: "scene-letterbox-dialogue", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
            message: `이벤트 ${host.id} 가 레터박스를 켠 채 대사를 띄운다 — 대화창이 띠를 피해 위로 올라가 앞뒤 장면과 창 자리가 달라지고, 띠와 창이 함께 화면 대부분을 가린다. 대사 전에 clearLetterbox 하거나 레터박스를 빼고 페이드·자막으로 장면을 연다.`,
          });
          break;
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------- 옮긴 뒤의 명령

/** 옮긴 뒤에 남아도 아무 일 없는 명령(돌지 않아도 보이는 차이가 없다). */
const AFTER_TRANSFER_HARMLESS: ReadonlySet<Command["kind"]> = new Set(["wait", "comment" as Command["kind"]]);

/**
 * 맵 이벤트는 「장소 이동」에서 끝난다(엔진: continueAfterTransfer 는 공용 이벤트만) — 같은 목록에서 이동 뒤에 둔 대사·날씨·엔딩은
 * 돌지 않는다(첫사랑 엔딩 C: 밤거리로 옮긴 뒤의 비·독백·엔딩이 사라져 검은 화면에서 멈춤). 이어지는 연출은 도착 맵의 자동 장면
 * (단계 변수 조건)으로 옮긴다.
 */
function checkCommandsAfterTransfer(project: Project, issues: LintIssue[]): void {
  const scan = (list: readonly Command[] | undefined, map: GameMap, host: GameEvent): boolean => {
    const commands = list ?? [];
    for (let i = 0; i < commands.length; i++) {
      const command = commands[i];
      if (!command || typeof command !== "object") continue;
      for (const branch of nestedCommandLists(command)) if (scan(branch, map, host)) return true;
      if (command.kind !== "transfer") continue;
      const rest = commands.slice(i + 1).filter((c) => c && !AFTER_TRANSFER_HARMLESS.has(c.kind));
      if (rest.length === 0) continue;
      issues.push({
        severity: "warning", code: "scene-commands-after-transfer", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
        message: `이벤트 ${host.id} 가 장소 이동 뒤에 명령 ${rest.length}개(${[...new Set(rest.map((c) => c.kind))].slice(0, 4).join(", ")})를 둔다 — 맵 이벤트는 이동에서 끝나 뒤의 명령이 돌지 않는다. 이어지는 연출은 도착 맵의 자동 장면(단계 조건)으로 옮긴다.`,
      });
      return true;
    }
    return false;
  };
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) if (scan(page.commands, map, host)) break;
    }
  }
}

// ---------------------------------------------------------------------------- 검은 덮개 아래 엔딩 그림

/**
 * 엔딩 직전 fadeOut 으로 덮은 채 「엔딩」을 부르면, 에필로그의 그림(picture)이 검은 색조 아래에 그려져 글만 검은 화면에 뜬다
 * (첫사랑 VQA r10: 세 엔딩 모두 검은 화면 + 글). 에필로그에 그림이 있으면 그 그림을 먼저 깔고 fadeIn 한 뒤 엔딩을 부른다.
 */
function checkEndingUnderFade(project: Project, issues: LintIssue[]): void {
  const endings = new Map((project.endings ?? []).map((e) => [e.id, e] as const));
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        let covered = false;
        for (const command of walk(page.commands)) {
          if (command.kind === "m2Command" && (command.commandId === "m2-202-screen-effect" || m2Title(command) === "Screen Effect")) {
            const effect = fieldStr(command, "effect");
            if (effect === "fadeOut") covered = true;
            else if (effect === "fadeIn") covered = false;
            continue;
          }
          if (command.kind !== "triggerEnding" || !covered) continue;
          const ending = endings.get((command as { endingId?: string }).endingId ?? "");
          const hasPicture = (ending?.epilogue ?? []).some((beat) => (beat as { kind?: string }).kind === "picture")
            || Boolean((ending as { presentation?: { backgroundResourceId?: string } } | undefined)?.presentation?.backgroundResourceId);
          if (!hasPicture) continue;
          issues.push({
            severity: "warning", code: "scene-ending-under-fade", mapId: map.id, eventId: host.id, x: host.x, y: host.y,
            message: `이벤트 ${host.id} 가 화면을 검게 덮은(fadeOut) 채 엔딩 ${ending?.id} 를 부른다 — 에필로그 그림이나 엔딩 카드가 검은 덮개 아래에 그려져 화면이 암전된다. 그림을 띄운 채 fadeIn 뒤 엔딩을 부른다.`,
          });
        }
      }
    }
  }
}

/**
 * 맵 이벤트가 이미 showPicture + 대사로 에필로그를 연출한 뒤 그림을 지우지 않고 triggerEnding 을 부르는데
 * endings[].epilogue 에도 비트가 남아 있으면 에필로그가 두 번 재생되고 2회차 뒤로 맵이 노출된다(프리렌 1화 실측 2026-12-05).
 */
function checkEndingDuplicateEpilogue(project: Project, issues: LintIssue[]): void {
  const endings = new Map((project.endings ?? []).map((e) => [e.id, e] as const));
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      for (const page of pagesOf(host)) {
        const shownPictures = new Set<number>();
        let textAfterPicture = false;
        for (const command of walk(page.commands)) {
          if (command.kind === "showPicture") {
            const pid = Number((command as { pictureId?: unknown }).pictureId ?? 1);
            shownPictures.add(Number.isFinite(pid) ? pid : 1);
            continue;
          }
          if (command.kind === "erasePicture") {
            const pid = Number((command as { pictureId?: unknown }).pictureId ?? 1);
            shownPictures.delete(Number.isFinite(pid) ? pid : 1);
            if (shownPictures.size === 0) textAfterPicture = false;
            continue;
          }
          if (command.kind === "text" && shownPictures.size > 0) {
            textAfterPicture = true;
            continue;
          }
          if (command.kind !== "triggerEnding") continue;
          if (shownPictures.size === 0 || !textAfterPicture) continue;
          const ending = endings.get((command as { endingId?: string }).endingId ?? "");
          const epilogueLen = ending?.epilogue?.length ?? 0;
          if (!ending || epilogueLen === 0) continue;
          issues.push({
            severity: "warning",
            code: "scene-ending-duplicate-epilogue",
            mapId: map.id,
            eventId: host.id,
            x: host.x,
            y: host.y,
            message: `이벤트 ${host.id} 가 이미 showPicture·대사로 에필로그를 연출한 뒤 triggerEnding(${ending.id}) 을 부르는데 endings[].epilogue 에도 ${epilogueLen}개 비트가 남아 있다 — 에필로그가 두 번 재생된다. 이벤트에서 직접 연출했다면 endings[].epilogue 를 [] 로 비운다.`,
          });
        }
      }
    }
  }
}

const DEV_NOTE_NAME_RE = /(?:\s[—–]\s|\s--\s|\b(?:TODO|FIXME|DEBUG)\b|\[dev\]|^(?:ev|evt|npc|prop|obj)_[a-z0-9_]+\s+\S)/iu;

/**
 * 플레이어가 조사(action)하는 이벤트의 event.name 은 하단 상호작용 알약(«Z 조사 · <이름>»)에 그대로 노출된다.
 * 개발 메모(—·TODO·긴 내부 ID)나 24자 초과 설명을 넣으면 UI 에 잘려 노출된다(프리렌 1화 실측 2026-12-05).
 */
function checkInteractiveEventDevName(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      const name = (host.name ?? "").trim();
      if (!name) continue;
      if (!DEV_NOTE_NAME_RE.test(name) && name.length <= 24) continue;
      const pages = pagesOf(host);
      const isPlayerInteractive = pages.some((pg) => {
        const trigger = pg.trigger?.kind ?? host.trigger?.kind ?? "action";
        if (trigger !== "action") return false;
        return (pg.commands ?? []).some((cmd) => cmd.kind === "text" || cmd.kind === "choices");
      });
      if (!isPlayerInteractive) continue;
      issues.push({
        severity: "warning",
        code: "scene-event-name-dev-note",
        mapId: map.id,
        eventId: host.id,
        x: host.x,
        y: host.y,
        message: `조사 이벤트 ${host.id} 의 이름("${name}")에 개발 메모나 과도한 길이(${name.length}자)가 들어 있다 — 하단 «Z 조사 · …» 안내에 그대로 노출돼 잘린다. 2~10자 한국어 명칭으로 바꾼다.`,
      });
    }
  }
}

/**
 * 그림(sprite/appearance/tileId/interactive prop)이 없는 기물 조사(action) 이벤트가
 * 아무 위층 기물도 없는 빈 통행 바닥(허공) 위에 놓이면 플레이어가 허공에 말을 걸거나
 * 뽑기 기계·게시판 없이 맨땅을 조사하는 어색한 장면이 된다(festival-heart R12 사용자 지적).
 */
function checkActionOnEmptyAir(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const host of map.events ?? []) {
      const pages = pagesOf(host);
      if (pages.length === 0) continue;
      // 어느 페이지라도 자체 스프라이트/외형/타일/상호작용 기물 그림이 있으면 허공 조사 대상이 아니다.
      const hasOwnVisual = pages.some((pg) => {
        if (visibleGraphic(pg)) return true;
        const g = pg.graphic as { tileId?: number } | undefined;
        if (typeof g?.tileId === "number" && g.tileId >= 0) return true;
        const inter = pg.interaction as { propId?: string; kind?: string } | undefined;
        if (inter?.propId || inter?.kind === "prop") return true;
        return false;
      });
      if (hasOwnVisual) continue;

      let hasTalkOrShopAction = false;
      let hasTransfer = false;
      for (const pg of pages) {
        const trigger = pg.trigger?.kind ?? host.trigger?.kind ?? "action";
        if (trigger !== "action") continue;
        for (const cmd of walk(pg.commands)) {
          if (cmd.kind === "transfer") hasTransfer = true;
          if (cmd.kind === "text" || cmd.kind === "choices" || (cmd.kind === "m2Command" && cmd.commandId === "m2-092-shop-processing")) {
            hasTalkOrShopAction = true;
          }
        }
      }
      if (!hasTalkOrShopAction || hasTransfer) continue;
      if (host.x < 0 || host.y < 0 || host.x >= map.width || host.y >= map.height) continue;
      const idx = host.y * map.width + host.x;
      const upper = map.upperTiles[idx] ?? -1;
      const upperOv = map.upperOverlayTiles?.[idx] ?? -1;
      const lowerOv = map.lowerOverlayTiles?.[idx] ?? -1;
      if (upper >= 0 || upperOv >= 0 || lowerOv >= 0) continue;
      if (!isPassable(project, map, host.x, host.y)) continue;
      issues.push({
        severity: "warning",
        code: "scene-action-on-empty-air",
        mapId: map.id,
        eventId: host.id,
        x: host.x,
        y: host.y,
        message: `조사 이벤트 ${host.id}("${host.name || host.id}")가 (${host.x},${host.y})의 아무 기물도 없는 빈 바닥(허공) 위에 놓여 있다 — 플레이어가 허공을 향해 말을 거는 어색한 장면이 된다. 해당 기물 키트를 스탬프한 뒤 실제 막힌 기물 타일(upperTiles >= 0, !isPassable) 위에 직접 배치한다.`,
      });
    }
  }
}

/**
 * 엔딩 카드(presentation.backgroundResourceId)는 엔딩마다 달라야 한다. 두 엔딩이 같은 그림이면 결말이 달라도 같은 장면으로 끝나 보이고
 * (첫사랑 VQA r23·r25: B·C 카드가 같은 서하 그림), 엔딩 여럿인 게임이 타이틀 그림을 카드로 다시 쓰면 그 그림 속 인물이 게임 속
 * 인물과 다르게 생긴 채 결말을 대신한다(VQA r25: 엔딩 A 카드의 남자는 지후와 머리색·옷이 다르다).
 */
function checkEndingCardsDistinct(project: Project, issues: LintIssue[]): void {
  const endings = project.endings ?? [];
  if (endings.length < 2) return;
  const title = (project.system as { titleScreen?: { backgroundResourceId?: string } } | undefined)?.titleScreen?.backgroundResourceId;
  const seen = new Map<string, string>();
  for (const ending of endings) {
    const card = (ending as { presentation?: { backgroundResourceId?: string } }).presentation?.backgroundResourceId;
    if (!card) continue;
    const first = seen.get(card);
    if (first) {
      issues.push({ severity: "warning", code: "scene-ending-card-shared", message: `엔딩 ${ending.id} 의 카드 그림(${card})이 엔딩 ${first} 와 같다 — 다른 결말이 같은 장면으로 끝나 보인다. 엔딩마다 그 결말의 사람·장소·날씨가 다른 카드를 쓴다.` });
    } else seen.set(card, ending.id);
    if (title && card === title) {
      issues.push({ severity: "warning", code: "scene-ending-card-title-art", message: `엔딩 ${ending.id} 가 타이틀 그림(${card})을 카드로 쓴다 — 엔딩이 여럿인 게임에서 타이틀 그림은 결말을 말하지 않고, 그 그림 속 인물이 게임 속 인물(흉상·걷기 칩)과 다르게 생기면 다른 사람이 결말을 맺는다. 게임 인물의 공용 초상으로 만든 카드를 쓴다.` });
    }
  }
}

/** 큰 보스(footprint 가로 3칸 이상 또는 면적 6칸 이상)인데 필드 스프라이트 배율이 작아 발밑 막힌 칸을 채우지 못하는 경우. */
function checkBossFootprintScale(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      for (const page of pagesOf(event)) {
        if (!visibleGraphic(page)) continue;
        const fp = page.footprint;
        if (!fp) continue;
        const w = fp.width ?? 1, h = fp.height ?? 1;
        if (w < 3 && w * h < 6) continue;
        const scale = page.graphic?.scale ?? 1;
        if (scale < 2.1) {
          issues.push({
            severity: "warning",
            code: "scene-boss-sprite-small",
            mapId: map.id,
            eventId: event.id,
            x: event.x,
            y: event.y,
            message: `이벤트 ${event.name || event.id}(${map.name || map.id} ${event.x},${event.y}) 의 막힌 발밑 footprint 가 ${w}×${h}칸인데 그림 배율(graphic.scale)이 ${scale} 로 작다 — 발밑 칸에 비해 콩알처럼 보인다. graphic.scale 을 2.3~2.8 수준으로 키운다.`,
          });
          break;
        }
      }
    }
  }
}

const DIRECTIONAL_PUZZLE_WORDS = /거울|반사|mirror|reflector|prism/iu;

/** 빛 반사 거울 같은 다방향·점등 퍼즐 기물이 3개 이상인데 전부 1페이지만 있어 방향·점등 상태가 그림으로 구분되지 않는 경우. */
function checkPuzzleSingleState(project: Project, issues: LintIssue[]): void {
  for (const map of Object.values(project.maps)) {
    const props = (map.events ?? []).filter((event) => {
      if (!DIRECTIONAL_PUZZLE_WORDS.test(`${event.id} ${event.name ?? ""}`)) return false;
      const pages = pagesOf(event);
      if (pages.length === 0) return false;
      // 초기화/컨트롤러(autorun·parallel 전용)는 제외하고 실제 조사·접촉 퍼즐 기물만 본다.
      return pages.some((pg) => {
        const k = pg.trigger?.kind ?? event.trigger?.kind ?? "action";
        return k === "action" || k === "playerTouch" || k === "eventTouch";
      });
    });
    if (props.length < 3) continue;
    const singlePage = props.filter((event) => pagesOf(event).length <= 1);
    if (singlePage.length < 3) continue;
    const first = singlePage[0]!;
    issues.push({
      severity: "warning",
      code: "scene-puzzle-single-state",
      mapId: map.id,
      eventId: first.id,
      x: first.x,
      y: first.y,
      message: `맵 ${map.name || map.id} 의 방향·반사 퍼즐 기물 ${singlePage.length}개(${singlePage.slice(0, 3).map((e) => e.name || e.id).join(", ")}…)가 모두 1페이지 단일 그림이다 — 향한 방향과 빛 닿은 상태가 화면에 보이지 않는다. 방향·점등 조건별 fixedGraphic 페이지를 나눠 그림으로 구분한다.`,
    });
  }
}

function classifyPortraitResourceMode(project: Project, appearanceId: string | undefined, resourceId: string): "bust" | "full" | "face" | null {
  const rid = resourceId.trim();
  if (!rid || isAppearanceExpressionResource(project, appearanceId, rid)) return null;
  if (/(?:^appearance-full|-full(?:-|$))/iu.test(rid)) return "full";
  if (/(?:^appearance-bust|-bust(?:-|$))/iu.test(rid)) return "bust";
  return "face";
}

function checkPortraitModeMixed(project: Project, issues: LintIssue[]): void {
  const modes = new Map<"bust" | "full" | "face", { count: number; where: string; mapId?: string; eventId?: string }>();
  const speakerHasPortrait = new Set<string>();
  const recordMode = (mode: "bust" | "full" | "face", where: string, mapId?: string, eventId?: string): void => {
    const cur = modes.get(mode);
    if (cur) cur.count += 1;
    else modes.set(mode, { count: 1, where, mapId, eventId });
  };
  const inspectSequential = (commands: readonly Command[] | undefined, where: string, mapId?: string, eventId?: string): void => {
    let activeFace = "";
    let activeAppearance: string | undefined;
    for (const cmd of commands ?? []) {
      if (!cmd || typeof cmd !== "object") continue;
      if (cmd.kind === "changeFace") {
        activeFace = typeof cmd.resourceId === "string" ? cmd.resourceId.trim() : "";
        activeAppearance = typeof (cmd as { appearanceId?: unknown }).appearanceId === "string" ? (cmd as { appearanceId: string }).appearanceId : undefined;
        const mode = classifyPortraitResourceMode(project, activeAppearance, activeFace);
        if (mode) recordMode(mode, where, mapId, eventId);
      } else if (cmd.kind === "text") {
        const spk = typeof cmd.speaker === "string" ? cmd.speaker.trim() : "";
        if (spk && activeFace && classifyPortraitResourceMode(project, activeAppearance, activeFace)) {
          speakerHasPortrait.add(spk);
        }
      }
      for (const branch of nestedCommandLists(cmd)) inspectSequential(branch, where, mapId, eventId);
    }
  };
  for (const map of Object.values(project.maps)) {
    for (const event of map.events ?? []) {
      for (const page of pagesOf(event)) {
        inspectSequential(page.commands, `${map.id} ${event.id}`, map.id, event.id);
      }
    }
  }
  for (const ce of project.commonEvents ?? []) {
    inspectSequential(ce.commands, `공통 이벤트 ${ce.id}`);
  }
  for (const troop of project.database?.troops ?? []) {
    for (const page of troop.battleEventPages ?? []) {
      inspectSequential(page.commands, `부대 ${troop.id} ${page.id}`);
    }
  }

  const bustOrFull = (modes.get("bust")?.count ?? 0) + (modes.get("full")?.count ?? 0);
  const faceEntry = modes.get("face");
  if (bustOrFull > 0 && faceEntry && faceEntry.count > 0) {
    issues.push({
      severity: "warning",
      code: "scene-portrait-mode-mixed",
      mapId: faceEntry.mapId,
      eventId: faceEntry.eventId,
      message: `대화 초상 규격이 섞였다: 흉상·전신 ${bustOrFull}곳 vs 48×48 네모 얼굴 ${faceEntry.count}곳(예: ${faceEntry.where}) — 한 게임 안에서 대화창 위 흉상과 상자 안 네모 얼굴이 번갈아 뜨면 버그로 읽힌다(Fallen Star 니나·오사). 모든 인물을 -bust-base(또는 전신/48px 한 가지 규격)와 1:1 걷기 칩 짝으로 통일한다.`,
    });
  }

  // 필드/공통 이벤트에서 초상이 있는 화자가 전투 이벤트(battleEventPages)에서 changeFace 없이 말하면 전투 중에만 무초상이 된다.
  for (const troop of project.database?.troops ?? []) {
    for (const page of troop.battleEventPages ?? []) {
      let activeFace = "";
      let reportedPage = false;
      const scanBattle = (commands: readonly Command[] | undefined): void => {
        for (const cmd of commands ?? []) {
          if (reportedPage || !cmd || typeof cmd !== "object") continue;
          if (cmd.kind === "changeFace") {
            activeFace = typeof cmd.resourceId === "string" ? cmd.resourceId.trim() : Boolean((cmd as { appearanceId?: string }).appearanceId) ? "appearance" : "";
          } else if (cmd.kind === "text") {
            const spk = typeof cmd.speaker === "string" ? cmd.speaker.trim() : "";
            if (spk && speakerHasPortrait.has(spk) && !activeFace) {
              reportedPage = true;
              issues.push({
                severity: "warning",
                code: "scene-portrait-mode-mixed",
                eventId: `${troop.id}:${page.id}`,
                message: `전투 이벤트 ${troop.id}(${page.name || page.id}) 에서 화자 「${spk}」 가 초상(changeFace) 없이 말한다 — 필드 대화에서는 초상이 뜨는데 전투 중 대사에서만 얼굴이 사라진다. battleEventPages 의 화자 대사 앞에도 같은 흉상을 건다.`,
              });
              return;
            }
          }
          for (const branch of nestedCommandLists(cmd)) scanBattle(branch);
        }
      };
      scanBattle(page.commands);
    }
  }
}

export function lintScenePolish(project: Project): LintIssue[] {
  const issues: LintIssue[] = [];
  let gates: Gate[] = [];
  try { gates = collectGates(project); } catch { /* 이상한 저장본 — 이동 검사만 건너뛴다 */ }
  const guard = (fn: (p: Project, out: LintIssue[], g: readonly Gate[]) => void): void => {
    try { fn(project, issues, gates); } catch { /* 검사 하나가 이상한 저장본에 넘어져도 나머지는 돈다 */ }
  };
  guard(checkTransfers);
  guard(checkNpcVanish);
  guard(checkDialogue);
  guard(checkPortraitModeMixed);
  guard(checkDialoguePositionJump);
  guard(checkMapBgm);
  guard(checkVehicles);
  guard(checkStacking);
  guard(checkHangOnFloor);
  guard(checkCeilingTiles);
  guard(checkArrivalFacing);
  guard(checkSpeakerFacing);
  guard(checkRouteInterrupted);
  guard(checkBustFacing);
  guard(checkVnLookDialogueStyleConflict);
  guard(checkChangeFaceShadowedResource);
  guard(checkRiverDiagonalSeam);
  guard(checkSeatedCannotStand);
  guard(checkTintClearsFade);
  guard(checkActorUnderFurniture);
  guard(checkActorHeadUnderUpper);
  guard(checkBustSideSwitch);
  guard(checkRouteThroughActor);
  guard(checkExitBlocked);
  guard(checkMapSmallerThanScreen);
  guard(checkLetterboxDialogue);
  guard(checkTextDuringPictureFade);
  guard(checkRomanceFewCgScenes);
  guard(checkCommandsAfterTransfer);
  guard(checkEndingUnderFade);
  guard(checkEndingDuplicateEpilogue);
  guard(checkEndingCardsDistinct);
  guard(checkInteractiveEventDevName);
  guard(checkActionOnEmptyAir);
  guard(checkBossFootprintScale);
  guard(checkPuzzleSingleState);
  guard((p, out) => checkSceneStaging(p, out)); // 인물 연출: 화자 부재·먼 대화·서로 안 봄(sceneStagingLint.ts)
  guard((p, out) => checkSeatedPose(p, out)); // 앉은 자세: 의자 칸에 선 그림·맨바닥에 앉은 그림(seatedPoseLint.ts)
  guard((p, out) => checkStairEntrances(p, out)); // 계단 입구: 앞 칸 막힘·방향 어긋남·이동 칸 어긋남(stairEntranceLint.ts)
  return issues;
}

function issueKey(issue: LintIssue): string {
  // 대화창 섞임은 프로젝트 하나에 한 건이라 개수·예시가 바뀌어도 같은 경고다.
  if (issue.code.startsWith("scene-dialogue-") && issue.code !== "scene-dialogue-position-jump") return `${issue.code}|${issue.message.startsWith("말풍선") ? "balloon" : "mix"}`;
  return `${issue.code}|${issue.mapId ?? ""}|${issue.eventId ?? ""}|${issue.x ?? ""}|${issue.y ?? ""}`;
}

/** 쓰기 도구 뒤: 이번 변경이 새로 만든 장면 경고만. 이미 있던 경고를 매 호출 되풀이하지 않는다. */
export function newScenePolishIssues(before: Project, after: Project): LintIssue[] {
  const old = new Set(lintScenePolish(before).map(issueKey));
  return lintScenePolish(after).filter((issue) => !old.has(issueKey(issue)));
}
