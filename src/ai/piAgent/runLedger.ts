// 실행별 변경 장부 — 이 실행이 «자기가 한 일» 을 잴 기준선(runBase)을 남의 변경과 함께 굴린다.
//
// 왜 필요한가 (2026-11-30 t87u 두 실행 로그): 실시간 적용 체크포인트의 ACK 는 편집기가 3-way 로 지금 스토어 위에 얹은
// 결과(aiPiPublication.ts → applyProposedProject rebase)라, 그 사이 사람이 고친 기물·타일이나 다른 실행이 놓은 사람이
// 섞여 워커의 ctx.project 로 돌아온다. ctx.project 가 그 병합본을 받는 것 자체는 맞다 — 다음 체크포인트의 계보(lineage)가
// 그 병합본이라, 워커가 제 사본만 들고 있으면 다음 체크포인트가 남의 변경을 «되돌림» 으로 보내게 된다. 틀린 것은 그 뒤
// «이번 실행이 바꾼 것» 을 실행 시작 사본(request.project)과 비교해 잰 쪽이다. 그래서
//   - 시공 표시(map_delta)가 사람 편집을 AI 시공으로 다시 흘렸고,
//   - 사람 만들기(misfitCharacters)가 남의 NPC 를 «이번 실행이 새로 놓은 사람» 으로 보고 칩·얼굴을 만들었고,
//   - 끝맺음 관문 판정이 경주 타이밍(남의 편집이 언제 들어왔나)에 좌우됐다.
//
// 장부의 규칙은 하나다: ACK 가 «보낸 사본» 과 다른 자리는 이 실행이 쓴 것이 아니다 — 그 자리만 기준선에도 똑같이 옮겨
// 기준선↔ctx.project 비교에서 사라지게 한다. 맵은 칸·이벤트 단위라(전송용 map_delta 의 «층 통째» 증분은 쓰지 않는다 — 통째로
// 옮기면 이 실행이 고친 칸까지 기준선에 묻힌다), 같은 맵에서 이 실행이 놓은 이벤트와 사람이 고친 칸이 섞여도 이 실행의 몫은 남는다.
// 맵 밖 키(DB·퀘스트…)는 옮기지 않는다 — 키 통째로 옮기면 같은 키 안의 이 실행 몫까지 묻히고, 관측된 오염은 맵(이벤트·칸)이었다.

import type { GameEvent, GameMap, Project } from "@/project/types";

type MapsRecord = Readonly<Record<string, GameMap>>;
type Loose = Record<string, unknown>;

const same = (a: unknown, b: unknown): boolean => a === b || JSON.stringify(a) === JSON.stringify(b);
const isCells = (value: unknown): value is readonly unknown[] => Array.isArray(value) && value.every((cell) => typeof cell === "number");
const isRecord = (value: unknown): value is Loose => !!value && typeof value === "object" && !Array.isArray(value);

/** 맵 칸 배열의 너비·높이 — 이 실행이 맵 크기를 바꿨으면 기준선과 보낸 사본의 칸 번호를 좌표로 잇는다. */
interface Grids { readonly target: { readonly width: number; readonly height: number }; readonly sent: { readonly width: number; readonly height: number } }

/**
 * 칸 배열: ACK 가 보낸 사본과 다른 칸만 ACK 값으로. 길이가 같으면 칸 번호 그대로, 이 실행이 맵 크기를 바꿔 길이가 다르면
 * (좌상단 기준 — resize_map 과 같다) 좌표로 옮기고 기준선 밖 칸은 버린다. 어느 쪽으로도 맞지 않으면 건드리지 않는다.
 */
function absorbCells(target: unknown, sent: readonly unknown[], ack: readonly unknown[], grids?: Grids): unknown[] | undefined {
  if (!Array.isArray(target) || sent.length !== ack.length) return undefined;
  let indexOf: (index: number) => number;
  if (target.length === ack.length) indexOf = (index) => index;
  else if (grids && sent.length === grids.sent.width * grids.sent.height && target.length === grids.target.width * grids.target.height) {
    const { width: sw } = grids.sent, { width: tw, height: th } = grids.target;
    indexOf = (index) => { const x = index % sw, y = Math.floor(index / sw); return x < tw && y < th ? y * tw + x : -1; };
  } else return undefined;
  let out: unknown[] | undefined;
  for (let index = 0; index < ack.length; index += 1) {
    if (sent[index] === ack[index]) continue;
    const at = indexOf(index);
    if (at < 0 || target[at] === ack[index]) continue;
    (out ??= [...target])[at] = ack[index];
  }
  return out;
}

/** 선택 층의 빈칸 값(mapLayers.ts·mapDelta.ts 와 같다 — 타일 층 -1, 그림자 0). */
const OPTIONAL_LAYER_EMPTY: Readonly<Record<string, number>> = { lowerOverlayTiles: -1, upperOverlayTiles: -1, shadowBits: 0 };

const REMOVE = Symbol("remove");
/**
 * 값 하나를 흡수한다: 칸 배열은 칸 단위(absorbCells), 사전은 열쇠마다 다시 이 규칙(맵 칸 안의 relief.levels·ramps 같은 칸 배열도 칸 단위),
 * 그 밖은 값째. 바뀐 게 없으면 undefined, 지울 자리면 REMOVE.
 */
function absorbValue(current: unknown, before: unknown, after: unknown, grids: Grids): unknown {
  if (before === after) return undefined;
  if (isCells(before) && isCells(after)) {
    // 보낸 것과 ACK 의 길이가 다르면(남이 배열 길이를 바꿨다) 칸 번호로 잇지 못한다 — 남의 변경을 값째 받는다.
    if (before.length !== after.length) return structuredClone(after);
    return absorbCells(current, before, after, grids);
  }
  if (isRecord(before) && isRecord(after) && isRecord(current)) {
    let entries: Loose | undefined;
    for (const sub of new Set([...Object.keys(before), ...Object.keys(after)])) {
      const next = absorbValue((entries ?? current)[sub], before[sub], after[sub], grids);
      if (next === undefined) continue;
      entries ??= { ...current };
      if (next === REMOVE) delete entries[sub]; else entries[sub] = next;
    }
    return entries;
  }
  if (same(before, after)) return undefined;
  return after === undefined ? REMOVE : structuredClone(after);
}

/** 이벤트: id 마다 보낸 것과 ACK 가 다르면 ACK 쪽(없으면 지움). 이 실행만 바꾼 이벤트는 그대로 남는다. */
function absorbEvents(target: unknown, sent: unknown, ack: unknown): GameEvent[] | undefined {
  const list = (value: unknown): GameEvent[] => (Array.isArray(value) ? value as GameEvent[] : []);
  const sentById = new Map(list(sent).map((event) => [event.id, event] as const));
  const ackById = new Map(list(ack).map((event) => [event.id, event] as const));
  const byId = new Map(list(target).map((event) => [event.id, event] as const));
  let changed = false;
  for (const id of new Set([...sentById.keys(), ...ackById.keys()])) {
    const before = sentById.get(id), after = ackById.get(id);
    if (same(before, after)) continue;
    changed = true;
    if (after) byId.set(id, structuredClone(after)); else byId.delete(id);
  }
  return changed ? [...byId.values()] : undefined;
}

/** 맵 하나: 칸 배열은 칸 단위, 이벤트는 id 단위, 칸 사전(스택 등)은 열쇠 단위, 그 밖의 칸은 값째. 바뀐 게 없으면 undefined. */
function absorbMap(target: GameMap, sent: GameMap, ack: GameMap): GameMap | undefined {
  // 남이 크기를 바꿨으면 칸 번호의 뜻이 달라진다 — 그 맵은 지금 스토어(ACK) 쪽이 이긴다(3-way 충돌과 같은 규칙).
  if (sent.width !== ack.width || sent.height !== ack.height) return structuredClone(ack);
  const s = sent as unknown as Loose, k = ack as unknown as Loose;
  let out: Loose | undefined;
  const write = (key: string, value: unknown): void => {
    out ??= { ...(target as unknown as Loose) };
    if (value === undefined) delete out[key]; else out[key] = value;
  };
  const grids: Grids = { target: { width: target.width, height: target.height }, sent: { width: sent.width, height: sent.height } };
  for (const key of new Set([...Object.keys(s), ...Object.keys(k)])) {
    const before = s[key], after = k[key];
    if (before === after) continue;
    const current = (out ?? (target as unknown as Loose))[key];
    if (key === "events") {
      const events = absorbEvents(current, before, after);
      if (events) write(key, events);
      continue;
    }
    // 크기 칸 자체는 이 실행의 몫이다(이 실행이 크기를 바꿨으면 기준선 크기를 지킨다) — 남의 크기 변경은 위에서 맵째 받았다.
    if (key === "width" || key === "height") continue;
    // 옛 맵에 없던 선택 층(2·4층·그림자)을 이 실행이 만들었으면 기준선 쪽은 빈 층이다 — 빈칸 값으로 채운 배열에 남의 칸만 얹는다.
    const blank = current === undefined && key in OPTIONAL_LAYER_EMPTY && isCells(before)
      ? new Array(target.width * target.height).fill(OPTIONAL_LAYER_EMPTY[key]) : current;
    const next = absorbValue(blank, before, after, grids);
    if (next === REMOVE) write(key, undefined); else if (next !== undefined) write(key, next);
  }
  return out as GameMap | undefined;
}

/** ACK 가 보낸 사본과 다른 맵이 있나 — 없으면 장부를 굴릴 일이 없다. */
export function hasForeignMapChanges(sent: MapsRecord | undefined, ack: MapsRecord | undefined): boolean {
  if (sent === ack) return false;
  const a = sent ?? {}, b = ack ?? {};
  for (const id of new Set([...Object.keys(a), ...Object.keys(b)])) if (a[id] !== b[id] && !same(a[id], b[id])) return true;
  return false;
}

/**
 * 남의 맵 변경(ACK 가 보낸 사본과 다른 자리)만 `maps`(실행 기준선 또는 시공 섀도우)에 옮긴다. 새 사전을 돌려주고 받은 사전은 고치지 않는다
 * (처음 기준선은 request.project.maps 자체다). 남이 만든 맵(보낸 사본에도 없던 맵)은 통째로 복제해 넣는다.
 * 이 실행이 만든 맵(보낸 사본에는 있고 `maps` 에는 없다)은 건드리지 않는다 — 통째로 넣으면 이 실행이 놓은 사람·칸까지 «원래 있던 것» 이 된다.
 */
export function absorbForeignMapChanges(maps: MapsRecord, sent: MapsRecord | undefined, ack: MapsRecord | undefined): Record<string, GameMap> {
  const a = sent ?? {}, b = ack ?? {};
  let next: Record<string, GameMap> | undefined;
  const put = (id: string, map: GameMap | undefined): void => {
    next ??= { ...maps };
    if (map) next[id] = map; else delete next[id];
  };
  for (const id of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const before = a[id], after = b[id];
    if (before === after) continue;
    if (!after) { if (maps[id]) put(id, undefined); continue; }
    if (!before) { put(id, structuredClone(after)); continue; }
    const target = (next ?? maps)[id];
    if (!target) continue;
    const absorbed = absorbMap(target, before, after);
    if (absorbed) put(id, absorbed);
  }
  return next ?? (maps as Record<string, GameMap>);
}

/** 실행 기준선을 굴린다: `sent` 를 보냈더니 `ack` 가 돌아왔다. 남의 맵 변경이 없으면 같은 객체를 돌려준다. */
export function absorbForeignChanges(runBase: Project, sent: Project, ack: Project): Project {
  const maps = absorbForeignMapChanges(runBase.maps ?? {}, sent.maps, ack.maps);
  return maps === runBase.maps ? runBase : { ...runBase, maps };
}
