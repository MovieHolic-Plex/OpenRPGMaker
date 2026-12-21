import { describe, expect, it } from "vitest";
import { findActionableEventAt, findActionEventAcrossCounter, hasActionableBehavior, isTalkableAcrossCounter } from "@/player/counterActionTarget";
import { counterApproachCells, isCounterTalkablePage } from "@/project/counterTiles";
import type { GameEvent, GameMap, PassFlag, Project, TileAiMetadata, TilesetDef } from "@/project/types";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes";

const OPEN: PassFlag = { up: true, down: true, left: true, right: true };
const SHUT: PassFlag = { up: false, down: false, left: false, right: false };
const SPRITE = { type: "bundled" as const, id: "tex_easyrpg_charset_people1" };
const OBJECT1 = { type: "bundled" as const, id: "tex_easyrpg_charset_object1" };
const OBJECT2 = { type: "bundled" as const, id: "tex_easyrpg_charset_object2" };

function buildWorld(events: GameEvent[], counterRows: readonly number[] = [2], overhangRows: readonly number[] = [1]) {
  const meta = (label: string): TileAiMetadata => ({ label, description: "", role: "furniture" });
  const tileset = {
    id: "ts1",
    name: "ts1",
    image: { type: "bundled", id: "x" },
    tileSize: 16,
    tilesPerRow: 8,
    count: 3,
    passability: [OPEN, SHUT, OPEN],
    priority: ["lower", "upper", "upper"],
    terrain: [0, 0, 0],
    tileMeta: [meta("바닥"), meta("나무 탁자 2×1 (0,0)"), meta("나무 탁자 2×1 (0,-1)")],
  } as TilesetDef;
  const w = 5, h = 6;
  const lowerTiles = new Array<number>(w * h).fill(0);
  const upperTiles = new Array<number>(w * h).fill(-1);
  for (const r of counterRows) for (let x = 0; x < w; x++) upperTiles[r * w + x] = 1;
  for (const r of overhangRows) for (let x = 0; x < w; x++) upperTiles[r * w + x] = 2;
  const map = { id: "m1", name: "shop", tilesetId: "ts1", width: w, height: h, lowerTiles, upperTiles, events } as unknown as GameMap;
  const project = { maps: { m1: map }, tilesets: { ts1: tileset } } as unknown as Project;
  const session = { currentMapId: "m1", switches: {}, variables: {}, selfSwitches: {} } as unknown as PlaySessionLike;
  return { project, map, session };
}

function npcEvent(id: string, x: number, y: number, overrides: Partial<NonNullable<GameEvent["pages"]>[number]> = {}): GameEvent {
  return {
    id,
    name: id,
    x,
    y,
    trigger: { kind: "action" },
    commands: [],
    pages: [{
      id: `${id}_p0`,
      conditions: [],
      trigger: { kind: "action" },
      priority: "same",
      overlapForbidden: true,
      animationType: "normal",
      movement: { type: "fixed", speed: 3, frequency: 3 },
      graphic: { sprite: SPRITE, direction: "down", pattern: 0, transparent: false },
      commands: [{ kind: "text", speaker: "주인", body: "어서 오세요." }],
      ...overrides,
    }],
  } as unknown as GameEvent;
}

describe("counterActionTarget", () => {
  it("reaches a shopkeeper standing north of a 2-row counter overhang and ignores hiding/pushable/travel/empty events", () => {
    const keeper = npcEvent("keeper", 2, 0);
    const hiding = npcEvent("barrel", 1, 1, { interaction: { kind: "hiding", hideMode: "inside" } as never });
    const pushable = npcEvent("crate", 3, 1, { interaction: { kind: "pushable" } as never });
    const door = npcEvent("door", 4, 1, { commands: [{ kind: "transfer", mapId: "m2", x: 1, y: 1, direction: "retain", fade: "black" }] as never });
    const { project, map, session } = buildWorld([keeper, hiding, pushable, door]);
    const scene = { map, session, eventPositions: {} };

    expect(findActionEventAcrossCounter(scene, project, 2, 2, { x: 0, y: -1 })?.event.id).toBe("keeper");
    expect(findActionEventAcrossCounter(scene, project, 1, 2, { x: 0, y: -1 })).toBeUndefined();
    expect(findActionEventAcrossCounter(scene, project, 3, 2, { x: 0, y: -1 })).toBeUndefined();
    expect(findActionEventAcrossCounter(scene, project, 4, 2, { x: 0, y: -1 })).toBeUndefined();
  });

  it("finds a visible NPC even when a transparent marker or empty event shares the same tile", () => {
    const marker = npcEvent("marker", 2, 1, { graphic: { direction: "down", pattern: 0, transparent: true }, commands: [] });
    const keeper = npcEvent("keeper", 2, 1);
    const { project, map, session } = buildWorld([marker, keeper]);
    const scene = { map, session, eventPositions: {} };

    const hit = findActionEventAcrossCounter(scene, project, 2, 2, { x: 0, y: -1 });
    expect(hit?.event.id).toBe("keeper");
    expect(isTalkableAcrossCounter(hit)).toBe(true);
    expect(hasActionableBehavior(hit)).toBe(true);
  });

  it("does not pierce through a blocking non-talkable event sitting on the middle counter tile", () => {
    const blocker = npcEvent("blocker", 2, 2, { commands: [] });
    const farNpc = npcEvent("far", 2, 1);
    const { project, map, session } = buildWorld([blocker, farNpc], [2, 3], []);
    const scene = { map, session, eventPositions: {} };

    // 정면(2,3) 카운터 → 중간(2,2) 카운터에 막힌 비대화 이벤트 → (2,1)까지 뚫지 않는다.
    expect(findActionEventAcrossCounter(scene, project, 2, 3, { x: 0, y: -1 })).toBeUndefined();
  });

  it("still catches a shopkeeper who just stepped off the counter-back cell", () => {
    const keeper = npcEvent("keeper", 3, 1);
    const { project, map, session } = buildWorld([keeper]);
    const scene = {
      map,
      session,
      eventPositions: { keeper: { x: 3, y: 1 } },
      autonomousNPCs: new Map([["keeper", { activeMove: { fromX: 2, fromY: 1, toX: 3, toY: 1 } as never }]]),
    };

    expect(findActionEventAcrossCounter(scene, project, 2, 2, { x: 0, y: -1 })?.event.id).toBe("keeper");
  });

  it("blocks chests/levers (object1/object2 without speaker) and interactive propId across counters", () => {
    const chest = npcEvent("chest", 1, 1, { graphic: { sprite: OBJECT1, direction: "down", pattern: 6, transparent: false }, commands: [{ kind: "text", body: "보물상자를 열었다" }] });
    const lever = npcEvent("lever", 2, 1, { graphic: { sprite: OBJECT2, direction: "down", pattern: 0, transparent: false }, commands: [{ kind: "text", body: "레버를 당겼다" }] });
    const jar = npcEvent("jar", 3, 1, { interaction: { kind: "search", propId: "water-jug-smash" } as never, commands: [{ kind: "text", body: "항아리를 깼다" }] });
    const { project, map, session } = buildWorld([chest, lever, jar]);
    const scene = { map, session, eventPositions: {} };

    expect(findActionEventAcrossCounter(scene, project, 1, 2, { x: 0, y: -1 })).toBeUndefined();
    expect(findActionEventAcrossCounter(scene, project, 2, 2, { x: 0, y: -1 })).toBeUndefined();
    expect(findActionEventAcrossCounter(scene, project, 3, 2, { x: 0, y: -1 })).toBeUndefined();
  });

  it("picks the actionable event on a front cell even when an empty marker precedes it", () => {
    const emptyFront = npcEvent("empty_front", 2, 2, { graphic: { direction: "down", pattern: 0, transparent: true }, commands: [] });
    const realLedger = npcEvent("real_ledger", 2, 2, { graphic: { direction: "down", pattern: 0, transparent: true }, commands: [{ kind: "text", body: "장부다" }] });
    const { project, map, session } = buildWorld([emptyFront, realLedger]);
    const scene = { map, session, eventPositions: {} };

    expect(findActionableEventAt(scene, project, 2, 2)?.event.id).toBe("real_ledger");
  });

  it("blocks talking across a counter when relief elevation differs", () => {
    const keeper = npcEvent("cliffNpc", 2, 1);
    const { project, map, session } = buildWorld([keeper]);
    const levels = new Array<number>(map.width * map.height).fill(0);
    for (let x = 0; x < map.width; x++) levels[1 * map.width + x] = 2;
    map.relief = { width: map.width, height: map.height, levels };
    const scene = { map, session, eventPositions: {} };

    expect(findActionEventAcrossCounter(scene, project, 2, 2, { x: 0, y: -1 })).toBeUndefined();
  });

  it("keeps NPCs with nested fork dialogue + transfer eligible across counters while excluding hiding pages and blocked counter cells", () => {
    const forkSpeaker = npcEvent("fork_guide", 2, 1, {
      commands: [
        {
          kind: "fork",
          condition: { kind: "switch", switchId: "s1", value: true },
          then: [{ kind: "text", speaker: "안내원", body: "지금 이동할까요?" }],
          else: [{ kind: "text", speaker: "안내원", body: "먼저 안내를 들으세요." }],
        },
        { kind: "transfer", mapId: "m2", x: 1, y: 1, dir: "down" },
      ],
    });
    const hidingEv = npcEvent("closet", 3, 1, {
      interaction: { kind: "hiding" } as never,
      commands: [{ kind: "text", body: "숨기" }],
    });
    const { project, map, session } = buildWorld([forkSpeaker, hidingEv]);
    const scene = { map, session, eventPositions: {} };

    const reached = findActionEventAcrossCounter(scene, project, 2, 2, { x: 0, y: -1 });
    expect(reached?.event.id).toBe("fork_guide");
    expect(isTalkableAcrossCounter(reached)).toBe(true);
    expect(isCounterTalkablePage(forkSpeaker.pages?.[0])).toBe(true);
    expect(isCounterTalkablePage(hidingEv.pages?.[0])).toBe(false);

    const { project: twoRowProj, map: twoRowMap } = buildWorld([forkSpeaker], [2, 3], []);
    const twoRowTileset = twoRowProj.tilesets[twoRowMap.tilesetId];
    const unblocked = counterApproachCells(twoRowTileset, twoRowMap, { x: 2, y: 1 });
    expect(unblocked.some((spot) => spot.x === 2 && spot.y === 3 && spot.face === "up")).toBe(true);
    expect(unblocked.some((spot) => spot.x === 2 && spot.y === 4 && spot.face === "up")).toBe(true);
    // (2,2) 에 막힘 이벤트가 있으면 (2,3) 1칸 접근은 런타임과 같이 유지되고, (2,2)가 중간 칸이 되는 (2,4) 2칸 접근만 차단된다.
    const blocked = counterApproachCells(twoRowTileset, twoRowMap, { x: 2, y: 1 }, { isBlockedStep: (x, y) => x === 2 && y === 2 });
    expect(blocked.some((spot) => spot.x === 2 && spot.y === 3 && spot.face === "up")).toBe(true);
    expect(blocked.some((spot) => spot.x === 2 && spot.y === 4 && spot.face === "up")).toBe(false);
  });

  it("refuses talking across non-table objects (counters, shelves, workbenches, crates) even if counterTiles lists them", () => {
    const keeper = npcEvent("keeper", 2, 1);
    for (const nonTableLabel of ["상점 카운터 2×1", "계산대", "빵집 진열대", "대장간 작업대", "나무 상자"]) {
      const { project, map, session } = buildWorld([keeper], [2], []);
      const ts = project.tilesets[map.tilesetId]!;
      ts.tileMeta![1] = { label: nonTableLabel, description: "", role: "furniture" };
      ts.counterTiles = [1];
      const scene = { map, session, eventPositions: {} };
      expect(findActionEventAcrossCounter(scene, project, 2, 2, { x: 0, y: -1 })).toBeUndefined();
    }
  });

  it("skips inert empty-command transparent action markers so they never swallow Z or shadow real targets", () => {
    const inertMarker: GameEvent = {
      id: "cutscene_actor_hidden",
      name: "퇴장한 컷신 배우",
      x: 2,
      y: 2,
      trigger: { kind: "action" },
      commands: [],
      pages: [
        {
          id: "p1",
          name: "퇴장",
          conditions: [],
          graphic: { transparent: true },
          trigger: { kind: "action" },
          priority: "below",
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [],
        },
      ],
    };
    const realProp = npcEvent("real_prop", 2, 2, {
      graphic: {},
      commands: [{ kind: "text", body: "실제 기물 설명" }],
    });
    const { project, map, session } = buildWorld([inertMarker, realProp], [], []);
    const scene = { map, session, eventPositions: {} };

    expect(findActionableEventAt(scene, project, 2, 2)?.event.id).toBe("real_prop");

    const inertOnly = buildWorld([inertMarker], [], []);
    expect(findActionableEventAt({ map: inertOnly.map, session: inertOnly.session, eventPositions: {} }, inertOnly.project, 2, 2)).toBeUndefined();
  });
});
