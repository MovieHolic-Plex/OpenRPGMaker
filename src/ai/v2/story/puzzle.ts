// 조수 v2 퍼즐 사슬 — 단서 → 자물쇠 → 보상 → 문을 한 번에 짓고, 잠긴 방이 정말 막혔는지 걸어서 확인한다.
//
// 왜(2026-10-25 판정 J12/J13, 검은 장미 저택): 조각을 따로 지으니 금고는 자기 대사에 답을 말했고, 시계는 쪽지를 안 봐도 열쇠를 줬고,
// 서재는 열쇠로 잠갔는데 복도 벽 틈으로 바로 들어갔다. 이 동사는 사슬을 순서대로 묶고(앞 고리가 켠 깃발·준 물건만 뒤 고리가 본다),
// 답은 단서에만 두고, 문을 지은 뒤 문 칸을 막은 채 플레이어 시작·착지점에서 걸어 문 너머가 닿으면 그 틈을 벽으로 메운다.
import { josa } from "@/util/josa";
import { canMove, isPassable } from "@/project/collision";
import { layerTileAt, setLayerTileAt, shadowAt, setShadowAt } from "@/project/mapLayers";
import type { GameMap, Project } from "@/project/types";
import { playerAnchors } from "@/editor/tools/transferReachability";
import type { BuildRun, ContentBuildResult } from "../shared/types";
import { isDoorName } from "../judge/eventReach";
import { hasTransfer } from "../place/cells";
import { repairEventReach } from "../place/reachRepairs";
import { dressInteriorExits } from "../place/exitDress";
import { fixObjectSheetFacing, showExaminedThing } from "./examineArt";
import { examineHint, lightUnseenThing, settleExamineSpot } from "./examineSpot";
import { isPersonName, personGraphicFor } from "./personName";
import { joinPersonPages } from "./samePerson";
import { afterWinLines, sayAs } from "./playerLines";
import { REREAD_PERSON, REREAD_THING } from "./rereadPage";
import { settleStepThing } from "./stepThings";
import { codeInClues } from "./codeClues";

type Obj = Record<string, unknown>;
const STEPS = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
const TOUCH = new Set(["playerTouch", "touch", "eventTouch"]);
const slug = (s: string): string => (s.normalize("NFKD").replace(/[^A-Za-z0-9]+/gu, "_").replace(/^_|_$/gu, "").toLowerCase() || `k${Math.abs([...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) | 0, 7)).toString(36)}`).slice(0, 24);

export interface ChainLink {
  readonly role: "clue" | "code" | "door" | "pickup" | "ending";
  readonly eventId?: string;
  readonly name?: string;
  readonly at?: { readonly x: number; readonly y: number };
  readonly mapId?: string;
  /** 이 고리는 앞 고리(이 사슬의 그 번호)와 같은 사람이다 — 새 이벤트를 세우지 않고 그 이벤트의 페이지 뒤에 잇는다(samePerson.ts). */
  readonly sameAs?: number;
  /** clue: 읽으면 알게 되는 것의 이름(뒤 고리의 needs 가 이 이름을 쓴다). */
  readonly learn?: string;
  /** 이 고리를 쓰려면 먼저 있어야 하는 것 — 앞 고리의 learn·reward.flag 이름 또는 물건 이름. */
  readonly needs?: string;
  /** code: 숫자 답(입력) 또는 choices 의 정답 글. */
  readonly code?: string;
  readonly options?: readonly string[];
  readonly lines?: readonly string[];
  readonly lockedLines?: readonly string[];
  readonly wrongLines?: readonly string[];
  readonly doneLines?: readonly string[];
  /** switchId·itemId: 이 고리가 전에 지어 둔 스위치·물건 — 주면 이름이 바뀌어도 그 id 를 그대로 쓴다(청사진 다시 쓰기, blueprintCarry.ts). */
  readonly reward?: { readonly item?: string; readonly note?: string; readonly flag?: string; readonly switchId?: string; readonly itemId?: string; readonly lines?: readonly string[]; readonly ending?: { readonly id?: string; readonly name?: string; readonly epilogue?: string | readonly string[] } };
  readonly seal?: boolean;
  /** needs 대신 쓰는 조건 그대로(사슬 밖 이벤트가 켜는 스위치·주는 아이템). */
  readonly needsCondition?: readonly Record<string, unknown>[];
  /** ending: 부를 엔딩 id(조건이 차면 대사 뒤 triggerEnding). */
  readonly endingId?: string;
  /** code·ending: 이 중 하나라도 있으면 시도할 수 있다(앞 고리 learn 이름들) — 하나도 없으면 lockedLines. */
  readonly needsAny?: readonly string[];
  /** 이 고리 전부가 있어야 시도할 수 있다(페이지 조건 AND) — 없으면 lockedLines. */
  readonly needsAll?: readonly string[];
  /** 이 고리는 사람이다 — 이름(역할)으로 캐릭터 칩을 고른다(이름에 직함이 없어도). 적 이름이면 적 칩. looks = 모델이 말한 그 사람의 성별·나이. */
  readonly person?: string; readonly looks?: string;
  /** 이 고리는 사물이다(청사진 단계 종류 find·puzzle; 조사 단계는 "find" — 이름에 「문」이 있어도 문이 아니다) — 그림 없는 칸을 기본 주민 칩으로 세우지 않는다(이름의 머리 명사가 사물 목록에 없어도). */
  readonly thing?: boolean | "find";
  /** 이 이벤트는 앞 경로의 다른 사람이었다(청사진 다시 쓰기로 이름이 바뀜) — 그림을 새 이름으로 다시 고른다. */
  readonly relook?: boolean;
  /** 이 고리 이벤트의 그림을 정해 준다(싸우는 상대의 전투 그림과 같은 종류의 필드 그림) — 그림 없는 칸일 때만 쓴다. */
  readonly graphic?: Readonly<Record<string, unknown>>;
  /** 대사의 말하는 사람 이름. 「(」로 시작하는 줄은 서술(말하는 사람 없음). */
  readonly speaker?: string;
  /** pickup·ending: 고르기 — 고른 것마다 그 대사 뒤 flag 스위치가 켜지고(뒤 고리·엔딩이 읽는다) 보상은 어느 것을 골라도 받는다. 취소하면 아무 일도 없다. */
  readonly choice?: { readonly options: readonly { readonly text: string; readonly lines?: readonly string[]; readonly flag: string }[] };
  /**
   * pickup·ending: 대사(lines) 뒤에 이 무리와 싸운다(도망·패배 불가) — 이긴 갈래에서만 winLines·보상·엔딩이 이어진다.
   * leaves: 이긴 뒤 맵에서 사라진다(몬스터 그림으로 선 상대) — 「모래 속으로 물러난다」 뒤에도 그 자리에 서 있지 않게. 사람은 남아 doneLines 를 말한다.
   */
  readonly battle?: { readonly troopId: string; readonly winLines?: readonly string[]; readonly leaves?: boolean };
  /** 이 고리는 그 장소에 그려진 물건 칸에 앉는다(story/stepThings) — 반짝임을 달지 않는다. */
  readonly onArt?: boolean;
  /** ending: 엔딩을 부르기 바로 앞의 서술 줄(싸움이 있으면 이긴 뒤). */
  readonly closeLines?: readonly string[];
  /** ending: 엔딩 직전에 조건(앞 고리의 flag·물건 이름)이 맞으면 보이는 줄 — 고른 것에 따라 결말 한 줄이 달라진다. */
  readonly variants?: readonly { readonly needs: string; readonly lines: readonly string[] }[];
  /** code·ending: 틀린 횟수가 이 수에 닿으면(이상) 틀림 대사 뒤에 hintLines 를 보인다. */
  readonly hintAfter?: number; readonly hintLines?: readonly string[];
  /** 이 자물쇠가 여는 다음 장소의 맵 — 그리로 가는 입구에 달린 고리다(story/stepWayOut). 남의 문 칸으로 옮기지 않는다. */
  readonly opens?: string;
}
export interface ChainArgs {
  readonly mapId: string; readonly name: string; readonly links: readonly ChainLink[];
  /** 고리 하나에만 자리가 없을 때 그 고리의 자리로 쓴다(모델이 자리를 사슬 맨 위에 둔 경우). */
  readonly eventId?: string; readonly at?: { readonly x: number; readonly y: number };
}

function trig(page: Obj): string {
  const t = page.trigger;
  return typeof t === "string" ? t : String((t as Obj | undefined)?.kind ?? "action");
}
const say = (lines: readonly string[] | undefined): Obj[] => (lines ?? []).filter((l) => l.trim()).map((body) => ({ kind: "text", body }));

/** 싸우는 고리: 전투 뒤 이긴 갈래에서만 뒤 명령(보상·엔딩)이 이어진다 — 승리 갈래 밖 진행은 출하 검사(blueprint-battle-bypass)가 막는다. */
const afterBattle = (link: ChainLink, then: Obj[]): Obj[] => (link.battle
  ? [{ kind: "battleProcessing", troopId: link.battle.troopId, canEscape: false, canLose: false },
    { kind: "fork", condition: { kind: "battleResult", result: "victory" }, then: [...afterWinLines(link.battle.winLines, link.speaker), ...then] }]
  : then);

/** 맵을 고칠 사본 — before 스냅숏과 공유하지 않게 맵 하나만 깊게 복사한다. */
function ownMap(run: BuildRun, mapId: string): GameMap | undefined {
  const project = run.ctx.project;
  const map = project.maps[mapId];
  if (!map) return undefined;
  const copy = structuredClone(map);
  run.ctx.project = { ...project, maps: { ...project.maps, [mapId]: copy } } as Project;
  return copy;
}

function reachFrom(project: Project, map: GameMap, blocked: ReadonlySet<string>, open?: string): Map<string, string | null> | null {
  const anchors = playerAnchors(project, map).filter((a) => !blocked.has(`${a.x},${a.y}`));
  if (!anchors.length) return null;
  const parent = new Map<string, string | null>(anchors.map((a) => [`${a.x},${a.y}`, null]));
  const queue = [...anchors];
  for (let i = 0; i < queue.length; i += 1) {
    const c = queue[i]!;
    for (const [dx, dy] of STEPS) {
      const x = c.x + dx, y = c.y + dy, key = `${x},${y}`;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height || parent.has(key) || blocked.has(key)) continue;
      // 열린 문(open): 문 이벤트가 칸을 막고 있어도 열린 뒤에는 지나간다고 본다.
      if (!canMove(project, map, c.x, c.y, x, y) && key !== open && `${c.x},${c.y}` !== open) continue;
      parent.set(key, `${c.x},${c.y}`);
      queue.push({ x, y });
    }
  }
  return parent;
}
const pt = (key: string) => { const [x, y] = key.split(",").map(Number); return { x: x!, y: y! }; };

/** 한 칸 막으면 시작에서 닿는 칸이 줄어드는 좁은 목(양옆 또는 위아래가 막힌 통로 칸) — cut = 그 칸을 막으면 끊기는 칸 수(4칸 이상만). */
function chokepoints(project: Project, map: GameMap, blocked: ReadonlySet<string>): { x: number; y: number; cut: number }[] {
  const base = reachFrom(project, map, blocked);
  if (!base) return [];
  const pass = (x: number, y: number) => x >= 0 && y >= 0 && x < map.width && y < map.height && isPassable(project, map, x, y);
  const out: { x: number; y: number; cut: number }[] = [];
  for (const key of base.keys()) {
    const c = pt(key);
    const ns = pass(c.x, c.y - 1) && pass(c.x, c.y + 1) && !pass(c.x - 1, c.y) && !pass(c.x + 1, c.y);
    const ew = pass(c.x - 1, c.y) && pass(c.x + 1, c.y) && !pass(c.x, c.y - 1) && !pass(c.x, c.y + 1);
    if (!ns && !ew) continue;
    const without = reachFrom(project, map, new Set([...blocked, key]));
    const cut = without ? base.size - without.size - 1 : 0;
    if (cut >= 4) out.push({ ...c, cut });
  }
  return out;
}

/**
 * 잠긴 문(eventId) 너머가 문을 거치지 않고 닿으면 그 틈을 막는다. 틈 = 돌아가는 길 위에서 양옆이 막힌 한 칸(벽 틈·좁은 복도).
 * 그 칸에 옆 벽 칸의 타일을 그대로 옮겨 벽으로 만든다(옆에 벽이 없으면 보이지 않는 막이 이벤트). 최대 6군데.
 */
export function sealLockedRoom(run: BuildRun, mapId: string, eventId: string): ContentBuildResult {
  const warnings: string[] = [];
  const base = run.ctx.project.maps[mapId];
  const door = base?.events.find((ev) => ev.id === eventId);
  if (!base || !door) return { ok: false, mapIds: [mapId], summary: `맵 ${mapId} 에 문 이벤트 ${eventId} 가 없다`, warnings, missingArt: [], calls: [] };
  const sealed: string[] = [];
  for (let round = 0; round < 6; round += 1) {
    const project = run.ctx.project;
    const map = project.maps[mapId]!;
    const blocked = new Set<string>([`${door.x},${door.y}`]);
    for (const ev of map.events ?? []) if ((ev.pages ?? []).some((p) => TOUCH.has(trig(p as unknown as Obj)))) blocked.add(`${ev.x},${ev.y}`);
    for (const ev of map.events ?? []) if (ev.id.startsWith("ev_chain_seal_")) blocked.add(`${ev.x},${ev.y}`);
    const parent = reachFrom(project, map, blocked);
    if (!parent) { warnings.push("이 맵에 플레이어가 서는 칸(시작·착지점)이 없어 걸어 볼 수 없다"); break; }
    const pass = (x: number, y: number) => x >= 0 && y >= 0 && x < map.width && y < map.height && isPassable(project, map, x, y);
    const pair = ([[[0, -1], [0, 1]], [[-1, 0], [1, 0]]] as const)
      .map(([a, b]) => [{ x: door.x + a[0], y: door.y + a[1] }, { x: door.x + b[0], y: door.y + b[1] }] as const)
      .find(([a, b]) => pass(a.x, a.y) && pass(b.x, b.y) && parent.has(`${a.x},${a.y}`) && parent.has(`${b.x},${b.y}`));
    if (!pair) break;
    // 문 너머 = 앵커에서 더 멀리 돌아가야 닿는 쪽.
    const depth = (key: string) => { let n = 0; for (let k: string | null | undefined = key; k; k = parent.get(k)) n += 1; return n; };
    const [a, b] = pair;
    const behind = depth(`${a.x},${a.y}`) >= depth(`${b.x},${b.y}`) ? a : b;
    const path: string[] = [];
    for (let k: string | null | undefined = `${behind.x},${behind.y}`; k; k = parent.get(k)) path.push(k);
    // 틈 고르기: 돌아가는 길 위의 한 칸을 막았을 때 (1) 문을 막은 채로는 문 너머에 못 가고 (2) 문을 열면 그 칸 말고는 잃는 칸이 없어야 한다
    // — 문 바로 옆 좁은 칸을 막으면 방 안까지 문에서 끊긴다(첫 시험: 서재 입구 (21,5)를 막을 뻔했다).
    const doorKey = `${door.x},${door.y}`;
    const openReach = reachFrom(project, map, new Set([...blocked].filter((k) => k !== doorKey)), doorKey);
    const openCount = openReach?.size ?? 0;
    let gap: { x: number; y: number; donor?: { x: number; y: number } } | undefined;
    for (const key of path.slice(1, -1)) {
      const c = pt(key);
      const open = STEPS.filter(([dx, dy]) => pass(c.x + dx, c.y + dy));
      if (open.length > 2) continue;
      const trial = new Set([...blocked, key]);
      const closed = reachFrom(project, map, trial);
      if (!closed || closed.has(`${behind.x},${behind.y}`)) continue;
      const withDoor = reachFrom(project, map, new Set([...trial].filter((k) => k !== doorKey)), doorKey);
      if (!withDoor || withDoor.size < openCount - 1) continue;
      const horizontal = open.every(([, dy]) => dy === 0);
      const side = (horizontal ? [[0, -1], [0, 1]] : [[-1, 0], [1, 0]]) as readonly (readonly [number, number])[];
      const donor = [...side, ...STEPS].map(([dx, dy]) => ({ x: c.x + dx, y: c.y + dy })).find((d) => d.x >= 0 && d.y >= 0 && d.x < map.width && d.y < map.height && !pass(d.x, d.y));
      gap = { ...c, ...(donor ? { donor } : {}) };
      break;
    }
    let gaps = gap ? [gap] : [];
    if (!gaps.length) {
      // 한 칸 틈이 없으면(넓게 트인 자리에 문만 세웠다) 문을 지나는 벽 줄을 세운다 — 문 통로와 수직인 줄에서 문 양옆으로 이어진 통행 칸.
      const along = a.x === b.x ? [[1, 0], [-1, 0]] as const : [[0, 1], [0, -1]] as const;
      const line: { x: number; y: number }[] = [];
      for (const [dx, dy] of along) {
        for (let k = 1; k < 12; k += 1) {
          const x = door.x + dx * k, y = door.y + dy * k;
          if (x < 0 || y < 0 || x >= map.width || y >= map.height || !pass(x, y)) break;
          line.push({ x, y });
        }
      }
      const trial = new Set([...blocked, ...line.map((c) => `${c.x},${c.y}`)]);
      const closed = reachFrom(project, map, trial);
      const withDoor = reachFrom(project, map, new Set([...trial].filter((k) => k !== doorKey)), doorKey);
      if (line.length && line.length <= 8 && closed && !closed.has(`${behind.x},${behind.y}`) && withDoor && withDoor.size >= openCount - line.length) {
        gaps = line.map((c) => {
          const donor = [...along, ...STEPS].map(([dx, dy]) => ({ x: c.x + dx, y: c.y + dy })).find((d) => d.x >= 0 && d.y >= 0 && d.x < map.width && d.y < map.height && !pass(d.x, d.y) && !line.some((l) => l.x === d.x && l.y === d.y));
          return { ...c, ...(donor ? { donor } : {}) };
        });
      }
    }
    if (!gaps.length) {
      // 문이 트인 바닥 한가운데 섰다 — 막을 자리가 없다. 막연히 «옮겨라» 대신 옮길 칸을 댄다: 그 칸 하나를 막으면 맵이 둘로 갈리는 좁은 목(양옆이 벽인 통로 칸) 중 문에서 가까운 것.
      // (2026-11-26 variant-remeasure 호러: 32×20 미술관에 선 잠긴 문 둘이 이 거절만 받고, 모델은 수장고 맵을 빼 버렸다.)
      const necks = chokepoints(project, map, blocked).sort((p, q) => Math.abs(p.x - door.x) + Math.abs(p.y - door.y) - (Math.abs(q.x - door.x) + Math.abs(q.y - door.y))).slice(0, 3);
      warnings.push(necks.length
        ? `문 ${eventId}(${door.x},${door.y})는 트인 바닥에 서서 막을 틈이 없다 — 문을 좁은 목으로 옮긴다(move_event): ${necks.map((n) => `(${n.x},${n.y}) 너머 ${n.cut}칸`).join(" · ")}. 옮긴 뒤 이 도구를 다시 부른다. 아니면 잠긴 방을 따로 맵으로 짓고 create_transfer_pair 출입구를 잠근다`
        : `문 ${eventId}(${door.x},${door.y})는 트인 바닥에 서서 막을 틈이 없고, 이 맵에는 한 칸 좁은 목도 없다 — 잠긴 방을 따로 맵으로 짓고(make_place) create_transfer_pair 출입구를 잠근다`);
      break;
    }
    for (const gap of gaps) {
      const donor = gap.donor ?? gaps.find((g) => g.donor)?.donor;
      if (donor) {
        const own = ownMap(run, mapId)!;
        const from = donor.y * own.width + donor.x, to = gap.y * own.width + gap.x;
        for (const layer of [1, 2, 3, 4] as const) setLayerTileAt(own, layer, to, layerTileAt(own, layer, from));
        setShadowAt(own, to, shadowAt(own, from));
      }
      if (!donor || isPassable(run.ctx.project, run.ctx.project.maps[mapId]!, gap.x, gap.y)) {
        // 옆에 벽이 없거나 옮긴 타일이 통행으로 읽히면 보이지 않는 막이 이벤트로 막는다.
        run.call("upsert_event", { mapId, event: { id: `ev_chain_seal_${gap.x}_${gap.y}`, name: "막힌 틈", x: gap.x, y: gap.y, pages: [{ trigger: { kind: "action" }, priority: "same", graphic: {}, conditions: [], commands: [] }] } });
        sealed.push(`(${gap.x},${gap.y}) 막이`);
      } else sealed.push(`(${gap.x},${gap.y}) 벽`);
    }
  }
  const still = (() => {
    const project = run.ctx.project, map = project.maps[mapId]!;
    const blocked = new Set<string>([`${door.x},${door.y}`, ...(map.events ?? []).filter((ev) => ev.id.startsWith("ev_chain_seal_") || (ev.pages ?? []).some((p) => TOUCH.has(trig(p as unknown as Obj)))).map((ev) => `${ev.x},${ev.y}`)]);
    const parent = reachFrom(project, map, blocked);
    if (!parent) return false;
    const pass = (x: number, y: number) => isPassable(project, map, x, y);
    return ([[[0, -1], [0, 1]], [[-1, 0], [1, 0]]] as const).some(([p, q]) => pass(door.x + p[0], door.y + p[1]) && pass(door.x + q[0], door.y + q[1]) && parent.has(`${door.x + p[0]},${door.y + p[1]}`) && parent.has(`${door.x + q[0]},${door.y + q[1]}`));
  })();
  const ok = !still;
  return { ok, mapIds: [mapId], summary: sealed.length ? `잠긴 문 ${eventId} 너머로 가는 다른 길 ${sealed.length}군데를 막았다: ${sealed.join(", ")}${ok ? " — 이제 문으로만 들어간다" : " — 아직 다른 길이 남았다"}` : ok ? `잠긴 문 ${eventId} 너머는 문으로만 들어간다(막을 틈 없음)` : `잠긴 문 ${eventId} 너머로 가는 다른 길을 찾았지만 막을 칸을 못 정했다`, warnings, missingArt: [], calls: [] };
}

/** 사슬 한 번에 짓기. 앞 고리가 만든 것(learn·reward.flag·reward.item)만 뒤 고리의 needs 가 될 수 있다. */
/** 누구나 먼저 쳐 보는 번호(2026-10-25 판정 J63: 1024·1234·0000 금고). 3자리 이상만 본다. */
const COMMON_CODES = new Set(["1024", "2048", "1004", "2580", "1212", "1122", "6969", "1357", "2468", "0123", "9876"]);
export function trivialCode(code: string): boolean {
  if (!/^\d{3,}$/u.test(code)) return false;
  if (COMMON_CODES.has(code)) return true;
  const d = [...code].map(Number);
  if (d.every((x) => x === d[0])) return true;
  const steps = d.slice(1).map((x, i) => x - d[i]!);
  return steps.every((s) => s === 1) || steps.every((s) => s === -1);
}

/**
 * 고르기 자물쇠의 보기 순서(J63: 정답이 늘 첫 보기라 첫 칸만 누르면 풀렸다). 보이는 다섯 칸 안에 정답을 반드시 넣고,
 * 이름에서 나온 고정 해시로 정답 자리를 첫 칸이 아닌 곳에 둔다 — 같은 입력은 늘 같은 순서(재현).
 */
export function shuffledOptions(options: readonly string[], answer: string, seed: string): string[] {
  const others = [...new Set(options.filter((o) => o !== answer))].slice(0, 4);
  if (!others.length) return [answer];
  let h = 7;
  for (const c of seed) h = (h * 31 + c.charCodeAt(0)) | 0;
  h = Math.abs(h);
  const rotated = others.map((_, i) => others[(i + h) % others.length]!);
  const at = 1 + (h % others.length);
  return [...rotated.slice(0, at), answer, ...rotated.slice(at)];
}

/**
 * 집어 간 뒤 다시 조사했을 때의 말. 알게 된 것(깃발 보상 — 일기의 번호·쪽지 글)이면 원래 글을 다시 보여 준다.
 * 왜(2026-10-30 sl1 opus 방탈출 판정 major): 금고 번호 1872 가 적힌 일기를 Enter 연타로 넘기자 다시 조사해도 「더는 볼 것이 없다.」뿐이라
 * 단서를 다시 읽을 수 없었다. 물건 보상(열쇠를 집어 감)은 그대로 「비어 있다」 쪽 말이다.
 */
function pickupDoneLines(link: ChainLink): readonly string[] {
  // 사람: 다시 말을 걸면 했던 말을 한 번 더 들려준다(단서를 다시 들을 수 있게) — 표식 줄로 시작하는 다시 읽기 쪽이다.
  if (link.speaker) return link.doneLines?.length ? link.doneLines : link.lines?.length ? [REREAD_PERSON, ...link.lines] : ["…"];
  const isDefaultEmpty = (l: string) => {
    const t = l.trim();
    return t === "더는 볼 것이 없다" || t === "더는 볼 것이 없다." || t === "비어 있다" || t === "비어 있다.";
  };
  const generic = (lines: readonly string[] | undefined) => !lines?.length || lines.every(isDefaultEmpty);
  if (link.reward?.flag && !link.reward.item && generic(link.doneLines) && link.lines?.length) return [REREAD_THING, ...link.lines];
  return link.doneLines ?? ["비어 있다."];
}

/** 소지품 설명 — 그 물건을 준 사람, 아니면 찾은 곳의 이름. */
const itemSource = (link: ChainLink): string | undefined => {
  const giver = link.speaker?.trim(), spot = link.name?.trim();
  return giver ? `${giver}에게서 받았다.` : spot ? `「${spot}」에서 찾았다.` : undefined;
};

/** 이름 need 를 켜는 스위치 — 사슬이 선언한 「…「need」…」 깃발 중 실제로 어떤 이벤트가 켜는 것, 아니면 이름이 need 인 이벤트가 켜는 스위치(하나뿐일 때). */
function switchFromProject(project: { maps: Record<string, { events: readonly { name?: string; pages?: readonly unknown[] }[] }>; storyFlags?: readonly { kind?: string; targetId?: string; description?: string }[] }, need: string): string | undefined {
  const setBy = (node: unknown, out: Set<string>): void => {
    if (Array.isArray(node)) { for (const n of node) setBy(n, out); return; }
    if (!node || typeof node !== "object") return;
    const o = node as Obj;
    if (o.kind === "setSwitch" && typeof o.switchId === "string" && o.value !== false) out.add(o.switchId);
    for (const v of Object.values(o)) if (v && typeof v === "object") setBy(v, out);
  };
  const all = new Set<string>();
  const byName = new Set<string>();
  for (const map of Object.values(project.maps ?? {})) for (const ev of map.events ?? []) {
    const mine = new Set<string>(); setBy(ev.pages ?? [], mine);
    for (const id of mine) all.add(id);
    if (typeof ev.name === "string" && ev.name.trim() === need.trim()) for (const id of mine) byName.add(id);
  }
  const flagged = (project.storyFlags ?? []).filter((f) => f.kind === "switch" && typeof f.targetId === "string" && all.has(f.targetId) && (f.description ?? "").includes(`「${need}」`));
  if (flagged.length) return flagged[flagged.length - 1]!.targetId;
  return byName.size === 1 ? [...byName][0] : undefined;
}

export function buildPuzzleChain(run: BuildRun, argsIn: ChainArgs): ContentBuildResult {
  let args = argsIn;
  const warnings: string[] = [];
  const eventIds: { mapId: string; eventId: string }[] = [];
  const gives: ({ switchId?: string; itemId?: string } | undefined)[] = [];
  const fail = (summary: string): ContentBuildResult => ({ ok: false, mapIds: [args.mapId], summary, warnings, missingArt: [], calls: [] });
  if (!args.links?.length) return fail("links 가 비었다 — 단서·자물쇠·문을 순서대로 준다");
  // 조건 없는 단서 고리는 무엇에도 기대지 않으니 앞으로 모은다(r10 flash 가 자물쇠를 첫 고리로, 단서를 뒤에 줬다 — 뒤 단서 이름을 needs 로 못 찾았다).
  const freeClue = (l: ChainLink): boolean => l.role === "clue" && !l.needs && !l.needsAny?.length && !l.needsAll?.length && !l.needsCondition?.length;
  const firstOther = args.links.findIndex((l) => !freeClue(l));
  if (firstOther >= 0 && args.links.slice(firstOther).some(freeClue)) {
    args = { ...args, links: [...args.links.filter(freeClue), ...args.links.filter((l) => !freeClue(l))] };
    warnings.push(`조건 없는 단서 고리를 앞으로 모았다(고리 번호는 새 순서) — ${args.links.map((l) => l.role).join(" → ")}`);
  }
  // 번호 고리에 조건이 하나도 없으면 같은 사슬 단서 중 하나라도 본 뒤에 시도하게 한다(단서 없이 답을 맞히는 자물쇠·lockedLines 가 안 나오는 자물쇠를 막는다).
  {
    const clueNames = args.links.filter(freeClue).map((l) => l.learn ?? l.name).filter((n): n is string => typeof n === "string" && !!n.trim());
    if (clueNames.length) args = { ...args, links: args.links.map((l, i) => (l.code && (l.role === "code" || l.role === "ending") && !l.needs && !l.needsAny?.length && !l.needsAll?.length && !l.needsCondition?.length
      ? (warnings.push(`${i + 1}번 고리(${l.role}): 조건이 없어 단서 ${clueNames.map((n) => `「${n}」`).join("·")} 중 하나를 본 뒤 시도하게 했다`), { ...l, needsAny: clueNames })
      : l)) };
  }
  const chainKey = slug(args.name || "chain");
  const have = new Map<string, { kind: "flag"; switchId: string } | { kind: "item"; itemId: string }>();
  const itemId = (name: string, keep?: string, from?: string): string => {
    const db = run.ctx.project.database.items ?? [];
    // 전에 지어 둔 물건이면 이름만 새 이름으로 — 같은 id 를 쓰면 그 물건으로 잠가 둔 문이 그대로 열린다.
    const kept = keep ? db.find((it) => it.id === keep) : undefined;
    if (kept) {
      if (kept.name !== name && !db.some((it) => it.id !== kept.id && it.name === name)) run.call("upsert_item", { item: { id: kept.id, name } });
      return kept.id;
    }
    const found = db.find((it) => it.id === name || it.name === name);
    if (found) return found.id;
    const id = `item_${chainKey}_${slug(name)}`;
    // 소지품 설명도 플레이어가 읽는다 — 어디서 났는지를 이름으로 적는다(사슬 이름·갈래 낱말은 쓰지 않는다).
    const res = run.call("upsert_item", { item: { id, name, description: from ?? "길을 여는 데 쓰는 물건.", price: 0, consumable: false } });
    if (!res.ok) warnings.push(`물건 ${name} 을 만들지 못했다: ${String(res.summary).slice(0, 120)}`);
    return id;
  };
  const isValidSwitchId = (value: string): boolean => {
    if (!value.startsWith("sw_") || value.length <= 3) return false;
    for (let i = 3; i < value.length; i++) {
      const c = value.charCodeAt(i);
      const ok = (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c === 95;
      if (!ok) return false;
    }
    return true;
  };
  const flag = (name: string, description: string, keep?: string): string => {
    const switchId = keep && isValidSwitchId(keep) ? keep : `sw_${chainKey}_${slug(name)}`;
    run.call("declare_story_flag", { action: "declare", id: (switchId === keep ? keep.slice(3) : `${chainKey}-${slug(name)}`).replaceAll("_", "-"), kind: "switch", targetId: switchId, description });
    return switchId;
  };
  const condFor = (need: string | undefined): Obj[] | string => {
    if (!need) return [];
    const got = have.get(need);
    if (!got) {
      // 사슬 밖에서 이미 있는 물건이면 그대로 쓴다.
      const item = (run.ctx.project.database.items ?? []).find((it) => it.id === need || it.name === need);
      if (item) return [{ kind: "item", itemId: item.id, present: true }];
      // 앞서 따로 지은 사슬·이벤트가 켜는 스위치면 그대로 쓴다(2026-11-01 cheap r9 deepseek: 단서를 사슬 하나씩 짓고 자물쇠 사슬의 needs 가 「앞 고리가 만들지 않았다」로 거절됐다).
      const outside = switchFromProject(run.ctx.project, need);
      if (outside) return [{ kind: "switch", switchId: outside, value: true }];
      return `needs "${need}" is not made by an earlier link of this chain, by an existing event of that name that sets a switch, or by an item — use the exact learn / reward name of an earlier link (or put the clue links in this same chain)`;
    }
    return got.kind === "flag" ? [{ kind: "switch", switchId: got.switchId, value: true }] : [{ kind: "item", itemId: got.itemId, present: true }];
  };
  /** 번호·고르기 시도 명령 — 맞으면 onSolve, 틀리면 wrongLines. 틀린 인자면 실패 문장. */
  const codeAttempt = (link: ChainLink, index: number, slot: string, onSolve: () => Obj[]): Obj[] | string => {
    const code = link.code!;
    const leaked = [...(link.lockedLines ?? []), ...(link.wrongLines ?? []), ...(link.doneLines ?? []), ...(link.hintLines ?? [])].find((l) => l.includes(code));
    if (leaked) return `${index + 1}번 고리(${link.role}): 자물쇠 대사에 답 ${code} 이 들어 있다 — 답은 단서 고리의 lines 에만 둔다`;
    if (link.hintAfter !== undefined && !(Number.isInteger(link.hintAfter) && link.hintAfter >= 1 && link.hintAfter <= 9)) return `${index + 1}번 고리(${link.role}): hintAfter 는 1~9 의 정수`;
    if (link.hintAfter && !link.hintLines?.some((l) => l.trim())) return `${index + 1}번 고리(${link.role}): hintAfter 를 주면 hintLines(힌트 대사)도 준다`;
    // 틀린 횟수 세기(2026-11-01 「3번째로 틀렸을 때 힌트」 요청 — 작은 모델이 MV 명령을 손으로 짜다 무너졌다): 한 고리 안에서 지어 준다.
    const wrongFor = (fallback: string): Obj[] => {
      const wrong = say(link.wrongLines ?? [fallback]);
      if (!link.hintAfter) return wrong;
      const counter = `var_${chainKey}_${slot}_wrong`;
      run.call("declare_story_flag", { action: "declare", id: `${chainKey}-wrong-${slot}`, kind: "variable", targetId: counter, description: `${args.name}: 틀린 횟수` });
      return [{ kind: "setVariable", variableId: counter, op: "+=", value: 1 },
        { kind: "fork", condition: { kind: "variable", variableId: counter, op: ">=", value: link.hintAfter }, then: [...wrong, ...say(link.hintLines)], else: wrong }];
    };
    if (link.options?.length) {
      if (!link.options.includes(code)) return `${index + 1}번 고리(${link.role}): options 에 정답 ${code} 이 없다`;
      return [{ kind: "choices", cancelBehavior: "branch", cancelBranch: [], options: shuffledOptions(link.options, code, `${chainKey}:${index}`).map((text) => ({ text, branch: text === code ? onSolve() : wrongFor("…아무 일도 일어나지 않는다.") })) }];
    }
    if (!/^\d{1,8}$/u.test(code)) return `${index + 1}번 고리(${link.role}): 숫자 자물쇠의 code 는 1~8자리 숫자 — 글자 답이면 options 로 고르게 한다`;
    if (trivialCode(code)) return `${index + 1}번 고리(${link.role}): 정답 ${code} 은 아무나 먼저 쳐 보는 번호다(같은 숫자·차례 숫자·1024 같은 흔한 번호) — 단서에서만 알 수 있는 번호(날짜·시계 바늘·책 쪽수를 이은 것)로 바꾼다`;
    const variableId = `var_${chainKey}_${slot}`;
    run.call("declare_story_flag", { action: "declare", id: `${chainKey}-code-${slot}`, kind: "variable", targetId: variableId, description: `${args.name}: 입력한 번호` });
    return [{ kind: "inputNumber", variableId, digits: code.length },
      { kind: "fork", condition: { kind: "variable", variableId, op: "==", value: Number(code) }, then: onSolve(), else: wrongFor("철컥… 맞지 않는다.") }];
  };
  // 고리마다 따로 갖는 스위치·변수(집어 감 · 자물쇠 풀림 · 문 열림 · 입력한 번호 · 틀린 횟수)의 번호는 «이 호출 안의 순번» 이 아니라 그 고리의 것이다.
  // 같은 이름의 사슬은 여러 번에 나눠 지어진다(청사진을 다시 지으면 이미 있는 단계는 두고 새 단계만 온다) — 순번은 호출마다 1 부터라 뒤 호출의 첫 고리가
  // 앞 호출 첫 고리의 «집어 감» 스위치를 같이 썼다: 앞 사람과 말하면 뒤 사람이 이미 «받은 뒤» 대사로 넘어가, 다음 길을 여는 스위치를 영영 켜지 않았다
  // (2026-11-12 Terra 측정 r1-fun: 나디아와 말한 뒤 샘지기 아말이 길을 열지 않아 첫 마을에서 못 나감 — 눈가림 재미 2).
  // 그래서: 이 이벤트만 쓰던 번호가 있으면 그 번호(다시 지어도 같다), 없으면 게임 어디에서도 안 쓰는 번호.
  const slotOwners = new Map<string, Set<string>>();
  const swPrefix = `sw_${chainKey}_`;
  const varPrefix = `var_${chainKey}_`;
  const parseSlotFromId = (id: string): string | undefined => {
    const bare = id.endsWith("_wrong") ? id.slice(0, -"_wrong".length) : id;
    if (bare.startsWith(varPrefix)) {
      const rest = bare.slice(varPrefix.length);
      return rest.length > 0 && [...rest].every((ch) => ch >= "0" && ch <= "9") ? rest : undefined;
    }
    if (!bare.startsWith(swPrefix)) return undefined;
    const rest = bare.slice(swPrefix.length);
    const lastUs = rest.lastIndexOf("_");
    if (lastUs < 0) return undefined;
    const head = rest.slice(0, lastUs);
    const tail = rest.slice(lastUs + 1);
    if (!tail.length || ![...tail].every((ch) => ch >= "0" && ch <= "9")) return undefined;
    if (head === "taken" || head === "door_open" || (head.endsWith("_solved") && head.length > "_solved".length)) return tail;
    return undefined;
  };
  const collectSlots = (node: unknown, evId: string): void => {
    if (Array.isArray(node)) { for (const item of node) collectSlots(item, evId); return; }
    if (!node || typeof node !== "object") return;
    for (const [k, v] of Object.entries(node as Obj)) {
      if ((k === "switchId" || k === "variableId") && typeof v === "string") {
        const slot = parseSlotFromId(v);
        if (slot) slotOwners.set(slot, (slotOwners.get(slot) ?? new Set<string>()).add(evId));
      } else if (v && typeof v === "object") {
        collectSlots(v, evId);
      }
    }
  };
  for (const m of Object.values(run.ctx.project.maps)) for (const ev of m.events ?? []) collectSlots(ev.pages ?? [], ev.id);
  const claimedSlots = new Set<string>();
  const doors: { mapId: string; eventId: string }[] = [];
  const personNotes: string[] = [];
  let endingName = args.name;
  for (let [index, link] of args.links.entries()) {
    // reward.ending{id,name,epilogue} → endingId·reward.lines (r8 flash 가 엔딩을 보상 안에 적었다).
    const re = link.reward?.ending;
    if (re && typeof re === "object") {
      const epi = typeof re.epilogue === "string" ? [re.epilogue] : [...(re.epilogue ?? [])];
      if (re.name) endingName = re.name;
      link = { ...link, endingId: link.endingId ?? re.id, reward: { ...link.reward, ending: undefined, lines: link.reward?.lines?.length ? link.reward.lines : epi } };
    }
    const host = link.sameAs !== undefined ? eventIds[link.sameAs] : undefined;
    if (host) link = { ...link, mapId: host.mapId, eventId: host.eventId, name: undefined, at: undefined };
    const mapId = link.mapId ?? args.mapId;
    const map = run.ctx.project.maps[mapId];
    if (!map) return fail(`${index + 1}번 고리: 맵 ${mapId} 이 없다`);
    // 찾는 차례: eventId → name → 단서 이름·첫 줄에 든 기존 물건 이름(하나뿐일 때) → at 칸.
    // 왜(2026-11-01 cheap r4 flash): 모델이 eventId 를 «desk_clue» 처럼 지어 내고, 거절되자 이름 없이 at 만 짐작해 줘서
    // 이미 있던 「책상」「액자」「화분」 대신 빈 칸에 새 이벤트를 세웠고, 자물쇠 고리는 짐작한 칸의 「액자」에 붙었다.
    const claimedIds = new Set(eventIds.map((e) => e.eventId));
    const free = map.events.filter((ev) => !claimedIds.has(ev.id) && typeof ev.name === "string" && ev.name.trim().length >= 1);
    const byId = link.eventId ? map.events.find((ev) => ev.id === link.eventId) : undefined;
    if (link.eventId && !byId && !link.name && !link.at) {
      const list = free.slice(0, 24).map((ev) => `${ev.id} «${ev.name}» (${ev.x},${ev.y})`).join(", ");
      return fail(`link ${index + 1} (${link.role}): there is no event with id "${link.eventId}" on map ${mapId}. Use one of the existing events (eventId or name): ${list || "none"} — or give at:{x,y} for a new spot.`);
    }
    const byName = link.name ? map.events.find((ev) => ev.name === link.name) : undefined;
    const inferred = (() => {
      if (byId || byName || link.name) return undefined;
      const text = [link.learn ?? "", (link.lines?.[0] ?? "").slice(0, 16)].join(" ");
      const hits = free.filter((ev) => ev.name!.trim().length >= 2 && text.includes(ev.name!.trim()));
      return hits.length === 1 ? hits[0] : undefined;
    })();
    const atEv = link.at ? map.events.find((ev) => ev.x === link.at!.x && ev.y === link.at!.y) : undefined;
    if (!byId && !byName && !inferred && atEv && claimedIds.has(atEv.id)) {
      // 같은 사슬의 앞 고리가 이미 쓴 이벤트를 칸 짐작으로 다시 덮지 않는다(앞 고리의 단서 글이 지워진다).
      const list = free.slice(0, 24).map((ev) => `${ev.id} «${ev.name}» (${ev.x},${ev.y})`).join(", ");
      return fail(`link ${index + 1} (${link.role}): cell (${link.at!.x},${link.at!.y}) is «${atEv.name}», already used by an earlier link of this chain. Give this link its own event — unused events here: ${list || "none"} (eventId or name) — or an empty cell in at.`);
    }
    // 2026-11-01 cheap r8 flash: 자물쇠 고리에 자리를 안 주고 eventId·at·name 을 사슬 맨 위에 세 번 바꿔 줬다 — 세 번 다 거절돼 자물쇠가 끝내 안 지어졌다.
    // 자리 없는 고리가 이 하나뿐이면 맨 위 eventId → at → 맨 위 name 과 같은 이름의 이벤트를 그 고리의 자리로 쓴다.
    const hostless = (l: ChainLink): boolean => !l.eventId && !l.name && !l.at;
    const top = ((): { ev?: (typeof map.events)[number]; at?: { x: number; y: number } } | undefined => {
      if (byId || byName || inferred || atEv || !hostless(link) || args.links.filter(hostless).length !== 1) return undefined;
      const ev = (args.eventId ? map.events.find((e) => e.id === args.eventId) : undefined) ?? (args.at ? map.events.find((e) => e.x === args.at!.x && e.y === args.at!.y) : undefined) ?? map.events.find((e) => e.name === args.name);
      if (ev && !claimedIds.has(ev.id)) return { ev };
      if (!ev && args.at) return { at: args.at };
      return undefined;
    })();
    if (top?.ev) warnings.push(`${index + 1}번 고리(${link.role}): 자리가 없어 사슬 맨 위에 준 자리 「${top.ev.name}」(${top.ev.id}) 를 썼다`);
    if (top?.at) link = { ...link, at: top.at };
    const existing = byId ?? byName ?? inferred ?? atEv ?? top?.ev;
    if (inferred) warnings.push(`${index + 1}번 고리(${link.role}): 이름 없이 받은 고리를 단서 글에 든 기존 이벤트 「${inferred.name}」(${inferred.id}) 에 붙였다${link.at ? ` — 짐작한 칸 (${link.at.x},${link.at.y}) 대신` : ""}`);
    if (!existing && !link.at) {
      const list = free.slice(0, 24).map((ev) => `${ev.id} «${ev.name}» (${ev.x},${ev.y})`).join(", ");
      return fail(`link ${index + 1} (${link.role}): event ${link.eventId ?? link.name ?? "(none given)"} not found on map ${mapId}. Existing events: ${list || "none"} — give one as eventId or name, or give at:{x,y} for a new spot.`);
    }
    // 새 고리 id 는 게임 어디의 이벤트와도 겹치지 않게 — 다시 지을 때 «ev_chain_<이름>_1» 이 이미 있는 다른 고리(그대로 둔 단계)를 덮어썼다
    // (2026-10-29 mt3 flash 방탈출 재빌드: 덧붙인 단서 고리가 「조사 시작」을 지웠다).
    const usedIds = new Set(Object.values(run.ctx.project.maps).flatMap((m) => (m.events ?? []).map((ev) => ev.id)));
    const claimed = new Set(eventIds.map((e) => e.eventId));
    let id = existing?.id ?? `ev_chain_${chainKey}_${index + 1}`;
    for (let n = index + 2; !existing && (usedIds.has(id) || claimed.has(id)); n += 1) id = `ev_chain_${chainKey}_${n}`;
    const ownSlot = [...slotOwners].find(([n, evs]) => evs.size === 1 && evs.has(id) && !claimedSlots.has(n))?.[0];
    let slot = ownSlot ?? String(index + 1);
    for (let n = index + 2; !ownSlot && (slotOwners.has(slot) || claimedSlots.has(slot)); n += 1) slot = String(n);
    claimedSlots.add(slot);
    const look = existing ? structuredClone((existing.pages?.[0] as unknown as Obj | undefined) ?? {}) : {};
    // 그림 없는(투명) 조사 칸은 다가가면 반짝인다 — 새 플레이어가 어디를 조사할지 보이게(2026-10-28 청사진 경로).
    // 「transparent:true」만 있는 그림도 그림 없음이다(sprite·tileId 가 없으면).
    const lookGraphic = (look.graphic as Obj | undefined) ?? {};
    let invisible = !existing || link.relook === true || lookGraphic.transparent === true || (!lookGraphic.sprite && !lookGraphic.appearanceId && !(typeof lookGraphic.tileId === "number" && lookGraphic.tileId > 0));
    // 이름이 사람(직함·호칭)이면 반짝이 칸 대신 공용 캐릭터 칩을 붙인다(2026-10-28 standin joseon 「주모」「포졸」「종사관」).
    const personName = link.name ?? (existing as { name?: string } | undefined)?.name;
    // 싸우는 고리는 다시 지을 때도 상대의 그림을 다시 맞춘다(앞선 빌드가 세운 다른 그림이 남지 않게).
    if (link.graphic && (invisible || link.battle)) { look.graphic = { ...link.graphic }; invisible = false; }
    if (invisible && (link.person || isPersonName(personName))) {
      const person = personGraphicFor(run.ctx.project, map, link.person ?? personName!, link.looks);
      if (person) { look.graphic = person.graphic; invisible = false; personNotes.push(`${personName} → 「${person.label}」`); }
    }
    const basePage = (extra: Obj): Obj => ({ trigger: look.trigger ?? { kind: "action" }, priority: look.priority ?? "same", graphic: look.graphic ?? (link.thing && invisible ? { transparent: true } : {}), ...(look.movement ? { movement: look.movement } : {}), ...(look.animationType ? { animationType: look.animationType } : {}), ...(invisible && !link.onArt ? { nearSparkle: { radius: 2 } } : (look.nearSparkle ? { nearSparkle: look.nearSparkle } : {})), conditions: [], ...extra });
    const need = link.needsCondition?.length ? link.needsCondition.map((c) => ({ ...c })) : condFor(link.needs);
    if (typeof need === "string") return fail(`${index + 1}번 고리: ${need}`);
    // needsAll: 전부 — 페이지 조건으로 더한다(r8 flash 가 needsAll 을 줬는데 무시돼 단서 없이도 번호를 넣을 수 있었다).
    for (const n of link.needsAll ?? []) { if (n === link.needs) continue; const c = condFor(n); if (typeof c === "string") return fail(`${index + 1}번 고리: ${c}`); need.push(...c); }
    // needsAny: 단서 중 하나라도 봤으면 시도, 하나도 없으면 lockedLines — 페이지 조건이 아니라 분기로(any 조건).
    let anyOf: Obj[] | undefined;
    if (link.needsAny?.length && (link.role === "code" || link.role === "ending")) {
      const parts: Obj[] = [];
      for (const n of link.needsAny) { const c = condFor(n); if (typeof c === "string") return fail(`${index + 1}번 고리: ${c}`); parts.push(...c); }
      anyOf = parts;
    }
    const gated = (body: Obj[], locked: string): Obj[] => (anyOf ? [{ kind: "fork", condition: { kind: "any", conditions: anyOf }, then: body, else: say(link.lockedLines ?? [locked]) }] : body);
    const pages: Obj[] = [];
    let gave: { switchId?: string; itemId?: string } | undefined;
    const rewardCmds = (): Obj[] => {
      const out: Obj[] = [...say(link.reward?.lines)];
      if (link.reward?.item) { const it = itemId(link.reward.item, link.reward.itemId, link.reward.note ?? itemSource(link)); gave = { ...gave, itemId: it }; have.set(link.reward.item, { kind: "item", itemId: it }); out.push({ kind: "changeItem", itemId: it, op: "+=", amount: 1 }); if (!link.reward.lines?.length) out.push({ kind: "text", body: `『${link.reward.item}』${josa(link.reward.item, "을/를")} 얻었다.` }); }
      if (link.reward?.flag) { const sw = flag(link.reward.flag, `${args.name}: ${link.reward.flag}`, link.reward.switchId); gave = { ...gave, switchId: sw }; have.set(link.reward.flag, { kind: "flag", switchId: sw }); out.push({ kind: "setSwitch", switchId: sw, value: true }); }
      return out;
    };
    if (link.role === "clue") {
      // learn 은 이름표일 뿐 — 없으면 고리 이름·이벤트 이름으로 단다(2026-11-01 cheap r9 deepseek 가 learn 없이 두 번 거절됐다).
      // 뒤 고리의 needs 가 learn 대신 고리 이름·이벤트 이름을 써도 같은 스위치를 찾게 셋 다 등록한다.
      const learn = link.learn ?? link.name ?? (typeof existing?.name === "string" && existing.name.trim() ? existing.name : `clue ${index + 1}`);
      if (!link.learn) warnings.push(`${index + 1}번 고리(clue): learn 이 없어 「${learn}」 로 달았다`);
      const sw = flag(learn, `${args.name}: 단서 「${learn}」 를 읽음`);
      if (need.length) pages.push(basePage({ commands: say(link.lockedLines ?? ["아직 무엇인지 알 수 없다."]) }));
      pages.push(basePage({ conditions: need, commands: [...say(link.lines), { kind: "setSwitch", switchId: sw, value: true }] }));
      for (const key of [learn, link.name, existing?.name]) if (typeof key === "string" && key.trim() && !have.has(key)) have.set(key, { kind: "flag", switchId: sw });
    } else if (link.role === "code") {
      if (!link.code) return fail(`${index + 1}번 고리(code): code(정답)가 없다`);
      if (!link.needs && !link.needsAll?.length && !link.needsAny?.length && !link.needsCondition?.length) warnings.push(`${index + 1}번 고리(code): needs 가 없어 단서 없이 답을 맞힐 수 있다 — 단서 고리의 learn 이름을 needs 로 준다`);
      const solved = flag(`${slug(link.code)}_solved_${slot}`, `${args.name}: 자물쇠 풀림`);
      const attempt = codeAttempt(link, index, slot, () => [...rewardCmds(), { kind: "setSwitch", switchId: solved, value: true }]);
      if (typeof attempt === "string") return fail(attempt);
      if (!anyOf) pages.push(basePage({ commands: say(link.lockedLines ?? ["자물쇠가 걸려 있다. 무엇을 맞춰야 하는지 아직 모르겠다."]) }));
      pages.push(basePage({ conditions: need, commands: gated([...say(link.lines), ...attempt], "자물쇠가 걸려 있다. 무엇을 맞춰야 하는지 아직 모르겠다.") }));
      // A transparent acknowledgement stays walkable if a later layout edit removes its supporting prop.
      const passableAck = invisible && trig(look) === "action" && !link.opens
        && !isDoorName(existing?.name ?? link.name ?? "") && !(existing && hasTransfer(existing));
      pages.push(basePage({ ...(passableAck ? { priority: "below" } : {}), conditions: [{ kind: "switch", switchId: solved, value: true }], commands: say(link.doneLines ?? ["이미 열려 있다."]) }));
      // 뒤 고리(문)가 needs 에 이 고리의 learn·이름을 쓰면 「풀림」 스위치로 잇는다(r9 deepseek: learn:"자물쇠가 풀렸다" 를 문이 needs 로 썼는데 거절).
      for (const key of [link.learn, link.name, existing?.name]) if (typeof key === "string" && key.trim() && !have.has(key)) have.set(key, { kind: "flag", switchId: solved });
    } else if (link.role === "pickup") {
      if (!link.reward?.item && !link.reward?.flag) return fail(`${index + 1}번 고리(pickup): reward.item 또는 reward.flag 가 없다`);
      const taken = flag(`taken_${slot}`, `${args.name}: 집어 감`);
      const speak = (lines: readonly string[] | undefined): Obj[] => sayAs(lines, link.speaker);
      const finish = (): Obj[] => [...rewardCmds(), { kind: "setSwitch", switchId: taken, value: true }];
      // 고르기: 고른 것마다 스위치가 켜지고 그 대사가 나온다. 보상(다음 단계를 여는 것)은 어느 것을 골라도 받는다 — 길은 안 끊기고 뒤가 달라진다.
      const body: Obj[] = link.choice?.options.length
        ? [{ kind: "choices", cancelBehavior: "branch", cancelBranch: [], options: link.choice.options.map((o) => {
          const sw = flag(o.flag, `${args.name}: 고름 「${o.text}」`);
          have.set(o.flag, { kind: "flag", switchId: sw });
          return { text: o.text, branch: [...speak(o.lines), { kind: "setSwitch", switchId: sw, value: true }, ...finish()] };
        }) }]
        : finish();
      if (need.length) pages.push(basePage({ commands: speak(link.lockedLines ?? ["지금은 손댈 수 없다."]) }));
      pages.push(basePage({ conditions: need, commands: [...speak(link.lines), ...afterBattle(link, body)] }));
      // 쓰러뜨린 몬스터는 그 승리 스위치로 맵에서 걷힌다(그림 없음 · 밟고 지나감 · 눌러도 아무 일 없음) — 사람은 남아 뒷말을 한다.
      pages.push(link.battle?.leaves
        ? { trigger: { kind: "action" }, priority: "below", graphic: { transparent: true }, conditions: [{ kind: "switch", switchId: taken, value: true }], commands: [] }
        : basePage({ conditions: [{ kind: "switch", switchId: taken, value: true }], commands: speak(pickupDoneLines(link)) }));
    } else if (link.role === "door") {
      if (!need.length) return fail(`${index + 1}번 고리(door): needs(열쇠 물건 이름 또는 깃발)가 없다`);
      const opened = flag(`door_open_${slot}`, `${args.name}: 문 열림`);
      const findTransfer = (node: unknown): Obj | undefined => {
        if (Array.isArray(node)) { for (const item of node) { const hit = findTransfer(item); if (hit) return hit; } return undefined; }
        if (!node || typeof node !== "object") return undefined;
        const obj = node as Obj;
        if (obj.kind === "transfer") return structuredClone(obj);
        for (const v of Object.values(obj)) {
          if (v && typeof v === "object") { const hit = findTransfer(v); if (hit) return hit; }
        }
        return undefined;
      };
      const transfer = existing ? findTransfer(existing.pages ?? []) : undefined;
      const go = transfer ? [transfer] : [];
      pages.push(basePage({ priority: "same", commands: say(link.lockedLines ?? ["굳게 잠겨 있다."]) }));
      pages.push(basePage({ priority: "same", conditions: need, commands: [...say(link.lines ?? ["열쇠를 넣고 돌리자 문이 열렸다."]), ...rewardCmds(), { kind: "setSwitch", switchId: opened, value: true }, ...go] }));
      pages.push(basePage({ priority: go.length ? "below" : "below", trigger: go.length ? { kind: "playerTouch" } : (look.trigger ?? { kind: "action" }), graphic: go.length ? look.graphic ?? {} : {}, conditions: [{ kind: "switch", switchId: opened, value: true }], commands: go.length ? go : say(link.doneLines ?? []) }));
      doors.push({ mapId, eventId: id });
    } else if (link.role === "ending") {
      // endingId 가 없으면 엔딩이 하나뿐일 때 그것을, 없으면 사슬 이름으로 하나 만든다 — 2026-11-01 cheap r4 flash 가 「endingId 가 없다」로
      // 사슬 전체를 한 번 날렸고, r6 deepseek 은 ending 대신 code 고리로 스위치만 켜고 엔딩 없이 끝났다.
      let endingId = link.endingId;
      const endings = (run.ctx.project.endings ?? []) as { id: string }[];
      // 준 endingId 가 아직 없으면(define_ending 이 거절됐거나 안 불렀다) 그 id 로 만든다 — 없는 id 의 triggerEnding 은 무결성 검사가 사슬 전체를 거절했다(r6 flash).
      if (!endingId || !endings.some((e) => e.id === endingId)) {
        if (!endingId && endings.length === 1) endingId = endings[0]!.id;
        else {
          endingId = endingId ?? `ending_${chainKey}`;
          if (!endings.some((e) => e.id === endingId)) {
            const made = run.call("define_ending", { id: endingId, name: endingName, conditions: [], epilogue: (link.reward?.lines ?? []).filter((l) => l.trim()).map((text) => ({ kind: "say", text })) });
            if (!made.ok) return fail(`link ${index + 1} (ending): no endingId given and making one failed: ${String(made.summary).slice(0, 200)}`);
            warnings.push(`${index + 1}번 고리(ending): endingId 가 없어 엔딩 「${endingName}」(${endingId})를 만들었다`);
          }
        }
      }
      const speak = (lines: readonly string[] | undefined): Obj[] => sayAs(lines, link.speaker);
      if (need.length) pages.push(basePage({ commands: speak(link.lockedLines ?? ["아직 할 수 없다."]) }));
      // 마지막 단계가 고르기면 여기서 고른다 — 고른 것의 스위치를 먼저 선언해야 아래 결말 갈래(variants)가 그 스위치를 읽는다.
      const picks = (link.code ? [] : link.choice?.options ?? []).map((o) => {
        const sw = flag(o.flag, `${args.name}: 고름 「${o.text}」`);
        have.set(o.flag, { kind: "flag", switchId: sw });
        return { ...o, sw };
      });
      // 고른 것에 따라 달라지는 결말 줄 — 엔딩을 부르기 바로 앞에.
      const closing: Obj[] = [...say(link.closeLines), ...(link.variants ?? []).flatMap((v) => { const c = condFor(v.needs); return typeof c === "string" || c.length !== 1 ? [] : [{ kind: "fork", condition: c[0], then: say(v.lines) }]; }), { kind: "triggerEnding", endingId }];
      // code 가 있으면 번호를 맞혀야 엔딩(2026-10-28 mt3 flash 방탈출: 「비밀번호 입력」 단계가 조사만으로 엔딩을 불렀다).
      const attempt = link.code ? codeAttempt(link, index, slot, () => [...say(link.reward?.lines), ...closing])
        : picks.length ? [{ kind: "choices", cancelBehavior: "branch", cancelBranch: [], options: picks.map((o) => ({ text: o.text, branch: [...speak(o.lines), { kind: "setSwitch", switchId: o.sw, value: true }, ...closing] })) }]
        : closing;
      if (typeof attempt === "string") return fail(attempt);
      pages.push(basePage({ conditions: need, commands: gated([...speak(link.lines), ...afterBattle(link, attempt)], "아직 할 수 없다.") }));
    }
    const written = host && existing ? joinPersonPages((existing.pages ?? []) as unknown as Obj[], pages, need.length > 0) : pages;
    const res = run.call("upsert_event", { mapId, replacePages: true, event: { id, ...(existing ? {} : { name: link.name ?? `${args.name} ${index + 1}`, x: link.at!.x, y: link.at!.y }), pages: written } });
    if (!res.ok) return fail(`${index + 1}번 고리 이벤트를 쓰지 못했다: ${String(res.summary).slice(0, 300)}`);
    eventIds.push({ mapId, eventId: id });
    gives.push(gave);
  }
  // 걸어 가서 말을 걸 수 있는 자리인가(2026-10-28 mt2 deepseek: 모델이 준 칸의 쪽지가 한 칸 통로를 막아 자물쇠에 못 갔다).
  // 막힌 고리·길목을 막는 고리는 가까운 닿는 칸으로 옮기고, 문 이름 고리는 그림 문 칸에 붙인다. 문 막기(seal) 전에 한다.
  const reachNotes: string[] = [], missingArt: string[] = [];
  for (const mapId of [...new Set(eventIds.map((e) => e.mapId))]) {
    // 막다른 남쪽 출구는 메우고 문 고리를 북벽 문 그림으로(exitDress) — 자리 고치기 전에 해야 문이 그 그림 칸에 붙는다.
    const exits = dressInteriorExits(run, mapId);
    if (exits.notes.length) reachNotes.push(`출구 마감: ${exits.notes.join(" / ")}`);
    const fixed = repairEventReach(run, mapId, eventIds.filter((e) => e.mapId === mapId).map((e) => e.eventId), undefined, new Set(eventIds.filter((_, i) => args.links[i]?.thing === "find").map((e) => e.eventId)), new Map(eventIds.flatMap((e, i) => (args.links[i]?.opens ? [[e.eventId, args.links[i]!.opens!] as const] : []))));
    if (fixed.moved.length) reachNotes.push(`닿게 옮김: ${fixed.moved.join(", ")}`);
    for (const s of fixed.stuck) warnings.push(`걸어 가서 조사할 자리를 못 찾았다: ${s}`);
  }
  // 자리는 위 repairEventReach 가 정한다(정본). 여기서는 그 자리에서 조사할 물건이 그림으로 보이게만 한다(일기장·편지 → 바로 옆 책상 윗면 탁상 물건)
  // — 이벤트를 옮기지 않는다. 칩 그림 사물(문·상자)은 조사할 때 돌아서지 않게.
  // 그림 없는 조사 칸이 빈 바닥에 서서 보이지 않는 벽이 되면 옆 가구로 붙이거나·소품을 세우거나·발밑으로 내린다(examineSpot, 2026-10-29 flash).
  for (const [i, e] of eventIds.entries()) {
    fixObjectSheetFacing(run, e.mapId, e.eventId);
    const link = args.links[i];
    const settled = link?.role === "door" ? [] : settleExamineSpot(run, e.mapId, e.eventId, examineHint(link?.role, [link?.reward?.item]));
    if (settled.length) reachNotes.push(`조사 칸: ${settled.join(", ")}`);
    else { const shown = showExaminedThing(run, e.mapId, e.eventId); if (shown) warnings.push(shown); }
    // 단계가 쓰게 하는 물건은 맨바닥에 남기지 않는다 — 가장 가까운 그림에 앉히고, 그 이름의 그림이 아니면 «없는 그림» 으로 적는다.
    const seated: ReturnType<typeof settleStepThing> = link?.thing && link.role !== "door" ? settleStepThing(run, e.mapId, e.eventId, link.thing === "find", !!link.opens) : {};
    if (seated.note) reachNotes.push(seated.note);
    if (seated.gap) missingArt.push(seated.gap);
    // 그래도 보이지 않는 조사 칸(맨바닥 · 큰 그림의 한 칸 · 단계 물건이 앉은 이름 다른 그림)은 늘 빛나게 — 경로가 거쳐야 하는 것은 화면에 보여야 한다.
    const lit = link?.role === "door" ? undefined : lightUnseenThing(run, e.mapId, e.eventId, !!link?.thing);
    if (lit) reachNotes.push(lit);
  }
  // 답이 단서에 실제로 적혀 있는가.
  for (const link of args.links) if ((link.role === "code" || link.role === "ending") && link.code && !args.links.some((l) => l !== link && [...(l.lines ?? []), ...(l.reward?.lines ?? []), ...(l.doneLines ?? [])].some((line) => line.includes(link.code!))) && !codeInClues(link.code, args.links.filter((l) => l !== link).map((l) => [...(l.lines ?? []), ...(l.reward?.lines ?? [])]))) warnings.push(`정답 ${link.code} 이 어느 단서 lines 에도 없다 — 플레이어가 답을 알 길이 없다`);
  const seals = doors.filter((d) => args.links.find((l) => (l.eventId ?? "") === d.eventId)?.seal !== false).map((d) => sealLockedRoom(run, d.mapId, d.eventId));
  for (const s of seals) if (!s.ok) warnings.push(s.summary);
  const sealNote = `${reachNotes.length ? ` ${reachNotes.join(" / ")}.` : ""}${seals.length ? ` ${seals.map((s) => s.summary).join(" / ")}` : ""}`;
  return { ok: true, mapIds: [...new Set(eventIds.map((e) => e.mapId))], eventIds, gives, summary: `퍼즐 사슬 「${args.name}」 ${args.links.length}고리를 지었다(${args.links.map((l) => l.role).join(" → ")}).${personNotes.length ? ` 사람 그림: ${personNotes.join(", ")}.` : ""}${sealNote}`, warnings, missingArt, calls: [] };
}
