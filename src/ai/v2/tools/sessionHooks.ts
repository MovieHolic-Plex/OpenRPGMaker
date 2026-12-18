// 끝맺음 단계가 모델 대신 부르는 것 — 청사진 경로 짓기, 이동 칸 앞 비우기, 청사진 장소 짓기·잇기. 세션에 걸어 둔다.
import { kitServesBuilding, kitTier, type BuildingNeed } from "@/project/kitTier";
import { createBuildRun } from "../shared/buildRun";
import { builderFor } from "../place/builders";
import { parseWorldStyle, pickWorldDoor, worldKind, worldOf, worldPlaceSpec } from "../place/world";
import type { GameBlueprintPlace } from "@/project/gameBlueprint";
import type { PlaceBuildResult, PlaceRecord, PlaceSpec, Side } from "../shared/types";
import type { Project } from "@/project/types";
import { DEAD_END_PREFIX } from "../place/deadEndRoads";
import { blueprintMapFor } from "../story/blueprintPathNames";
import { walkBlueprint } from "../story/blueprint";
import { populateWorldPlace } from "../place/worldPopulate";
import { planPrograms, programGaps, roleDoors, roomBehind } from "../place/program";
import { layProgramRooms } from "../place/programRooms";
import { recordArtGaps } from "@/project/artGap";
import { repairEventReach } from "../place/reachRepairs";
import { runLaneStages } from "../finish/lanes";
import { isPlaceholderMap, moveBareEvents, retireBlankStart } from "../blankStart";
import { isIndoorMap, placeFactKey, placeSpecFor, type PlaceFacts } from "../place/placeGuess";
import { edgeCell, isInside, isOutdoor, oppositeSide, villageDoors, walkGame } from "../story/makeGame";
import { designMissingRooms } from "../place/designRooms";
import { yieldToLoop } from "../shared/yieldLoop";
import { LINK_SIDES, recordWrite, placeVariety } from "./support";
import type { VerbContext } from "./context";

/** createV2Tools 에서 뗀 것 —  · session.buildPath = · session.clearLanes = · session.buildPlaces = · session.linkBuiltPlaces =. (installSessionHooks) */
export function installSessionHooks(c: VerbContext) {
  const { env, session, task, run, runBlueprintPath, linkChild } = c;
  session.buildPath = async (why: string) => {
    const world = worldOf(env.ctx.project);
    if (world?.staticOutdoor) {
      const stillMissing = walkBlueprint(env.ctx.project).blockers.filter((b) => b.id === "blueprint-place-missing");
      if (stillMissing.length) {
        const summary = `Path not built yet — ${stillMissing.length} outdoor place(s) in this ${world.name} blueprint still have no map. Author each missing outdoor map with make_place + spec.villageCanvas first, then call build_places and build_blueprint_path again.`;
        recordWrite(env, run, `auto-path-${Date.now()}`, "build_blueprint_path", { auto: why }, false, summary, {});
        return { ok: false, summary };
      }
    }
    const before = env.ctx.project;
    const result = runBlueprintPath([]);
    recordWrite(env, run, `auto-path-${Date.now()}`, "build_blueprint_path", { auto: why }, result.ok, result.summary, { eventIds: result.eventIds });
    session.content.push({ verb: "build_blueprint_path", result });
    // 경로를 다시 짓지 않고 거절해도(전투 단계 이벤트) 끝의 맞춤(열쇠 문·승리 관문·회복 길)은 했을 수 있다 — 바뀌었으면 저장한다.
    if (result.ok || env.ctx.project !== before) await env.checkpoint("build_blueprint_path");
    return { ok: result.ok, summary: result.summary };
  };
  // 끝맺음(2026-10-28 standin jrpg): 컷신에서 주인공에게 다가온 소녀가 동굴 입구 착지 칸 앞에 서서 자동 플레이가 막혔다.
  session.clearLanes = async () => {
    // 단계(빈 시작 맵 치우기 → 방탈출 봉인 → … → 맵마다 출구 마감·길·그림·사람 자리)는 src/ai/v2/finish/lanes/stages/ — 한 단계에 파일 하나.
    const notes = await runLaneStages(env, session, run);
    if (notes.length) {
      recordWrite(env, run, `auto-lanes-${Date.now()}`, "move_event", { auto: "transfer-lanes" }, true, notes.join(" / ").slice(0, 400), {});
      await env.checkpoint("clear_transfer_lanes");
    }
    return notes;
  };
  // 끝맺음 자동 짓기(2026-10-28 스위트): 청사진 장소가 없으면 make_place 와 같은 빌더로 짓고 앞 단계 장소와 잇는다.
  // 종류는 모델이 이 실행에서 그 장소에 대해 말한 것(make_place 로 청한 명세 · 청사진·할 일에 적은 종류)뿐이다 — 이름 낱말로 추측하지 않는다.
  // 모르는 장소는 짓지 않고 모델에게 돌려준다(place/placeGuess.placeSpecFor). 있는데 시작에서 걸어 닿지 않으면 잇기만 한다. 칩셋 계열은 같은 종류 기존 맵에서 물려받는다.
  session.buildPlaces = async () => {
    const bp = env.ctx.project.gameBlueprint;
    if (!bp) return [];
    const notes: string[] = [];
    // 시작 맵이 빈 자리표시 맵(잔디 한 장)이면 그 맵과 잇지 않는다 — 장소를 지은 뒤 retireBlankStart 가 시작을 첫 장소로 옮기고 빈 맵을 지운다.
    const start0 = env.ctx.project.maps[env.ctx.project.startMapId];
    const bareIds = new Set(session.barePlaces?.values() ?? []);
    const settle: { mapId: string; ids: string[] }[] = [];
    type Built = { mapId: string; spec?: PlaceSpec; result?: PlaceBuildResult };
    const recordOf = (mapId: string): Built => { const known = session.places.get(mapId); return { mapId, ...(known ? { spec: known.spec, result: known.result } : {}) }; };
    // 지을 장소 — 세계 청사진이면 장소 목록(종류·들어오는 앞 장소), 아니면 단계에 나온 장소를 차례로(종류는 모델이 적은 사실에서).
    // 목록의 장소는 이름이 똑같은 맵만 «이미 지었다»로 본다(「별빛 마을」과 「별빛 마을 시장」은 다른 장소다) — 단계에서 온 장소는 예전처럼 느슨하게 맞춘다.
    const world = worldOf(env.ctx.project);
    const listed = bp.places ?? [];
    const sameKey = (name: string) => name.normalize("NFC").replace(/\s+/gu, "");
    const mapOf = (name: string, exact: boolean) => exact ? Object.values(env.ctx.project.maps).find((m) => m.id === name || sameKey(m.name ?? "") === sameKey(name)) : blueprintMapFor(env.ctx.project, name);
    const kindOf = (place: GameBlueprintPlace | undefined) => (world && place ? worldKind(world, place.kind) : undefined);
    // 이 장소에 대해 모델이 말한 것 — make_place·청사진의 기록에, 할 일 목록의 장소 항목에 적은 종류를 더한다.
    const factsOf = (name: string): PlaceFacts => {
      const known = session.placeFacts.get(placeFactKey(name)) ?? {};
      const todo = session.todo.items.map((i) => i.check).find((c) => c?.kind === "place" && placeFactKey(c.name) === placeFactKey(name));
      return known.kind || todo?.kind !== "place" || !todo.placeKind ? known : { ...known, kind: todo.placeKind };
    };
    const entries = [...listed.map((place) => ({ name: place.name, place: place as GameBlueprintPlace | undefined })),
      ...[...new Set(bp.steps.map((st) => st.place))].filter((name) => !listed.some((pl) => pl.name === name)).map((name) => ({ name, place: undefined as GameBlueprintPlace | undefined }))];
    // 바깥 장소를 먼저 짓는다 — 실내는 바깥 장소의 집 문에 달린다(얼음 동굴 방은 얼음 절벽의 동굴 입구에).
    const plan = [...entries.filter((e) => !kindOf(e.place)?.indoor), ...entries.filter((e) => kindOf(e.place)?.indoor)];
    const exitsFrom = new Map<string, number>();
    const sideFrom = (parentId: string) => { const n = exitsFrom.get(parentId) ?? 0; exitsFrom.set(parentId, n + 1); return listed.length ? LINK_SIDES[n % LINK_SIDES.length] : undefined; };
    // 바깥 장소 사이의 출구 변은 짓기 전에 정한다 — 빌더가 그 변까지 길을 내고(spec.exits) 잇기가 그 길 끝에 출구를 둔다.
    const exitSides = new Map<string, Side[]>(), sideTo = new Map<string, Side>();
    {
      let lastOutdoor: string | undefined;
      for (const { name, place } of plan) {
        const kind = kindOf(place);
        if (!world || !kind || !isOutdoor(worldPlaceSpec(world, kind, name))) continue;
        const from = place?.from && plan.some((e) => e.name === place.from) ? place.from : lastOutdoor;
        lastOutdoor = name;
        if (!from || from === name) continue;
        // 나가는 변은 그 장소가 들어오는 변을 빼고 차례로 — 구성기 장소는 제 길 끝(남쪽)으로 들어오고, 길을 주문받은 변으로만 내는 빌더(마을)는 들어오는 변도 주문한다.
        const enters = sideTo.has(from) ? oppositeSide(sideTo.get(from)!) : undefined;
        const used = exitSides.get(from) ?? [];
        const side = LINK_SIDES.find((s) => s !== enters && !used.includes(s)) ?? LINK_SIDES[used.length % LINK_SIDES.length]!;
        exitSides.set(from, [...used, side]); sideTo.set(name, side);
        if (!world.composer) exitSides.set(name, [oppositeSide(side)]);
      }
    }
    // 목적표(place/program.ts): 장소마다 역할 건물을 청사진에서 정한다 — 구성기는 그 건물과 채움 집만 놓고, 청사진이 적은 방은 제 역할 건물에 달린다.
    const programs = world ? planPrograms(env.ctx.project, world) : undefined;
    const freeDoors = (parent: Built) => {
      const pm = env.ctx.project.maps[parent.mapId];
      const used = new Set((pm?.events ?? []).map((e) => `${e.x},${e.y + 1}`));
      // 역할 건물의 문은 그 역할의 방 몫이다 — 다른 방이 문 낱말로 가져가지 않는다.
      if (pm) for (const d of roleDoors(env.ctx.project, pm)) used.add(`${d.front.x},${d.front.y}`);
      return villageDoors(parent.result ?? ({ state: undefined } as unknown as PlaceBuildResult)).filter((d) => !used.has(`${d.x},${d.y}`));
    };
    // 큰 건물(크기 단): 청사진의 실내 장소 종류가 바깥 건물을 정하면(world kind 의 building — 여관·회관·성당·성) 그 장소가 달릴 마을이 그 건물을 세운다.
    // 달릴 마을 = 청사진이 적은 from, 없으면 마지막 마을. 장소 이름·요청 낱말은 보지 않는다.
    const villages = plan.filter((e) => { const k = kindOf(e.place); return !!world && !!k && !k.indoor && worldPlaceSpec(world, k, e.name).type === "village"; }).map((e) => e.name);
    const wantedBy = new Map<string, BuildingNeed[]>();
    for (const e of plan) {
      const need = kindOf(e.place)?.building;
      const host = need ? (e.place?.from && villages.includes(e.place.from) ? e.place.from : villages.at(-1)) : undefined;
      if (need && host) wantedBy.set(host, [...(wantedBy.get(host) ?? []), need]);
    }
    const kitOf = (mapId: string, id: string | undefined) => { const m = env.ctx.project.maps[mapId]; return id && m ? env.ctx.project.tilesets[m.tilesetId]?.structureKits?.find((k) => k.id === id) : undefined; };
    const outdoors: Built[] = [];
    const untyped: string[] = [];
    let prev: Built = { mapId: start0 && (isPlaceholderMap(start0) || bareIds.has(start0.id)) ? "" : env.ctx.project.startMapId };
    for (const { name, place } of plan) {
      // 장소 하나를 짓고 잇는 일은 동기다 — 장소와 장소 사이에 루프에 차례를 준다(shared/yieldLoop.ts: 여섯 곳을 내리 지으면 40~70초 워커가 말이 없다).
      await yieldToLoop();
      const kind = kindOf(place);
      const facts = place ? {} : factsOf(name);
      const fromMap = place?.from ? mapOf(place.from, true) : facts.from ? mapOf(facts.from, false) : undefined;
      // 들어오는 앞 장소: 청사진이 정했으면 그곳. 아니면 실내는 그 종류의 문이 남은 바깥 장소(없으면 마지막 바깥 장소), 바깥은 마지막 바깥 장소.
      // 문 낱말이 없는 실내 종류(버들항의 집·여관·가게)는 집 문이 남은 바깥 장소(마을)에 단다 — 마지막 바깥 장소가 동굴이어도 그 안에 여관을 달지 않는다.
      const doorHost = !kind?.indoor ? undefined
        : kind.door ? [...outdoors].reverse().find((o) => freeDoors(o).some((d) => kind.door!.test(d.kit ?? "")))
        : [...outdoors].reverse().find((o) => freeDoors(o).length > 0);
      // 목적표가 이 방의 건물을 정했으면 그 장소의 그 문(역할 건물)에 단다.
      // 단, place.from 이 명시됐는데 그 대상과 다른 맵이거나(예: 실내→실내 연결), 그 역할 건물 문에 이미 다른 방이 달렸으면 가로채지 않는다.
      const planned = place && kind?.indoor ? programs?.rooms.get(place.name) : undefined;
      const hostMap = planned ? mapOf(planned.host, true) : undefined;
      const candidateRoleDoor = hostMap ? roleDoors(env.ctx.project, hostMap).find((d) => d.need === planned!.needId) : undefined;
      const roleDoor = candidateRoleDoor
        && (!fromMap || hostMap!.id === fromMap.id)
        && !roomBehind(hostMap!, candidateRoleDoor)
        ? candidateRoleDoor
        : undefined;
      const parent: Built = roleDoor ? recordOf(hostMap!.id) : fromMap ? recordOf(fromMap.id) : doorHost ?? (world && kind ? outdoors.at(-1) : undefined) ?? prev;
      // 큰 건물 종류는 그 쓰임·단의 건물 문에. 그 밖의 실내는 아직 주인을 못 만난 청한 건물의 문을 남겨 둔다(촌장 집이 여관 건물을 가져가지 않게).
      const free = world && kind?.indoor && !roleDoor ? freeDoors(parent) : [];
      const serves = (d: { kit?: string }, need: BuildingNeed) => { const k = kitOf(parent.mapId, d.kit); return !!k && kitServesBuilding(k, need); };
      const pending = plan.slice(plan.findIndex((e) => e.name === name) + 1).map((e) => kindOf(e.place)?.building).filter((b): b is BuildingNeed => !!b);
      const own = kind?.building ? free.find((d) => serves(d, kind.building!)) : undefined;
      // 평범한 실내(집·가게처럼 큰 건물로 청하지 않은 종류)는 작은 겉이 먼저다: 소형·중형 킷의 문을 먼저 주고, 대형·초대형 킷은 그것뿐일 때만(겉은 코드가 고른다 — 모델의 명세보다 큰 겉을 고르지 않는다).
      const bigOutside = (d: { kit?: string }) => { const k = kitOf(parent.mapId, d.kit); const t = k ? kitTier(k) : undefined; return t === "large" || t === "xlarge"; };
      const unclaimed = free.filter((d) => !pending.some((need) => serves(d, need)));
      const modest = kind?.building || (world && kind ? worldPlaceSpec(world, kind, name).size === "large" : false) ? [] : unclaimed.filter((d) => !bigOutside(d));
      const spare = modest.length ? modest : unclaimed;
      const door = roleDoor ? { x: roleDoor.front.x, y: roleDoor.front.y, kit: roleDoor.kit } : own ?? (world && kind?.indoor ? pickWorldDoor(world, kind, spare.length ? spare : free) : undefined);
      let map = mapOf(name, !!place);
      if (!map) {
        const guess = world && kind ? worldPlaceSpec(world, kind, name) : placeSpecFor(name, env.ctx.project, facts);
        // 종류를 모르는 장소는 짓지 않는다 — 틀리면 마을 한 장이 그 이름으로 선다. 모델이 종류를 적어 짓게 돌려준다(모델이 읽는 글).
        if (!guess) { untyped.push(name); continue; }
        const composed = !!parseWorldStyle(guess.style);
        // 이 마을에 달릴 큰 건물 장소가 있으면 그 건물을 세우라고 적는다(마을 빌더 hints.buildingNeeds — 안쪽 칸, 모델 스키마에 없다). 마을 크기는 올리지 않는다 — size 는 집 수만 늘리고 땅은 그대로라, 올리면 빈 터가 줄어 던전 갱구가 설 자리가 없어진다(2026-11-16 은행 jrpg-x1).
        const bigBuildings = (g: PlaceSpec): Partial<PlaceSpec> => { const wanted = g.type === "village" ? wantedBy.get(name) : undefined; return wanted ? { hints: { ...(g.hints ?? {}), buildingNeeds: wanted as never } } : {}; };
        const dressed = (g: PlaceSpec): PlaceSpec => ({ ...g, salt: Math.floor(Math.random() * 1_000_000), variety: placeVariety(env, task), ...(isInside(g) && !composed ? { mapId: `map_auto_${Math.floor(Math.random() * 1e9).toString(36)}` } : {}),
          ...(exitSides.has(name) && !g.exits?.length ? { exits: exitSides.get(name)! } : {}),
          ...bigBuildings(g),
          // 집 안은 그 집의 바깥을 따른다 — 문이 달린 맵의 칩셋과 그 문의 집 킷을 명세에 적는다(실내 빌더가 칩셋·벽면을 고른다, interiorExterior.ts).
          ...(isInside(g) && !composed && env.ctx.project.maps[parent.mapId] ? { exterior: { tileset: env.ctx.project.maps[parent.mapId]!.tilesetId, ...(door?.kit ? { kit: door.kit } : {}), ...(kind?.building && own ? { asked: true } : {}) } } : {}),
          ...(composed && programs?.places.has(name) ? { program: programs.places.get(name)!.program } : {}) });
        const spec0 = dressed(guess);
        let builder = builderFor(spec0);
        if (!builder) { notes.push(`「${name}」(${spec0.type}) — 짓는 빌더가 없다`); continue; }
        // 자동 견본 복사 배제(2026-12-02): 손 도트 실내는 턴 끝에서 자동 견본으로 짓지 않는다 — LLM 이 make_place(spec.layout) 로 직접 설계한다.
        if (builder.id === "interior" && !spec0.layout) {
          notes.push(`「${name}」은 자동 견본 복사가 비활성화되어 자동으로 짓지 않았다 — find_pieces 로 기물을 확인한 뒤 make_place({type:"interior", name:"${name}", layout:...}) 로 직접 설계한다.`);
          untyped.push(name);
          continue;
        }
        // 정적 야외 스냅샷 복붙 배제(조선 등 staticOutdoor 세계): 야외 장소는 고정 .oprn.json 스냅샷을 자동으로 복붙하지 않고
        // LLM 이 make_place(spec.villageCanvas) 로 주제에 맞게 직접 설계한다. 실내 방은 바깥 야외 맵이 선 뒤 문에 자동 연결된다.
        if (world?.staticOutdoor && kind && !kind.indoor) {
          const styleId = world.id === "joseon_baram" ? "joseon" : world.id;
          notes.push(`「${name}」은 정적 야외 스냅샷 복붙이 비활성화되어 자동으로 깔지 않았다 — make_place({spec:{type:"village", name:"${name}", style:"${styleId}"}}) 로 카탈로그를 받고 spec.villageCanvas 로 직접 설계한 뒤 build_places 를 다시 불러 실내를 문에 잇는다.`);
          untyped.push(name);
          continue;
        }
        if (world?.staticOutdoor && kind?.indoor && !fromMap && !outdoors.length) {
          notes.push(`「${name}」 실내는 바깥 야외 맵을 spec.villageCanvas 로 먼저 지은 뒤 build_places 를 다시 부르면 건물 문에 자동 연결된다.`);
          untyped.push(name);
          continue;
        }
        // 세계 구성기 방은 구성기가 짠다.
        const designedAuto = composed ? { spec: spec0, notes: [] as string[] } : await designMissingRooms(env, spec0, `청사진 장소 「${name}」 자동 짓기`);
        let spec = designedAuto.spec;
        notes.push(...designedAuto.notes);
        env.emit({ type: "execution_status", name: "v2.build", ok: true, summary: `청사진 장소 「${name}」 자동으로 짓는 중(${builder.id})` });
        const attempt = async (b: NonNullable<typeof builder>, sp: PlaceSpec) => {
          await b.prepare?.(sp);
          const sub = { ...env.ctx, project: env.ctx.project, currentMapId: parent.mapId || env.ctx.project.startMapId };
          const subRun = createBuildRun(sub);
          return { sub, subRun, result: b.build(subRun, sp) };
        };
        let tried = await attempt(builder, spec);
        // 모델이 보낸 명세가 지어지지 않으면 같은 종류의 기본 명세로 짓는다 — 종류는 그대로다.
        const plain = !tried.result.ok && facts.asked ? placeSpecFor(name, env.ctx.project, { kind: guess.type }) : undefined;
        const plainBuilder = plain ? builderFor(dressed(plain)) : undefined;
        if (plain && plainBuilder) {
          const again = await designMissingRooms(env, dressed(plain), `청사진 장소 「${name}」 자동 짓기(보낸 명세가 지어지지 않음)`);
          builder = plainBuilder; spec = again.spec; notes.push(...again.notes);
          tried = await attempt(builder, spec);
        }
        const { sub, subRun, result } = tried;
        env.ctx.project = sub.project;
        recordWrite(env, subRun, `auto-place-${name}`, "make_place", { spec, auto: true }, result.ok, result.summary, { mapIds: result.mapIds });
        for (const m of result.missingArt) session.missingArt.add(m);
        if (!result.ok || !result.mapIds[0] || !env.ctx.project.maps[result.mapIds[0]]) { notes.push(`「${name}」 짓기 실패: ${result.summary.slice(0, 160)}`); continue; }
        const first = env.ctx.project.maps[result.mapIds[0]]!;
        if (first.name !== name) run.call("set_map_properties", { mapId: first.id, name });
        const bareId = session.barePlaces?.get(name);
        if (bareId) {
          session.barePlaces!.delete(name);
          const moved = moveBareEvents(env.ctx.project, bareId, first.id);
          env.ctx.project = moved.project;
          if (moved.notes.length) notes.push(`빈 맵 이벤트를 「${name}」로 옮김: ${moved.notes.join(", ")}`);
          if (moved.ids.length) settle.push({ mapId: first.id, ids: moved.ids });
        }
        const record: PlaceRecord = { builder: builder.id, spec, result, rounds: 0 };
        for (const mapId of result.mapIds) session.places.set(mapId, record);
        const link = parent.mapId && env.ctx.project.maps[parent.mapId] && parent.mapId !== first.id ? linkChild(parent.mapId, parent.spec, parent.result, spec, result, sideTo.get(name) ?? sideFrom(parent.mapId), door) : "";
        notes.push(`「${name}」(${kind ? `${world!.id} ${kind.id}` : `${spec.type}${spec.style ? `·${spec.style}` : ""}`}, ${first.id}) 지음${link ? ` — ${link}` : ""}`);
        map = env.ctx.project.maps[first.id];
        prev = { mapId: first.id, spec, result };
        if (!isInside(spec)) outdoors.push(prev);
        continue;
      }
      const known = session.places.get(map.id);
      if (parent.mapId !== map.id && env.ctx.project.maps[parent.mapId] && walkGame(env.ctx.project, [map.id]).unreached.includes(map.id)) {
        // 이미 선 맵은 맵이 사실이다 — 실내 맵은 실내로, 바깥 맵은 바깥 종류로 잇는다(이름으로 추측한 종류가 맵과 어긋나면 맵을 따른다).
        const byName = placeSpecFor(map.name ?? name, env.ctx.project, facts);
        const indoor = isIndoorMap(map);
        const spec = known?.spec ?? (byName && isInside(byName) === indoor ? byName : { type: indoor ? "interior" as const : "village" as const, name: map.name ?? name, size: "small" as const });
        const result: PlaceBuildResult = known?.result ?? { ok: true, mapIds: [map.id], summary: "", warnings: [], missingArt: [], calls: [] };
        notes.push(`「${map.name ?? map.id}」 잇기 — ${linkChild(parent.mapId, parent.spec, parent.result, spec, result, sideTo.get(name) ?? sideFrom(parent.mapId), door)}`);
      }
      prev = recordOf(map.id);
      if (!kind?.indoor && !(prev.spec && isInside(prev.spec))) outdoors.push(prev);
    }
    // 역할 건물 가운데 청사진이 방을 적지 않은 것(가게·여관…)은 빌더가 방을 지어 그 문에 잇는다 — 세지 않는 방이다(place/programMark.ts).
    if (world && programs) {
      notes.push(...await layProgramRooms(run, world, (parentMapId, name, roomMapId, entrance, door) =>
        linkChild(parentMapId, undefined, undefined, { type: "interior", name }, { ok: true, mapIds: [roomMapId], entrance: { mapId: roomMapId, ...entrance }, summary: "", warnings: [], missingArt: [], calls: [] }, undefined, door)));
      // 빈칸은 덮지 않고 적는다: 실내 종류가 없는 역할(사막의 살림집)은 없는 그림 장부에, 나머지(못 놓은 역할·집 상한)는 턴 기록에.
      const gaps = programGaps(env.ctx.project);
      const decl = world.program!.decl;
      recordArtGaps(session, gaps.filter((g) => g.kind === "no-room-kind" && g.at).map((g) => ({
        theme: `${world.id}/${g.role}`, chipset: world.tilesetId, want: "room-kind", wanted: `${decl.roles[g.role]?.ko ?? g.role} 실내`,
        where: `${g.place} ${g.at!.x},${g.at!.y}`, standIn: "none", by: "program-rooms", note: g.detail,
      })));
      const rest = gaps.filter((g) => g.kind !== "no-room-kind");
      if (rest.length) env.emit({ type: "execution_status", name: "v2.program-gap", ok: false, summary: `목적표 빈칸 ${rest.length}건: ${rest.map((g) => g.detail).join(" / ").slice(0, 600)}`, data: { gaps: rest } });
      if (gaps.length) notes.push(`목적표 빈칸 ${gaps.length}건 — ${gaps.map((g) => g.detail).join(" / ").slice(0, 400)}`);
    }
    // 맨 앞에 한 줄로 — 끝맺음이 이 목록을 700자에서 자른다.
    if (untyped.length) notes.unshift(`NOT built, place type unknown: ${untyped.map((n) => `"${n}"`).join(", ")}. Build each with make_place and a type (interior, village, dungeon, cave).`);
    await yieldToLoop();
    for (const n of retireBlankStart(run, env.request.project)) notes.push(n);
    // 게임은 목록의 첫 장소에서 시작한다 — 바깥 장소를 먼저 지어 시작이 다른 장소에 가 있으면 첫 장소로 옮긴다(이번에 지은 세계 장소일 때만).
    const firstMap = listed[0] ? mapOf(listed[0].name, true) : undefined;
    const firstRecord = firstMap ? session.places.get(firstMap.id) : undefined;
    if (firstMap && firstRecord?.builder === "world" && env.ctx.project.startMapId !== firstMap.id && session.places.get(env.ctx.project.startMapId)?.builder === "world") {
      const spot = (firstRecord.result.state as { start?: { x: number; y: number } } | undefined)?.start ?? firstRecord.result.entrance;
      if (spot && run.call("set_start_position", { mapId: firstMap.id, x: spot.x, y: spot.y }).ok) notes.push(`시작을 첫 장소 「${firstMap.name}」로 옮김`);
    }
    // 위험한 종류(★)의 세계 장소에 보이는 적·보물상자 — 잇기가 끝난 뒤에(이동 칸 자리를 피한다). 이미 둔 맵은 건너뛴다.
    // staticOutdoor 세계(예: 조선)의 야외 캔버스 맵은 builder === "joseon" 으로 기록되므로 청사진 places[].kind 로도 위험 종류를 확인한다.
    if (world) {
      const bpPlaces = env.ctx.project.gameBlueprint?.places ?? [];
      for (const [mapId, rec] of session.places) {
        const map = env.ctx.project.maps[mapId];
        if (!map || session.stockedPlaces.has(mapId)) continue;
        const stateKind = rec.builder === "world" ? String((rec.result.state as { kind?: string } | undefined)?.kind ?? "") : "";
        const bpKind = !stateKind
          ? bpPlaces.find((p) => {
            const k = sameKey(p.name);
            return (map.name && sameKey(map.name) === k) || (rec.spec.name && sameKey(rec.spec.name) === k);
          })?.kind ?? ""
          : "";
        const kind = worldKind(world, stateKind || bpKind);
        if (!kind?.danger) continue;
        session.stockedPlaces.add(mapId);
        const placed = populateWorldPlace(run, mapId, rec.result.entrance, rec.spec.salt ?? 1, (gap) => session.missingArt.add(gap));
        if (placed) notes.push(placed);
        await yieldToLoop();
      }
    }
    // 옮긴 조사 이벤트를 이름이 가리키는 물건(책상·쪽지…)·문 그림 칸으로 — 빈 맵에서는 물건이 없어 아무 칸이었다.
    // 시작이 새 방으로 옮겨진 뒤에 돈다(걸어 닿는지는 시작점에서 잰다).
    for (const { mapId, ids } of settle) { const rep = repairEventReach(run, mapId, ids); if (rep.moved.length) notes.push(`옮긴 이벤트 자리 맞춤: ${rep.moved.join(", ").slice(0, 300)}`); }
    if (notes.length) await env.checkpoint("auto_places");
    return notes;
  };
  // 지은 장소 잇기(2026-10-30 씬 벤치 sc-1030a terra river-village r2·r3): 「강가 어촌을 새로 만들어서 지금 마을과 이어 줘」에 조수가 어촌을 짓고
  // create_transfer_pair 를 버들마을 (35,14)·(20,29)에 불렀다가 「안전한 출입구를 만들 수 없다」로 거절당한 채 끝냈다 — 어촌은 어느 맵에서도 들어갈 수 없었고
  // 판정자는 「버들마을로 가는 출입구 없음」(blocker)이라 했다. 규칙: 이번 실행에 지은 장소 맵이 시작에서 걸어 닿지 않으면, 요청 글에 이름이 나온 맵
  // (없으면 요청 때 보던 맵, 그것도 이번에 지은 맵이면 시작 맵)과 make_game 의 잇기(linkChild: 문 그림·길 끝·칩셋 문 → 그림 없는 이동 칸)로 잇는다.
  // 길 끝에 세운 「막힌 길」 표지(ev_dead_end_*)는 잇기 전에 걷는다 — 표지가 길 끝 칸을 차지해 자리 고르기가 길 끝을 못 썼다. 남은 막힌 길은 마감이 다시 세운다.
  session.linkBuiltPlaces = async () => {
    const notes: string[] = [];
    const project0 = env.ctx.project;
    const built = new Map<string, PlaceRecord>();
    for (const [mapId, rec] of session.places) if (project0.maps[mapId] && rec.result.mapIds[0] === mapId) built.set(mapId, rec);
    if (!built.size) return notes;
    const taskText = String(task ?? "");
    const named = Object.values(project0.maps).filter((m) => !built.has(m.id) && m.name && m.name.length >= 2 && taskText.includes(m.name)).map((m) => m.id);
    const cur = env.ctx.currentMapId && !built.has(env.ctx.currentMapId) ? env.ctx.currentMapId : undefined;
    const parent = named[0] ?? cur ?? project0.startMapId;
    if (!project0.maps[parent] || built.has(parent)) return notes;
    for (const [mapId, rec] of built) {
      if (!walkGame(env.ctx.project, [mapId]).unreached.includes(mapId)) continue;
      // 막힌 길 표지 걷기(두 맵).
      const strip = (id: string) => {
        const m = env.ctx.project.maps[id];
        if (!m || !(m.events ?? []).some((e) => e.id.startsWith(DEAD_END_PREFIX))) return;
        env.ctx.project = { ...env.ctx.project, maps: { ...env.ctx.project.maps, [id]: { ...m, events: m.events.filter((e) => !e.id.startsWith(DEAD_END_PREFIX)) } } } as Project;
      };
      strip(parent); strip(mapId);
      const side = (["south", "east", "west", "north"] as const).find((d) => !!edgeCell(env.ctx.project, env.ctx.project.maps[parent]!, d)) ?? "south";
      const link = linkChild(parent, undefined, undefined, rec.spec, rec.result, side);
      const ok = !walkGame(env.ctx.project, [mapId]).unreached.includes(mapId);
      notes.push(`「${env.ctx.project.maps[mapId]?.name ?? mapId}」 시작에서 닿지 않아 「${env.ctx.project.maps[parent]?.name ?? parent}」와 이음 — ${link}${ok ? "" : " (그래도 닿지 않음)"}`);
    }
    if (notes.length) await env.checkpoint("link_built_places");
    return notes;
  };
}
