import { describe, expect, it } from "vitest";
import { createFirstLoveFlagshipDemo } from "@/project/flagship/firstLove";
import { lintScenePolish, newScenePolishIssues } from "@/project/lint/scenePolishLint";
import { freshBlankProject as createBlankProject } from "./support/blankProject";
import type { Command, EventPage, GameEvent, GameMap, Project } from "@/project/types";
import { runTool } from "@/editor/tools";
import { isPassable } from "@/project/collision";
import { projectLint as lintProject } from "@/project/lint/projectLint";
import { isolateTimers } from "./mergedTeardown";

describe("flagshipSceneLint", () => {
  isolateTimers();
  describe("첫사랑 데모는 장면 다듬기 경고 0건을 지킨다", () => {
    const { project } = createFirstLoveFlagshipDemo();
    const issues = lintScenePolish(project);

    for (const code of ["scene-letterbox-dialogue", "scene-text-during-picture-fade"]) {
      it(code, () => {
        expect(issues.filter((issue) => issue.code === code).map((issue) => issue.eventId)).toEqual([]);
      });
    }
  });
});

// 장면 다듬기 경고(scene-*) — 세 데모(「첫사랑」·Fallen Star·Astra Horizon)를 사람이 손으로 고친 결함을 조수가 바로 듣게 한다.
// 규칙: src/project/lint/scenePolishLint.ts · 스킬: assistant-skills/game-scene-polish/SKILL.md
describe("scenePolishLint", () => {
  isolateTimers();
  function page(commands: Command[], extra: Partial<EventPage> = {}): EventPage {
    return {
      id: `p${Math.random().toString(36).slice(2, 7)}`, name: "", conditions: [], graphic: { transparent: true },
      trigger: { kind: "playerTouch" }, priority: "below", movement: { type: "fixed", speed: 3, frequency: 3 }, commands, ...extra,
    } as unknown as EventPage;
  }
  function ev(id: string, x: number, y: number, pages: EventPage[], name = id): GameEvent {
    return { id, name, x, y, pages } as unknown as GameEvent;
  }
  const npcPage = (commands: Command[] = []): EventPage =>
    page(commands, { graphic: { sprite: { type: "bundled", id: "Actor1" } } as EventPage["graphic"], trigger: { kind: "action" } as EventPage["trigger"], priority: "same" });
  /** 두 맵(밖·안) + 버들항 「문」 타일 하나. 밖 문 칸 (5,5), 안 출구 (5,10). */
  function fixture(): { project: Project; out: GameMap; inn: GameMap; door: number } {
    const project = createBlankProject();
    const out = Object.values(project.maps)[0]!;
    const tileset = project.tilesets[out.tilesetId] as unknown as { tileMeta: Array<{ label?: string } | undefined> };
    const door = tileset.tileMeta.findIndex((meta) => /집 문/u.test(meta?.label ?? ""));
    expect(door).toBeGreaterThan(0);
    const inn = { ...structuredClone(out), id: "map_inn", name: "여관", events: [] } as GameMap;
    project.maps[inn.id] = inn;
    out.events = [];
    project.startMapId = out.id;
    for (const map of [out, inn]) map.bgm = { mode: "custom", resourceId: "bgm" };
    return { project, out, inn, door };
  }
  function setTile(map: GameMap, x: number, y: number, tile: number): void {
    const upper = (map as unknown as { upperTiles: number[] }).upperTiles;
    upper[y * map.width + x] = tile;
  }
  const codes = (project: Project): string[] => lintScenePolish(project).map((issue) => issue.code).sort();
  const transfer = (mapId: string, x: number, y: number, direction?: "up" | "down"): Command =>
    ({ kind: "transfer", mapId, x, y, ...(direction ? { direction } : {}) }) as Command;
  describe("scene-transfer-*", () => {
    it("문 칸 위의 왕복 문, 착지가 돌아오는 문 앞, 문을 등지면 조용하다", () => {
      const { project, out, inn, door } = fixture();
      setTile(out, 5, 5, door);
      setTile(inn, 5, 10, door);
      out.events.push(ev("door_out", 5, 5, [page([transfer(inn.id, 5, 9, "up")])]));
      inn.events.push(ev("door_in", 5, 10, [page([transfer(out.id, 5, 6, "down")])]));
      expect(codes(project)).toEqual([]);
    });

    it("문 그림 옆 보도 칸에서 발동하면 문 칸으로 옮기라고 한다", () => {
      const { project, out, inn, door } = fixture();
      setTile(out, 5, 5, door);
      out.events.push(ev("door_out", 5, 6, [page([transfer(inn.id, 5, 9, "up")])]));
      const issue = lintScenePolish(project).find((i) => i.code === "scene-transfer-off-door");
      expect(issue?.message).toContain("문 칸 (5,5)");
    });

    it("맨바닥 출구·방향 없는 이동·문에서 먼 착지·문을 보는 착지를 잡는다", () => {
      const { project, out, inn } = fixture();
      out.events.push(ev("door_out", 8, 7, [page([transfer(inn.id, 5, 7)])]));
      inn.events.push(ev("door_in", 5, 10, [page([transfer(out.id, 8, 6, "up")])]));
      const found = codes(project);
      expect(found).toContain("scene-transfer-off-door");
      expect(found).toContain("scene-transfer-facing");
      expect(lintScenePolish(project).filter((i) => i.code === "scene-transfer-pair").map((i) => i.message).join("\n"))
        .toMatch(/3칸 떨어져|문을 등지지 않는다/u);
    });

    it("맵 가장자리 출구와 대사가 있는 장면 전환은 문 검사에서 뺀다", () => {
      const { project, out, inn } = fixture();
      out.events.push(ev("edge", 0, 7, [page([transfer(inn.id, 5, 9, "up")])]));
      out.events.push(ev("cut", 9, 9, [page([{ kind: "text", body: "다음 날" } as Command, transfer(inn.id, 4, 4, "down")], { trigger: { kind: "auto" } as EventPage["trigger"] })]));
      expect(codes(project).filter((c) => c === "scene-transfer-off-door")).toEqual([]);
    });
  });
  describe("scene-npc-vanish", () => {
    const goneSwitchPage = (): EventPage => page([], { conditions: [{ kind: "switch", switchId: "sw_gone", value: true }] as EventPage["conditions"] });

    it("스위치로 «떠남» 페이지가 되면 제자리 사라짐이다", () => {
      const { project, out } = fixture();
      out.events.push(ev("npc", 6, 6, [npcPage([{ kind: "text", body: "잘 가" } as Command, { kind: "setSwitch", switchId: "sw_gone", value: true } as Command]), goneSwitchPage()]));
      expect(codes(project)).toContain("scene-npc-vanish");
    });

    it("출구(가장자리)까지 걸어간 뒤면 조용하다", () => {
      const { project, out } = fixture();
      const walk = { kind: "moveEvent", eventId: "", route: { moves: Array.from({ length: 6 }, () => ({ kind: "move", dir: "left" })), repeat: false, wait: true } } as unknown as Command;
      out.events.push(ev("npc", 6, 6, [npcPage([walk, { kind: "setSwitch", switchId: "sw_gone", value: true } as Command]), goneSwitchPage()]));
      expect(codes(project)).not.toContain("scene-npc-vanish");
    });

    it("전투 직후 대사 없이 사라지는 필드 적과 합류하는 동료는 괜찮다", () => {
      const { project, out } = fixture();
      const battle = { kind: "battleProcessing", troopId: "t", canEscape: false, canLose: false, branchOnResult: true,
        victoryBranch: [{ kind: "setSwitch", switchId: "sw_gone", value: true }] } as unknown as Command;
      out.events.push(ev("foe", 6, 6, [npcPage([battle]), goneSwitchPage()]));
      expect(codes(project)).not.toContain("scene-npc-vanish");
    });

    it("Erase Event 로 방 가운데서 지우면 잡는다", () => {
      const { project, out } = fixture();
      out.events.push(ev("npc", 9, 7, [npcPage([{ kind: "text", body: "그럼 이만" } as Command, { kind: "m2Command", commandId: "m2-086-erase-event", fields: {} } as Command])]));
      expect(codes(project)).toContain("scene-npc-vanish");
    });
  });
  describe("대화창·음악·탈것·겹침", () => {
    it("대사 위치가 섞이면 한 건, 말풍선도 한 건", () => {
      const { project, out } = fixture();
      out.events.push(ev("talk", 9, 7, [npcPage([
        { kind: "text", body: "a", position: "bottom" } as Command,
        { kind: "text", body: "b", position: "top" } as Command,
        { kind: "text", body: "c", container: "balloon" } as Command,
        { kind: "text", body: "d", context: "sign", position: "top" } as Command,
      ])]));
      const found = codes(project);
      expect(found.filter((c) => c === "scene-dialogue-position-mixed")).toHaveLength(1);
      expect(found).toContain("scene-dialogue-context-mixed");
    });

    it("들르는 맵에 BGM 이 없으면 잡고, 명시 «없음» 은 의도로 둔다", () => {
      const { project, out, inn } = fixture();
      out.events.push(ev("cut", 9, 9, [page([transfer(inn.id, 4, 4, "down")], { trigger: { kind: "auto" } as EventPage["trigger"] })]));
      delete inn.bgm;
      expect(lintScenePolish(project).filter((i) => i.code === "scene-map-no-bgm").map((i) => i.mapId)).toEqual([inn.id]);
      inn.bgm = { mode: "none" };
      expect(codes(project)).not.toContain("scene-map-no-bgm");
    });

    it("움직이는 교통과 같은 칸으로 걷는 두 인물을 잡는다", () => {
      const { project, out } = fixture();
      (out as unknown as { transit: unknown }).transit = { routes: [{ id: "r", kind: "road", path: [{ x: 0, y: 3 }, { x: 19, y: 3 }], vehicles: ["car"] }] };
      const to = (eventId: string, moves: string[]) => ({ kind: "moveEvent", eventId, route: { moves: moves.map((dir) => ({ kind: "move", dir })), repeat: false, wait: true } }) as unknown as Command;
      out.events.push(ev("a", 4, 8, [npcPage()]), ev("b", 6, 8, [npcPage()]));
      out.events.push(ev("scene", 1, 1, [page([to("a", ["right"]), to("b", ["left"])], { trigger: { kind: "auto" } as EventPage["trigger"] })]));
      const found = codes(project);
      expect(found).toContain("scene-moving-vehicle");
      expect(found).toContain("scene-actors-stacked");
    });

    it("같은 출구 칸으로 차례로 떠나면(앞 인물이 먼저 사라지면) 겹침이 아니다", () => {
      const { project, out } = fixture();
      const to = (eventId: string, moves: string[]) => ({ kind: "moveEvent", eventId, route: { moves: moves.map((dir) => ({ kind: "move", dir })), repeat: false, wait: true } }) as unknown as Command;
      const hidden = page([], { conditions: [{ kind: "switch", switchId: "sw_a_left", value: true }] as EventPage["conditions"] });
      out.events.push(ev("a", 4, 8, [npcPage(), hidden]), ev("b", 6, 8, [npcPage()]));
      out.events.push(ev("scene", 1, 1, [page([
        to("a", ["right"]), { kind: "setSwitch", switchId: "sw_a_left", value: true } as Command, to("b", ["left"]),
      ], { trigger: { kind: "auto" } as EventPage["trigger"] })]));
      expect(codes(project)).not.toContain("scene-actors-stacked");
    });
  });
  describe("쓰기 도구용 새 경고만", () => {
    it("이미 있던 경고는 다시 싣지 않고 이번 변경이 만든 것만 돌려준다", () => {
      const { project: before, out } = fixture();
      out.events.push(ev("old", 8, 7, [page([transfer(Object.keys(before.maps)[1]!, 5, 7)])]));
      const after = structuredClone(before);
      expect(newScenePolishIssues(before, after)).toEqual([]);
      delete Object.values(after.maps)[1]!.bgm;
      expect(newScenePolishIssues(before, after).map((i) => i.code)).toEqual(["scene-map-no-bgm"]);
    });
  });
  describe("scene-hang-on-floor", () => {
    it("손 도트 실내의 벽 걸이(별자리표)가 바닥 칸에 서면 잡고, 벽면에 걸면 조용하다", async () => {
      const { runTool } = await import("@/editor/tools");
      const ctx = { project: createBlankProject() };
      const plan = ["##########", "#........#", "#........#", "#........#", "#........#", "####.#####"];
      const built = runTool(ctx, "build_hand_interior_room", { name: "서재", plan, floor: "boards", wall: "grey" });
      expect(built.ok, built.summary).toBe(true);
      const map = ctx.project.maps[(built.data as { mapId: string }).mapId]!;
      const kits = (ctx.project.tilesets[map.tilesetId] as unknown as { structureKits: Array<{ id: string; rows: Array<{ upperTiles: number[] }> }> }).structureKits;
      const chart = kits.find((k) => k.id === "hand-interior:star chart")!.rows[0]!.upperTiles[0]!;
      const hangCodes = (): string[] => lintScenePolish(ctx.project).filter((i) => i.code === "scene-hang-on-floor").map((i) => i.code);
      expect(hangCodes()).toEqual([]);
      const upper = (map as unknown as { upperTiles: number[] }).upperTiles;
      const floorCell = 4 * map.width + 4;
      upper[floorCell] = chart;
      expect(hangCodes()).toEqual(["scene-hang-on-floor"]);
    });
  });
  describe("scene-ceiling-tile", () => {
    it("천장 칸에 바닥이 얹히거나 방 밖에 고립 바닥이 깔리면 잡고, 깨끗한 방은 조용하다", async () => {
      const { runTool } = await import("@/editor/tools");
      const ctx = { project: createBlankProject() };
      const plan = ["##########", "#........#", "#........#", "#........#", "#........#", "####.#####"];
      const built = runTool(ctx, "build_hand_interior_room", { name: "서재", plan, floor: "boards", wall: "grey" });
      expect(built.ok, built.summary).toBe(true);
      const map = ctx.project.maps[(built.data as { mapId: string }).mapId]!;
      const grids = map as unknown as { lowerTiles: number[]; upperTiles: number[] };
      const tileset = ctx.project.tilesets[map.tilesetId] as unknown as { tileMeta: Record<number, { tags?: string[] } | undefined> };
      const codes = (): string[] => lintScenePolish(ctx.project).filter((i) => i.code === "scene-ceiling-tile").map((i) => i.code);
      expect(codes()).toEqual([]);
      const isCeil = (t: number): boolean => (tileset.tileMeta[t]?.tags ?? []).includes("천장");
      const ceilCells = grids.lowerTiles.map((t, i) => (isCeil(t) ? i : -1)).filter((i) => i >= 0);
      expect(ceilCells.length).toBeGreaterThan(0);
      const floorTile = grids.lowerTiles[3 * map.width + 4]!;
      // ① 천장 칸 위층에 바닥 조각
      const c = ceilCells[0]!;
      grids.upperTiles[c] = floorTile;
      expect(codes()).toEqual(["scene-ceiling-tile"]);
      grids.upperTiles[c] = -1;
      expect(codes()).toEqual([]);
      // ② 방 밖 천장 띠에 고립된 바닥 값 칸(이벤트 없음)
      const lone = ceilCells.find((i) => {
        const x = i % map.width, y = Math.floor(i / map.width);
        return [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([dx, dy]) => {
          const nx = x + dx!, ny = y + dy!;
          return nx < 0 || ny < 0 || nx >= map.width || ny >= map.height || isCeil(grids.lowerTiles[ny * map.width + nx]!);
        });
      });
      expect(lone).toBeDefined();
      grids.lowerTiles[lone!] = floorTile;
      expect(codes()).toEqual(["scene-ceiling-tile"]);
    });
  });
  // 첫사랑 r7 블라인드 3차 — 비운 칸을 뺀 «그려진 칸»과 맵 배율로 둘레 검정을 잰다(편의점 방: 맵 크기로는 13%, 그려진 칸으로는 37%).
  describe("scene-map-smaller-than-screen — 그려진 칸과 맵 배율", () => {
    function voidProject(): { project: Project; map: GameMap } {
      const project = createBlankProject();
      const map = Object.values(project.maps)[0]!;
      (project.system as { playResolution?: { width: number; height: number } }).playResolution = { width: 480, height: 270 };
      map.width = 26; map.height = 19;
      const n = map.width * map.height;
      (map as unknown as { lowerTiles: number[] }).lowerTiles = Array.from({ length: n }, () => 1);
      (map as unknown as { upperTiles: number[] }).upperTiles = Array.from({ length: n }, () => -1);
      (map as unknown as { lowerOverlayTiles?: number[] }).lowerOverlayTiles = undefined;
      (map as unknown as { upperOverlayTiles?: number[] }).upperOverlayTiles = undefined;
      map.events = [ev("e", 5, 5, [npcPage()])];
      return { project, map };
    }
    const codes = (project: Project): string[] => lintScenePolish(project).filter((i) => i.code === "scene-map-smaller-than-screen").map((i) => i.code);

    it("맵 크기로는 통과하지만 바깥 열·아랫줄을 비워 그려진 칸이 작으면 경고한다", () => {
      const { project, map } = voidProject();
      expect(codes(project)).toEqual([]);
      const lower = (map as unknown as { lowerTiles: number[] }).lowerTiles;
      for (let y = 0; y < map.height; y++) for (let x = 0; x < map.width; x++) if (x <= 2 || x >= map.width - 3 || y >= map.height - 3) lower[y * map.width + x] = -1;
      expect(codes(project)).toEqual(["scene-map-smaller-than-screen"]);
    });

    it("맵 기본 배율을 올리면(2배) 화면이 담는 칸이 줄어 경고가 사라진다", () => {
      const { project, map } = voidProject();
      const lower = (map as unknown as { lowerTiles: number[] }).lowerTiles;
      for (let y = 0; y < map.height; y++) for (let x = 0; x < map.width; x++) if (x <= 2 || x >= map.width - 3 || y >= map.height - 3) lower[y * map.width + x] = -1;
      expect(codes(project)).toEqual(["scene-map-smaller-than-screen"]);
      map.cameraZoom = 2;
      expect(codes(project)).toEqual([]);
    });
  });
  // 첫사랑 r7 블라인드 3차 S1 — 거의 불투명하게 번지는 그림이 다 보이기 전에 대사가 뜨면 «깨진 화면».
  describe("scene-text-during-picture-fade", () => {
    const picture = (extra: Record<string, unknown>): Command => ({ kind: "showPicture", pictureId: "p", resourceId: "r", x: 0, y: 0, ...extra } as unknown as Command);
    const text = (): Command => ({ kind: "text", speaker: "지후", body: "…", position: "bottom" } as unknown as Command);
    const wait = (ms: number): Command => ({ kind: "wait", ms } as unknown as Command);
    function codesOf(commands: Command[]): string[] {
      const { project, out } = fixture();
      out.events = [ev("e", 3, 3, [page(commands, { trigger: { kind: "action" } as EventPage["trigger"] })])];
      return lintScenePolish(project).filter((i) => i.code === "scene-text-during-picture-fade").map((i) => i.code);
    }

    it("1.8초 페이드인 뒤 바로 대사는 경고한다", () => {
      expect(codesOf([picture({ opacity: 255, durationMs: 1800, waitForPicture: false }), text()])).toEqual(["scene-text-during-picture-fade"]);
    });
    it("번지는 시간만큼 wait 한 뒤 대사면 조용하다", () => {
      expect(codesOf([picture({ opacity: 255, durationMs: 600, waitForPicture: false }), wait(600), text()])).toEqual([]);
    });
    it("wait 가 모자라면(300 < 600) 경고한다", () => {
      expect(codesOf([picture({ opacity: 255, durationMs: 600, waitForPicture: false }), wait(300), text()])).toEqual(["scene-text-during-picture-fade"]);
    });
    it("waitForPicture 가 켜져 있으면 조용하다", () => {
      expect(codesOf([picture({ opacity: 255, durationMs: 1800, waitForPicture: true }), text()])).toEqual([]);
    });
    it("처음부터 흐린 겹침(opacity 140)은 의도라 조용하다", () => {
      expect(codesOf([picture({ opacity: 140, durationMs: 1600, waitForPicture: false }), text()])).toEqual([]);
    });
  });
  describe("romance-few-cg-scenes: 연애 게임인데 CG 컷이 거의 없다", () => {
    const cgShow = (n: number, resourceId = `cg-${n}`): Command => ({ kind: "showPicture", pictureId: "cg", resourceId, x: 0, y: 0, opacity: 255, waitForPicture: true, recordInGallery: true } as Command);
    type Mode = "lock" | "interview" | "none";
    function codesFor(options: { mode: Mode; cg: number; sameResource?: boolean; ending?: boolean; extraEvents?: number }): string[] {
      const { project, out } = fixture();
      if (options.mode === "lock") project.system.genreLock = { preset: "romance", mode: "enforce" } as never;
      if (options.mode === "interview") project.gameDesignBrief = { interview: { genre: "romance" } } as never;
      if (options.ending !== false) project.endings = [{ id: "end-a", title: "끝" }] as never;
      const cgs = Array.from({ length: options.cg }, (_, n) => cgShow(n, options.sameResource ? "cg-same" : undefined));
      out.events = [
        ev("e", 3, 3, [page(cgs, { trigger: { kind: "action" } as EventPage["trigger"] })]),
        ...Array.from({ length: options.extraEvents ?? 0 }, (_, n) => ev(`x${n}`, 4 + n, 3, [page([], { trigger: { kind: "action" } as EventPage["trigger"] })])),
      ];
      return lintScenePolish(project).filter((i) => i.code === "romance-few-cg-scenes").map((i) => i.code);
    }

    it("연애 게임에 갤러리 CG 가 12장이면 경고한다", () => {
      expect(codesFor({ mode: "lock", cg: 12 })).toEqual(["romance-few-cg-scenes"]);
    });
    it("경계: 49장은 경고하고 50장은 조용하다", () => {
      expect(codesFor({ mode: "lock", cg: 49 })).toEqual(["romance-few-cg-scenes"]);
      expect(codesFor({ mode: "lock", cg: 50 })).toEqual([]);
    });
    it("같은 그림을 오십 번 띄워도 한 장으로 센다", () => {
      expect(codesFor({ mode: "lock", cg: 50, sameResource: true })).toEqual(["romance-few-cg-scenes"]);
    });
    it("인터뷰 주 장르가 연애인 경로도 경고한다", () => {
      expect(codesFor({ mode: "interview", cg: 1 })).toEqual(["romance-few-cg-scenes"]);
    });
    it("연애가 아닌 게임은 CG 가 0장이어도 조용하다", () => {
      expect(codesFor({ mode: "none", cg: 0 })).toEqual([]);
    });
    it("초안(엔딩 없음, 이벤트 열 개 미만)인 연애 프로젝트는 조용하고, 이벤트가 열 개를 넘으면 경고한다", () => {
      expect(codesFor({ mode: "lock", cg: 0, ending: false })).toEqual([]);
      expect(codesFor({ mode: "lock", cg: 0, ending: false, extraEvents: 10 })).toEqual(["romance-few-cg-scenes"]);
    });
  });
});

// create_transfer_pair 는 트리거를 문 그림 칸 그 칸에 둔다(문앞 보도 발동 금지) — 조수의 도구가 scene-* 경고를 스스로 만들지 않는다.
// 막힌 문 칸이면 부딪힘(priority same)이고, event-unreachable 도 이웃에서 부딪혀 닿는 문은 닿는 것으로 본다.
describe("transferPairDoorCell", () => {
  isolateTimers();
  function setup(): { project: Project; out: GameMap; inn: GameMap; door: number } {
    const project = createBlankProject();
    const out = Object.values(project.maps)[0]!;
    const tileset = project.tilesets[out.tilesetId] as unknown as { tileMeta: Array<{ label?: string } | undefined> };
    const door = tileset.tileMeta.findIndex((meta) => /집 문/u.test(meta?.label ?? ""));
    expect(door).toBeGreaterThan(0);
    const inn = { ...structuredClone(out), id: "map_inn", name: "여관", events: [] } as GameMap;
    project.maps[inn.id] = inn;
    out.events = [];
    for (const map of [out, inn]) map.bgm = { mode: "custom", resourceId: "bgm" };
    (out as unknown as { upperTiles: number[] }).upperTiles[5 * out.width + 5] = door;
    project.startMapId = out.id;
    project.startPos = { x: 10, y: 10 } as Project["startPos"];
    return { project, out, inn, door };
  }
  const transferCodes = (project: Project): string[] =>
    lintScenePolish(project).map((i) => i.code).filter((c) => c.startsWith("scene-transfer"));
  describe("create_transfer_pair — 문 그림 칸이 트리거", () => {
    it("doorAt 이 있으면 트리거는 문 칸, 반대쪽 착지는 문앞 칸·문을 등진다, scene-transfer 경고 0", () => {
      const { project, out, inn } = setup();
      const ctx = { project };
      const result = runTool(ctx, "create_transfer_pair", { a: { mapId: out.id, x: 5, y: 6, doorAt: { x: 5, y: 5 } }, b: { mapId: inn.id, x: 10, y: 14 } });
      expect(result.ok, result.summary).toBe(true);
      const data = result.data as { eventIdA: string; eventIdB: string; gateA: { x: number; y: number }; landingA: { x: number; y: number } };
      expect(data.gateA).toEqual({ x: 5, y: 5 });
      expect(data.landingA).toEqual({ x: 5, y: 6 });
      const gateA = ctx.project.maps[out.id]!.events.find((e) => e.id === data.eventIdA)!;
      const blocked = !isPassable(ctx.project, ctx.project.maps[out.id]!, 5, 5);
      expect(gateA.pages[0]!.priority).toBe(blocked ? "same" : "below");
      const back = ctx.project.maps[inn.id]!.events.find((e) => e.id === data.eventIdB)!.pages[0]!.commands[0] as { x: number; y: number; direction?: string };
      expect({ x: back.x, y: back.y, direction: back.direction }).toEqual({ x: 5, y: 6, direction: "down" });
      expect(transferCodes(ctx.project)).toEqual([]);
      const unreachable = lintProject(ctx.project).filter((i) => (i.code === "event-unreachable" || i.code === "playerTouch-impassable") && i.eventId === data.eventIdA);
      expect(unreachable).toEqual([]);
    });

    it("trigger:\"front\" 는 옛 동작(문앞 칸 트리거)을 지킨다", () => {
      const { project, out, inn } = setup();
      const ctx = { project };
      const result = runTool(ctx, "create_transfer_pair", { a: { mapId: out.id, x: 5, y: 6, doorAt: { x: 5, y: 5 } }, b: { mapId: inn.id, x: 10, y: 14 }, trigger: "front" });
      expect(result.ok, result.summary).toBe(true);
      expect((result.data as { gateA: unknown }).gateA).toEqual({ x: 5, y: 6 });
    });
  });

  describe("scene-action-on-empty-air", () => {
    it("그림 없는 기물 조사 이벤트가 빈 바닥(허공)에 놓이면 잡고, 실제 위층 기물 칸 위에 두면 조용하다", () => {
      const { project, out, door } = setup();
      const emptyAction = {
        id: "ev_gacha_air",
        name: "캡슐 뽑기",
        x: 8,
        y: 8,
        trigger: { kind: "action" },
        pages: [{
          id: "p1",
          name: "캡슐 뽑기",
          conditions: [],
          graphic: {},
          trigger: { kind: "action" },
          priority: "below",
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "text", body: "500원 캡슐 뽑기!" }],
        }],
      } as unknown as GameEvent;
      out.events.push(emptyAction);
      const airCodes = () => lintScenePolish(project).filter((i) => i.code === "scene-action-on-empty-air");
      expect(airCodes().map((i) => i.eventId)).toEqual(["ev_gacha_air"]);
      // 실제 위층 기물 타일(door)이 찍힌 (5,5) 위로 옮기면 경고가 사라진다.
      emptyAction.x = 5;
      emptyAction.y = 5;
      expect(airCodes()).toEqual([]);
      // 또는 자체 스프라이트를 달면 허공 조사가 아니다.
      emptyAction.x = 8;
      emptyAction.y = 8;
      emptyAction.pages[0]!.graphic = { sprite: { type: "bundled", id: "Actor1" } } as EventPage["graphic"];
      expect(airCodes()).toEqual([]);
    });
  });
});
