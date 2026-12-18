// 조수 v2 상위 동사 둘 — 「말을 걸고 → 보스전」과 「대사 → 엔딩」을 한 번에 짓는다(2026-10-30 갈고리 H5 가 짚은 빈칸).
//
// 왜: 씬 벤치 terra 판(omo-loop-1030b boss-room·ending)은 이 두 장면을 하위 도구(upsert_enemy·upsert_troop·patch_event_page·
// get_event·define_ending)로 한 칸씩 조립하다 거절을 쌓았다(get_event 44·patch_event_page 22·upsert_troop 거절 4). 모델은 내용(누가·무슨 말·어디)만
// 주고, 함수가 기존 결정적 도구(add_people 의 buildPeople·ensureFoeTroop·upsert_event·define_ending)를 맞게 채워 부른다.
//
//  add_boss_encounter: 보스 인물을 세우고(이미 있으면 대사만 바꾼다) 말 거는 페이지 끝에 보스전(도망 불가)을 붙인다. 적 그룹은
//    troopId → 이름이 맞는 DB 적 → 이름·외형 낱말의 적 그림 순으로 고르고 시작 파티에 맞춘 세기로 만든다(ensureFoeTroop). 이기면
//    격파 스위치(sw_<이벤트 id>_beaten)를 켜고 afterWin 대사, 그 뒤로는 사라지거나(기본) laterTalk 를 말한다. 지면 끝맺음
//    bossDefeatReturns 가 보스 방 앞으로 돌려보낸다.
//  add_ending_scene: 엔딩 정의(define_ending, 에필로그·마지막 제목)를 만들고, 그 맵에 대사 줄 + triggerEnding 을 거는 이벤트를 둔다.
//    언제: afterSwitchId(또는 after 낱말이 맞는 격파·처치 스위치)가 켜진 뒤 맵에 들어오면 자동, talkTo 가 있으면 그 인물에게 말 걸 때.
//    둘 다 없으면 시작하자마자 끝나는 엔딩을 만들지 않으려고 거절한다.
import type { GameEvent, GameMap, Project } from "@/project/types";
import type { BuildRun, ContentBuildResult, EventBeat } from "../shared/types";
import { buildEvent } from "./events";
import { buildPeople } from "../place/people";
import { eventsOf } from "../place/cells";
import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import {
  findGiantBossCharsetAsset,
  findGiantBossCharsetSemantic,
  giantBossMatchesEnemy,
  giantBossPageGraphic,
  matchGiantBossCharset,
} from "@/assets/giantBossCharsets";
import { activeToolLockRegion } from "@/editor/tools/types";
import { fitGiantBossPlacement } from "@/project/giantBossPlacement";
import { ensureFoeTroop, enemyArtFor } from "../place/builders/dungeonFoes";
import { bossArtInUse, currentFoe, distinctBossFoe, leadEnemyId, namedFoe, namedFoeArt, wantedArtName } from "./currentFoes";
import { foeGraphic } from "./stepFoes";
import { artGapLine, parseArtGap } from "@/project/artGap";
import { pickTroops } from "@/editor/tools/jrpgVolumeTools";
import { reachableCells } from "../judge/eventReach";
import { findMapId } from "../loop/argGuard";
import { nameScore } from "../todo/names";
import { findBarSpot } from "../place/barSpot";
import { findMap } from "./blueprint";
import { listMonsterResources } from "@/assets/monsterResourceCatalog";
import { expandMonsterShorthand } from "@/assets/assetShorthand";

type Obj = Record<string, unknown>;
type Pt = { x: number; y: number };

export interface BossEncounterSpec {
  readonly mapId?: string;
  readonly boss: { readonly name: string; readonly where?: string; readonly at?: Pt; readonly looks?: string; readonly enemy?: string; readonly troopId?: string;
    /** 길을 막고 선 적 — 돌아갈 길이 없는 가장 가까운 길목으로 옮겨 세운다(place/barSpot.ts). */ readonly blocks?: boolean };
  readonly lines: readonly string[];
  readonly afterWin?: readonly string[];
  readonly laterTalk?: readonly string[];
}

export interface EndingSceneSpec {
  readonly mapId?: string;
  readonly title: string;
  /** 장면을 무대로 — add_event 와 같은 비트(사람이 모여 걸어오고, 감정 표시, 음악). 있으면 lines 는 그 뒤 대사로 붙는다. */
  readonly beats?: readonly EventBeat[];
  readonly lines: readonly (string | { readonly who?: string; readonly text: string })[];
  readonly epilogue?: readonly string[];
  readonly talkTo?: string;
  readonly afterSwitchId?: string;
  readonly after?: string;
}

const clean = (lines: readonly unknown[] | undefined): string[] => (lines ?? []).map((l) => String(l ?? "").trim()).filter(Boolean).slice(0, 12);
const result = (ok: boolean, run: BuildRun, firstCall: number, summary: string, warnings: string[], mapIds: string[], eventIds: { mapId: string; eventId: string }[] = []): ContentBuildResult =>
  ({ ok, mapIds, summary, warnings: warnings.filter((w) => !parseArtGap(w)), missingArt: warnings.filter((w) => !!parseArtGap(w)), calls: run.calls.slice(firstCall), eventIds });

function ensureSwitch(project: Project, id: string, name: string): Project {
  const list = (project.switches ?? []) as { id: string; name: string }[];
  return list.some((s) => s.id === id) ? project : { ...project, switches: [...list, { id, name }] } as Project;
}
function replaceEvent(project: Project, mapId: string, ev: GameEvent): Project {
  const map = project.maps[mapId]!;
  const events = (map.events ?? []).some((e) => e.id === ev.id) ? map.events.map((e) => e.id === ev.id ? ev : e) : [...(map.events ?? []), ev];
  return { ...project, maps: { ...project.maps, [mapId]: { ...map, events } as GameMap } } as Project;
}
const triggerOf = (ev: GameEvent, page: { trigger?: unknown }) => ((page.trigger as { kind?: string } | undefined)?.kind ?? (ev.trigger as { kind?: string } | undefined)?.kind);

/** 보스 적 그룹: troopId → 이름이 맞는 DB 적(그 적 하나의 그룹이 있으면 그것) → 이름·외형 낱말의 그림으로 시작 파티에 맞춘 보스 그룹. */
function bossTroop(run: BuildRun, spec: BossEncounterSpec["boss"], warnings: string[]): string | undefined {
  const project = run.ctx.project;
  if (spec.troopId && project.database.troops.some((t) => t.id === spec.troopId)) return spec.troopId;
  if (spec.troopId) warnings.push(`적 그룹 ${spec.troopId} 이 없다 — 이름으로 골랐다`);
  // 모델이 [Available enemy/monster sprites] 의 monsterResourceId 를 boss.enemy 로 직접 넘긴 경우 그대로 쓴다.
  if (spec.enemy) {
    const exactMonsterId = expandMonsterShorthand(spec.enemy);
    const exactRes = listMonsterResources(project).find((m) => m.resourceId === exactMonsterId);
    if (exactRes) {
      const existingByArt = project.database.enemies.find((e) => e.monsterResourceId === exactRes.resourceId);
      if (existingByArt) return ensureFoeTroop(run, existingByArt.id, "boss", pickTroops(project, undefined).boss, spec.name);
      const slug = exactRes.resourceId.replace(/[^a-z0-9]+/giu, "_").replace(/^_|_$/gu, "").slice(0, 24) || "custom";
      const hash = [...exactRes.resourceId].reduce((h, ch) => Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0, 2166136261).toString(36).slice(0, 6);
      const enemyId = `enemy_v2_boss_${slug}_${hash}`;
      const troopId = `troop_v2_boss_${slug}_${hash}`;
      const made = run.call("upsert_enemy", { enemy: { id: enemyId, name: spec.name, monsterResourceId: exactRes.resourceId, stats: { maxHp: 120, attack: 20, defense: 10, mind: 12, agility: 12 } }, role: "boss" });
      if (made.ok) {
        const tr = run.call("upsert_troop", { troop: { id: troopId, name: spec.name, enemyIds: [enemyId] } });
        if (tr.ok) return troopId;
      }
    }
  }
  const named = project.database.enemies.find((e) => nameScore(spec.name, String(e.name ?? "")) >= 3) ?? project.database.enemies.find((e) => nameScore(spec.enemy ?? spec.name, String(e.name ?? "")) > 0 && (e.id.startsWith("enemy_v2_boss_") || e.id.startsWith("enemy_boss")));
  if (named) {
    const own = project.database.troops.find((t) => { const ids = [...(t.enemyIds ?? []), ...(t.members ?? []).map((m) => m.enemyId)]; return ids.length === 1 && ids[0] === named.id; });
    if (own) return own.id;
  }
  // 이름·생김새가 그림 하나를 짚었고 그 그림이 어느 묶음에든 있으면 그 그림 그대로(story/currentFoes.namedFoeArt) — 대역을 세우지 않는다.
  const said = named ? undefined : namedFoeArt(project, `${spec.enemy ?? ""} ${spec.name} ${spec.looks ?? ""}`);
  if (said) return ensureFoeTroop(run, said, "boss", pickTroops(project, undefined).boss, spec.name);
  const wanted = named?.id ?? enemyArtFor(project, `${spec.enemy ?? ""} ${spec.name} ${spec.looks ?? ""}`) ?? ["enemy_knight_fallen", "enemy_demon_lord"].find((id) => project.database.enemies.some((e) => e.id === id));
  if (!wanted) return undefined;
  // 글이 짚은 적(named · enemyArtFor)은 그림이 어느 묶음에든 있으면 그대로, 없으면 가장 가까운 현행 종이 그 이름으로 서고 바란 그림은 없는 그림 줄로 남는다.
  // 스스로 고른 기본값(낱말이 없을 때의 타락한 기사·마왕)은 현행 세트에서만.
  const told = named?.id ?? enemyArtFor(project, `${spec.enemy ?? ""} ${spec.name} ${spec.looks ?? ""}`);
  const drawn = told ? namedFoe(project, wanted) : currentFoe(project, wanted);
  // 게임 안에서 보스 그림은 하나씩: 바란 그림이 없어 대역으로 접혔거나(리치·마왕 → 어둠 망령) 낱말이 없어 기본 그림으로 온 보스가
  // 이 게임의 다른 보스와 같은 그림이면 남은 그림의 가까운 종으로 세운다. 낱말이 짚은 그림 그대로면 바꾸지 않는다.
  const folded = !named && (!!drawn?.wanted || !told);
  const art = folded && drawn ? distinctBossFoe(project, drawn.enemyId, bossArtInUse(project), () => false, `${String((run.ctx as { lookKey?: string }).lookKey ?? project.meta?.title ?? "")}|boss`) : drawn?.enemyId ?? wanted;
  if (drawn?.wanted) warnings.push(artGapLine({ want: "boss", wanted: drawn.wanted, where: spec.name, standIn: project.database.enemies.find((e) => e.id === art)?.name ?? art, by: "add_boss_encounter" }));
  if (!told) warnings.push(`「${spec.name}」에 맞는 적 그림 낱말이 없어 ${art} 그림으로 세웠다 — 다른 그림이면 enemy 에 낱말(해골·늑대·용…)을 준다`);
  return ensureFoeTroop(run, art, "boss", pickTroops(project, undefined).boss, spec.name);
}

export function buildBossEncounter(run: BuildRun, spec: BossEncounterSpec): ContentBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const name = String(spec.boss?.name ?? "").trim();
  const lines = clean(spec.lines);
  if (!name) return result(false, run, first, "boss.name(보스 이름)이 필요하다", warnings, []);
  if (!lines.length) return result(false, run, first, "lines(싸우기 전 보스 대사 1줄 이상)가 필요하다", warnings, []);
  const mapId = findMapId(run.ctx.project, spec.mapId) ?? (spec.mapId && run.ctx.project.maps[spec.mapId] ? spec.mapId : run.ctx.currentMapId);
  if (!mapId || !run.ctx.project.maps[mapId]) return result(false, run, first, `맵 「${spec.mapId ?? ""}」 을 찾지 못했다 — mapId(또는 맵 이름)를 준다`, warnings, []);
  // 이 맵에 이미 보스전(던전 빌더의 보스·청사진 단계 전투)이 있으면 그것을 보스로 꾸민다 — 옆에 두 번째 보스를 세우지 않는다.
  // 그 싸움의 적 그룹은 그대로 두고, 모델이 boss.troopId 를 줄 때만 바꾼다.
  const adopted = adoptExistingBoss(run, mapId, spec, name, lines, warnings);
  if (adopted) return result(true, run, first, adopted.summary, warnings, [mapId], [{ mapId, eventId: adopted.eventId }]);
  const troopId = bossTroop(run, spec.boss, warnings);
  if (!troopId) return result(false, run, first, `「${name}」 보스 적 그룹을 만들지 못했다 — boss.troopId 를 주거나 boss.enemy 에 적 낱말을 준다`, warnings, [mapId]);
  // 사람: 이미 그 이름이 이 맵에 있으면 대사만 바꾼다(buildPeople 규칙).
  const people = buildPeople(run, [{ role: name, name, ...(spec.boss.where ? { where: spec.boss.where } : {}), ...(spec.boss.at ? { at: spec.boss.at } : {}), ...(spec.boss.looks ? { looks: spec.boss.looks } : {}), firstTalk: lines, movement: "still" } as never], mapId);
  warnings.push(...people.warnings);
  const map = run.ctx.project.maps[mapId]!;
  let ev = (people.eventIds ?? []).map((r) => run.ctx.project.maps[r.mapId]?.events?.find((e) => e.id === r.eventId)).find((e): e is GameEvent => !!e)
    ?? eventsOf(map).filter((e) => nameScore(name, String(e.name ?? "")) >= 3).at(-1);
  if (!ev) return result(false, run, first, `「${name}」 인물을 세우지 못했다: ${people.summary}`, warnings, [mapId]);
  // 길을 막고 선 적: 선 칸이 길을 끊지 않으면 가장 가까운 길목으로 옮긴다 — 거절하지 않고 고쳐 놓고 알린다(모델이 읽는 글이라 영어).
  let bars = "";
  let intentionallyBars = false;
  let body: { width: number; height: number } | undefined;
  // 청사진의 싸우는 단계인데 마지막이 아니고 다음 단계가 같은 맵에 있으면, 모델이 blocks 를 말하지 않아도 그 다음 단계로 가는 길을 막고 선다
  // (청사진이 «이겨야 지나간다» 고 정해 둔 것이다 — 요청 글은 보지 않는다). blocks:false 를 주면 그대로 둔다.
  // 왜(2026-11-16 r8 D5): 「길목을 막은 해골 병사」 를 add_boss_encounter 가 넓은 방 가운데 세워 플레이어가 옆으로 지나갔다.
  const pathBars = spec.boss.blocks === undefined && blueprintStepBars(run.ctx.project, mapId, name);
  if (spec.boss.blocks || pathBars) {
    const stood = { x: ev.x, y: ev.y };
    const spot = findBarSpot(run.ctx.project, map, stood, ev.id);
    if (!spot) warnings.push(`"${name}" does NOT bar the way: within 14 steps of (${stood.x},${stood.y}) no passage is 3 cells wide or less, so the player walks around it. Give boss.at on a narrower passage, or narrow the passage first.`);
    else {
      const moved = spot.at.x !== stood.x || spot.at.y !== stood.y ? run.call("move_event", { mapId, eventId: ev.id, x: spot.at.x, y: spot.at.y }) : undefined;
      const now = run.ctx.project.maps[mapId]?.events?.find((e) => e.id === ev!.id);
      if (now && now.x === spot.at.x && now.y === spot.at.y) {
        ev = now;
        intentionallyBars = true;
        if (spot.cells.length > 1) body = spot.footprint;
        bars = `${pathBars ? " It is a blueprint fight step with later steps on this map, so it stands in their way." : ""} It bars the way at (${ev.x},${ev.y})${moved ? ` — moved from (${stood.x},${stood.y}), the nearest spot with no way around` : ""}${body ? `; its body covers the ${spot.cells.length}-cell-wide passage (${spot.cells[0]!.x},${spot.cells[0]!.y})–(${spot.cells.at(-1)!.x},${spot.cells.at(-1)!.y})` : ""}: what lies beyond is reached only after winning.`;
      } else warnings.push(`"${name}" does NOT bar the way: it could not be moved to the passage at (${spot.at.x},${spot.at.y})${moved ? ` (${String(moved.summary).slice(0, 120)})` : ""}. Move it there with move_event.`);
    }
  }
  // 막으라고 하지 않은 적: 곁에 지킬 길목이 있는데 비켜 서 있으면 그것만 알린다(옮기지 않는다).
  if (!spec.boss.blocks) {
    const spot = findBarSpot(run.ctx.project, map, { x: ev.x, y: ev.y }, ev.id);
    if (spot?.guards && !spot.cells.some((c) => c.x === ev!.x && c.y === ev!.y)) bars = ` It does not bar the way (the player can walk around it); boss.blocks:true stands it on the passage at (${spot.at.x},${spot.at.y}).`;
  }
  const evId = ev.id;
  const sw = `sw_${evId}_beaten`;
  const win: Obj = { kind: "setSwitch", switchId: sw, value: true };
  // 전투 화면의 이름은 이 보스의 이름이다 — 같은 그림의 무리가 다른 이름으로 이미 있으면(동굴 빌더의 보스) 이 보스의 사본으로 싸운다.
  const own = nameFightAfter(run.ctx.project, troopId, name, evId, true);
  run.ctx.project = own.project;
  const battle: Obj = { kind: "battleProcessing", troopSource: "fixed", troopId: own.troopId, canEscape: false, canLose: false, branchOnResult: true,
    victoryBranch: [...clean(spec.afterWin).map((body) => ({ kind: "text", speaker: name, body })), win], defeatBranch: [], escapeBranch: [] };
  const pages = (ev.pages ?? []).filter((p) => p.id !== `${evId}_beaten`);
  // 맵에 선 모습은 싸울 때의 그 모습이다 — 사람 칩(붉은 머리 기사)으로 서서 유령으로 싸우지 않는다(2026-11-16 r6a P6). 그 적에 맵 그림이 없으면 고른 사람 칩 그대로.
  // 단, 3×3 거대 보스 걷기 시트(UndeadBoss1)에 매칭된 보스는 정지 배틀러로 덮어쓰지 않고 네이티브 48×48 걷기 칩 + 3×3 몸/충돌로 세운다.
  const resolvedLead = run.ctx.project.database.enemies.find((e) => e.id === leadEnemyId(run.ctx.project, own.troopId));
  const existingPageGraphic = ev.pages?.[0]?.graphic;
  const existingGiantRaw = findGiantBossCharsetAsset(existingPageGraphic?.sprite?.id);
  const existingSlot = decodeCharsetFrameIndex(typeof existingPageGraphic?.pattern === "number" ? existingPageGraphic.pattern : 1).characterIndex;
  const rawMatchedGiant =
    matchGiantBossCharset(spec.boss.enemy, { bossContext: true })
    ?? matchGiantBossCharset(name, { bossContext: true })
    ?? matchGiantBossCharset(spec.boss.looks, { bossContext: true });
  const matchedGiant = rawMatchedGiant && giantBossMatchesEnemy(rawMatchedGiant.characterIndex, resolvedLead, rawMatchedGiant.asset.textureKey)
    ? rawMatchedGiant
    : undefined;
  const existingGiant = existingGiantRaw && giantBossMatchesEnemy(existingSlot, resolvedLead, existingGiantRaw.textureKey)
    ? existingGiantRaw
    : undefined;
  const resetOverriddenGiantBody = Boolean(existingGiantRaw && !matchedGiant && !existingGiant);
  let giantLook: Record<string, unknown> | undefined;
  let giantPassRows: number | undefined;
  let giantCutsPassage = false;
  if (matchedGiant || existingGiant) {
    const slot = matchedGiant ? matchedGiant.characterIndex : existingSlot;
    const dir = (existingPageGraphic?.direction as "down" | "left" | "right" | "up" | undefined) ?? "down";
    const bossAsset = matchedGiant?.asset ?? existingGiant!;
    giantLook = giantBossPageGraphic(slot, dir, bossAsset.textureKey);
    const rawLock = run.ctx.lockRegion ?? activeToolLockRegion(run.ctx.project);
    const allowedBounds = rawLock && rawLock.mapId === mapId
      ? { left: rawLock.x, top: rawLock.y, right: rawLock.x + rawLock.width - 1, bottom: rawLock.y + rawLock.height - 1 }
      : undefined;
    const baseFitOpts = {
      footprint: bossAsset.footprint,
      passRows: bossAsset.passRows,
      ignoreEventId: ev.id,
      allowedBounds,
    };
    let fit = fitGiantBossPlacement(run.ctx.project, run.ctx.project.maps[mapId]!, { x: ev.x, y: ev.y }, {
      ...baseFitOpts,
      allowMove: !spec.boss.blocks && !pathBars && !spec.boss.at,
    });
    if (fit.moved) {
      const moved = run.call("move_event", { mapId, eventId: ev.id, x: fit.x, y: fit.y });
      const now = run.ctx.project.maps[mapId]?.events?.find((e) => e.id === ev!.id);
      if (moved.ok && now && now.x === fit.x && now.y === fit.y) {
        ev = now;
      } else {
        if (now) ev = now;
        fit = fitGiantBossPlacement(run.ctx.project, run.ctx.project.maps[mapId]!, { x: ev.x, y: ev.y }, {
          ...baseFitOpts,
          allowMove: false,
        });
      }
    }
    if (!body) {
      body = fit.footprint;
      giantPassRows = fit.passRows;
    }
    giantCutsPassage = Boolean(fit.cutsPassage) && !intentionallyBars;
  }
  const bossEv = ev;
  const look = giantLook ?? foeGraphic(run.ctx.project, own.troopId ?? "");
  let attached = 0;
  const fought = pages.map((p) => {
    if (triggerOf(bossEv, p) !== "action") return p;
    const cmds = ((p.commands ?? []) as unknown as Obj[]).filter((c) => c.kind !== "battleProcessing" && !(look && c.kind === "changeFace"));
    attached += 1;
    const basePage = { ...p };
    if (intentionallyBars) delete basePage.overlapForbidden;
    if (resetOverriddenGiantBody && !body) {
      delete basePage.footprint;
      delete basePage.passRows;
    }
    return {
      ...basePage,
      ...(look ? { graphic: look } : {}),
      ...(body ? { footprint: body } : {}),
      ...(giantPassRows !== undefined ? { passRows: giantPassRows } : {}),
      ...(giantCutsPassage ? { overlapForbidden: false } : {}),
      commands: [...cmds, structuredClone(battle)] as unknown as typeof p.commands,
    };
  });
  // 사람 칩을 쓰지 않으니 그 칩의 «없는 그림» 줄은 뺀다(전투 그림의 빈자리는 bossTroop 가 이미 적었다).
  if (look) for (let i = warnings.length - 1; i >= 0; i -= 1) if (parseArtGap(warnings[i]!)?.want === "person") warnings.splice(i, 1);
  if (!attached) return result(false, run, first, `「${name}」(${ev.id}) 에 말 거는 페이지가 없다`, warnings, [mapId]);
  const later = clean(spec.laterTalk);
  const gone = { ...structuredClone(fought[0]!), id: `${ev.id}_beaten`, name: "격파 뒤", conditions: [{ kind: "switch", switchId: sw, value: true }],
    ...(later.length ? {} : { graphic: { transparent: true }, priority: "below" }), ...(body ? { footprint: { width: 1, height: 1 }, passRows: 1 } : {}), trigger: { kind: "action" },
    commands: later.map((body) => ({ kind: "text", speaker: name, body })) } as unknown as (typeof fought)[number];
  let next = replaceEvent(run.ctx.project, mapId, { ...ev, pages: [...fought, gone] } as GameEvent);
  next = ensureSwitch(next, sw, `${name} 격파`);
  run.ctx.project = next;
  const troop = next.database.troops.find((t) => t.id === own.troopId);
  return result(true, run, first, `보스 「${name}」 ${map.name}(${ev.x},${ev.y}) [${ev.id}] — 말을 걸면 대사 ${lines.length}줄 뒤 보스전(${troop?.name ?? own.troopId} [${own.troopId}], 도망 불가), 이기면 ${sw} 켜고 ${later.length ? "다시 말 걸면 뒤 대사" : "사라진다"}. 지면 보스 방 앞에서 다시(끝맺음).${bars}`, warnings, [mapId], [{ mapId, eventId: ev.id }]);
}

/**
 * 맵에 이미 있는 도망 못 치는 보스전 이벤트(던전 빌더 `<맵>_boss`·보스 그룹). 모델이 자리를 주면 그 둘레 4칸 안의 것만.
 * 왜(2026-10-30 jb1a·jb1c terra jrpg): add_boss_encounter 가 동굴 빌더의 마왕(47,9) 바로 아래 (47,10)에 두 번째 「마왕」을 세웠고,
 * 단계 이벤트는 첫 보스의 승리 스위치를, 모델이 붙인 엔딩은 둘째 보스의 스위치를 읽어 엔딩 길이 둘로 갈렸다.
 */
function existingBossEvent(project: Project, mapId: string, at?: Pt): GameEvent | undefined {
  const map = project.maps[mapId];
  const bossy = (ev: GameEvent): boolean => {
    const idLower = ev.id.toLowerCase();
    let fight = false, named = idLower === "boss" || idLower.endsWith("_boss") || idLower.includes("_boss_");
    const visit = (node: unknown): void => {
      if (Array.isArray(node)) { node.forEach(visit); return; }
      if (!node || typeof node !== "object") return;
      const cmd = node as Obj;
      if (cmd.kind === "battleProcessing" && cmd.canEscape === false) {
        fight = true;
        if (String(cmd.troopId ?? "").toLowerCase().includes("boss")) named = true;
      }
      for (const v of Object.values(cmd)) if (v && typeof v === "object") visit(v);
    };
    visit(ev.pages ?? []);
    return fight && named;
  };
  const near = (ev: GameEvent) => !at || Math.max(Math.abs(ev.x - at.x), Math.abs(ev.y - at.y)) <= 4;
  return eventsOf(map).find((ev) => bossy(ev) && near(ev));
}

/** existingBossEvent 를 보스로 꾸민다: 이름, 싸우기 전 대사(보스 이름 화자), 고른 그룹, 이긴 뒤 대사. 되풀이 안전(전에 단 이 화자 대사는 바꾼다). */
function adoptExistingBoss(run: BuildRun, mapId: string, spec: BossEncounterSpec, name: string, lines: string[], warnings: string[]): { summary: string; eventId: string } | undefined {
  const ev = existingBossEvent(run.ctx.project, mapId, spec.boss.at);
  if (!ev) return undefined;
  // 모델이 바란 모습(enemy · 이름 · looks 의 적 낱말)이 이 싸움의 그림과 다른가 — r6a P6: «해골 종지기» 가 던전의 푸른 용으로 서고 싸웠는데 알리지 않았다.
  const artOf = (id: string | undefined) => (run.ctx.project.database.enemies.find((e) => e.id === id) as { monsterResourceId?: string } | undefined)?.monsterResourceId;
  let hadTroop: string | undefined;
  const seek = (node: unknown): void => {
    if (Array.isArray(node)) { node.forEach(seek); return; }
    if (!node || typeof node !== "object") return;
    const cmd = node as Obj;
    if (cmd.kind === "battleProcessing" && cmd.canEscape === false && typeof cmd.troopId === "string") hadTroop ??= cmd.troopId;
    for (const v of Object.values(cmd)) if (v && typeof v === "object") seek(v);
  };
  seek(ev.pages ?? []);
  const had = run.ctx.project.database.troops.find((t) => t.id === hadTroop);
  const hadLead = leadEnemyId(run.ctx.project, had?.id);
  const hadName = run.ctx.project.database.enemies.find((e) => e.id === hadLead)?.name ?? had?.name ?? "the dungeon's boss";
  const told = `${spec.boss.enemy ?? ""} ${name} ${spec.boss.looks ?? ""}`;
  // 이름·생김새가 짚은 그림이 어느 묶음에든 있으면 그 그림(대역 없이) — 모델이 그렇게 적은 것이라 boss.enemy 가 없어도 바꾼다.
  const namedArt = spec.boss.troopId ? undefined : namedFoeArt(run.ctx.project, told);
  const wanted = spec.boss.troopId ? undefined : namedArt ?? enemyArtFor(run.ctx.project, told);
  const drawn = namedArt ? { enemyId: namedArt } : wanted ? namedFoe(run.ctx.project, wanted) : undefined;
  const differs = !!wanted && artOf(drawn?.enemyId ?? wanted) !== artOf(hadLead);
  let figure = "";
  let swapTo: string | undefined;
  if (differs && (!drawn || drawn.wanted)) warnings.push(artGapLine({ want: "boss", wanted: drawn?.wanted ?? wantedArtName(run.ctx.project, wanted!), where: name, standIn: hadName, by: "add_boss_encounter" }));
  else if (differs) swapTo = ensureFoeTroop(run, drawn!.enemyId, "boss", had?.id ?? pickTroops(run.ctx.project, undefined).boss, name);
  const said = (list: unknown[]) => list.filter((c) => !((c as Obj).kind === "text" && (c as Obj).speaker === name));
  const talk = lines.map((body) => ({ kind: "text", speaker: name, body }));
  const won = clean(spec.afterWin).map((body) => ({ kind: "text", speaker: name, body }));
  let sw: string | undefined;
  let fightTroop: string | undefined;
  let currentPageTroop: string | undefined;
  let currentPageDressedBoss = false;
  const dress = (list: unknown[]): unknown[] => {
    const out: unknown[] = [];
    for (const raw of said(list)) {
      const cmd = { ...(raw as Obj) };
      if (cmd.kind === "battleProcessing") {
        if (cmd.canEscape === false) {
          currentPageDressedBoss = true;
          out.push(...structuredClone(talk));
          const pick = spec.boss.troopId && run.ctx.project.database.troops.some((t) => t.id === spec.boss.troopId) ? spec.boss.troopId : swapTo;
          if (pick) cmd.troopId = pick;
          const tId = String(cmd.troopId ?? "");
          if (tId) {
            currentPageTroop ??= tId;
            fightTroop ??= tId;
          }
          if (Array.isArray(cmd.victoryBranch)) { cmd.victoryBranch = [...structuredClone(won), ...said(cmd.victoryBranch)]; sw ??= (cmd.victoryBranch as Obj[]).find((c) => c.kind === "setSwitch")?.switchId as string | undefined; }
        } else if (typeof cmd.troopId === "string" && cmd.troopId) {
          currentPageTroop ??= cmd.troopId;
        }
      }
      const win = cmd.kind === "fork" && (cmd.condition as Obj | undefined)?.kind === "battleResult" && (cmd.condition as Obj).result === "victory";
      if (win && Array.isArray(cmd.then)) { cmd.then = [...structuredClone(won), ...said(cmd.then)]; sw ??= (cmd.then as Obj[]).find((c) => c.kind === "setSwitch")?.switchId as string | undefined; }
      for (const [k, v] of Object.entries(cmd)) if (Array.isArray(v) && !(win && k === "then") && k !== "victoryBranch" && (k === "then" || k === "else" || k === "commands" || k.endsWith("Branch"))) cmd[k] = dress(v);
      out.push(cmd);
    }
    return out;
  };
  const hasBattle = (node: unknown): boolean => {
    if (Array.isArray(node)) return node.some(hasBattle);
    if (!node || typeof node !== "object") return false;
    const obj = node as Obj;
    if (obj.kind === "battleProcessing") return true;
    return Object.values(obj).some((v) => v && typeof v === "object" && hasBattle(v));
  };
  const dressedPages = (ev.pages ?? []).map((p) => {
    if (!hasBattle(p.commands ?? [])) {
      return { ...p, battlePage: false as const, pageDressedBoss: false, pageTroop: undefined };
    }
    currentPageTroop = undefined;
    currentPageDressedBoss = false;
    const commands = dress((p.commands ?? []) as unknown[]) as typeof p.commands;
    return { ...p, battlePage: true as const, pageDressedBoss: currentPageDressedBoss, pageTroop: currentPageTroop, commands };
  });
  // 이름으로 고른 적으로 바꿨거나 각 페이지의 트룹이 3×3 거대 보스와 같은 종일 때만 3×3 거대 보스 칩·발자국을 얹는다.
  const requestedGiant = !spec.boss.troopId
    ? (matchGiantBossCharset(spec.boss.enemy, { bossContext: true })
      ?? matchGiantBossCharset(name, { bossContext: true })
      ?? matchGiantBossCharset(spec.boss.looks, { bossContext: true }))
    : undefined;
  const rawLock = run.ctx.lockRegion ?? activeToolLockRegion(run.ctx.project);
  const lockBounds = rawLock && rawLock.mapId === mapId
    ? { left: rawLock.x, top: rawLock.y, right: rawLock.x + rawLock.width - 1, bottom: rawLock.y + rawLock.height - 1 }
    : undefined;
  const fitByAssetKey = new Map<string, ReturnType<typeof fitGiantBossPlacement>>();
  const fitForAsset = (asset: NonNullable<ReturnType<typeof findGiantBossCharsetAsset>>) => {
    let cached = fitByAssetKey.get(asset.textureKey);
    if (!cached) {
      cached = fitGiantBossPlacement(run.ctx.project, run.ctx.project.maps[mapId]!, { x: ev.x, y: ev.y }, {
        footprint: asset.footprint,
        passRows: asset.passRows,
        ignoreEventId: ev.id,
        allowMove: false,
        allowedBounds: lockBounds,
      });
      fitByAssetKey.set(asset.textureKey, cached);
    }
    return cached;
  };
  if (swapTo) figure = ` It now fights and stands as «${run.ctx.project.database.enemies.find((e) => e.id === leadEnemyId(run.ctx.project, swapTo))?.name ?? swapTo}» (the figure its name and looks describe) instead of «${hadName}»; send boss.troopId to keep a fight as it is.`;
  const pages = dressedPages.map(({ battlePage, pageDressedBoss, pageTroop, ...p }) => {
    if (!battlePage || !pageTroop) return p;
    const existingPageGiant = (() => {
      const asset = findGiantBossCharsetAsset(p.graphic?.sprite?.id);
      const idx = typeof p.graphic?.pattern === "number" ? decodeCharsetFrameIndex(p.graphic.pattern).characterIndex : 0;
      const semantic = asset ? findGiantBossCharsetSemantic(asset.textureKey, idx) : undefined;
      return asset && semantic ? { asset, semantic, characterIndex: idx } : undefined;
    })();
    if (!pageDressedBoss && !existingPageGiant) return p;
    const pLead = run.ctx.project.database.enemies.find((e) => e.id === leadEnemyId(run.ctx.project, pageTroop));
    const pageGiant = pageDressedBoss && requestedGiant && giantBossMatchesEnemy(requestedGiant.characterIndex, pLead, requestedGiant.asset.textureKey)
      ? requestedGiant
      : (existingPageGiant && giantBossMatchesEnemy(existingPageGiant.characterIndex, pLead, existingPageGiant.asset.textureKey) ? existingPageGiant : undefined);
    const pageFit = pageGiant ? fitForAsset(pageGiant.asset) : undefined;
    const stripStaleGiant = Boolean(existingPageGiant && !pageGiant);
    const baseP = { ...p };
    if (stripStaleGiant) {
      delete baseP.footprint;
      delete baseP.passRows;
    }
    const pLook = pageGiant
      ? giantBossPageGraphic(pageGiant.characterIndex, "down", pageGiant.asset.textureKey)
      : ((pageDressedBoss && swapTo) || stripStaleGiant) ? foeGraphic(run.ctx.project, pageTroop) : undefined;
    return {
      ...baseP,
      ...(pLook ? { graphic: pLook } : {}),
      ...(pageGiant && pageFit ? { footprint: pageFit.footprint, passRows: pageFit.passRows } : {}),
      ...(pageGiant && pageFit?.cutsPassage ? { overlapForbidden: false } : {}),
    };
  });
  run.ctx.project = nameFightAfter(replaceEvent(run.ctx.project, mapId, { ...ev, name, pages } as GameEvent), fightTroop, name, ev.id).project;
  const map = run.ctx.project.maps[mapId]!;
  const troop = run.ctx.project.database.troops.find((t) => t.id === fightTroop);
  return {
    eventId: ev.id,
    summary: `Boss «${name}» is the boss fight that was already on ${map.name ?? mapId} at (${ev.x},${ev.y}) [${ev.id}] — no second boss was placed. It now says ${lines.length} line(s) before the battle${troop ? ` (troop ${troop.name ?? troop.id} [${troop.id}])` : ""}${won.length ? ` and ${won.length} line(s) after winning` : ""}. Winning turns on ${sw ?? "its victory switch"}${sw ? ` — for an ending after this boss call add_ending_scene{afterSwitchId:"${sw}"}` : ""}.${figure}`,
  };
}

/**
 * 보스전의 무리와 앞장선 적을 이 보스의 이름으로 부른다 — 이 싸움만 쓰는 무리면 그 자리에서 이름을 바꾸고,
 * 다른 이벤트·조우표가 같이 쓰면 copy 일 때만 이 보스의 사본(무리 + 앞장선 적)을 만들어 그 id 를 돌려준다(아니면 그대로).
 * 왜(2026-11-15 확인 빌드 r5): 동굴 빌더의 보스를 «강의 주인 두꺼비» 로 꾸몄는데 전투 화면의 이름은 빌더의 «깊은 곳의 마왕» 이었다.
 * 새로 세운 보스도 같은 그림의 무리가 이미 있으면 그 무리(다른 이름)를 그대로 썼다.
 */
function nameFightAfter(project: Project, troopId: string | undefined, name: string, eventId: string, copy = false): { project: Project; troopId: string | undefined } {
  const troop = project.database.troops.find((t) => t.id === troopId);
  const leadId = troop?.members?.length ? troop.members[0]!.enemyId : troop?.enemyIds?.[0];
  const lead = project.database.enemies.find((e) => e.id === leadId);
  if (!troop || !lead || troop.name === name) return { project, troopId };
  const mark = `"troopId":${JSON.stringify(troop.id)}`;
  const shared = Object.values(project.maps).some((m) => (m.events ?? []).some((e) => e.id !== eventId && JSON.stringify(e.pages ?? []).includes(mark))
    || JSON.stringify([m.encounterTable ?? [], m.troopIds ?? [], m.fieldSpawns ?? []]).includes(JSON.stringify(troop.id)))
    || project.database.troops.some((t) => t.id !== troop.id && [...(t.enemyIds ?? []), ...(t.members ?? []).map((mm) => mm.enemyId)].includes(lead.id));
  const db = project.database;
  if (!shared) return { project: { ...project, database: { ...db, troops: db.troops.map((t) => (t.id === troop.id ? { ...t, name } : t)), enemies: db.enemies.map((e) => (e.id === lead.id ? { ...e, name } : e)) } } as Project, troopId };
  if (!copy) return { project, troopId };
  const tail = ([...name].reduce((h, ch) => (Math.imul(h, 31) + ch.charCodeAt(0)) >>> 0, 7) % 46656).toString(36);
  const ownTroop = `${troop.id}_${tail}`, ownEnemy = `${lead.id}_${tail}`;
  const swap = (id: string): string => (id === lead.id ? ownEnemy : id);
  const troopCopy = { ...structuredClone(troop), id: ownTroop, name, enemyIds: (troop.enemyIds ?? []).map(swap), ...(troop.members ? { members: troop.members.map((m) => ({ ...m, enemyId: swap(m.enemyId) })) } : {}) } as typeof troop;
  return { project: { ...project, database: { ...db, troops: [...db.troops.filter((t) => t.id !== ownTroop), troopCopy], enemies: [...db.enemies.filter((e) => e.id !== ownEnemy), { ...structuredClone(lead), id: ownEnemy, name }] } } as Project, troopId: ownTroop };
}

/** after 낱말·격파 스위치로 엔딩이 열릴 스위치 고르기. */
function pickAfterSwitch(project: Project, spec: EndingSceneSpec): string | undefined {
  const switches = (project.switches ?? []) as { id: string; name?: string }[];
  if (spec.afterSwitchId) return switches.some((s) => s.id === spec.afterSwitchId) ? spec.afterSwitchId : undefined;
  const beaten = switches.filter((s) => s.id.endsWith("_beaten") || s.id.endsWith("_clear"));
  if (spec.after) {
    const hit = beaten.find((s) => nameScore(spec.after!, String(s.name ?? "")) > 0) ?? switches.find((s) => nameScore(spec.after!, String(s.name ?? "")) > 0);
    if (hit) return hit.id;
    const scored = beaten.map((s) => {
      const evId = s.id.startsWith("sw_")
        ? (s.id.endsWith("_clear") ? s.id.slice(3, -6) : s.id.endsWith("_beaten") ? s.id.slice(3, -7) : undefined)
        : undefined;
      for (const m of Object.values(project.maps)) {
        const ev = (m.events ?? []).find((e) => e.id === evId);
        if (!ev) continue;
        const score = Math.max(nameScore(spec.after!, String(ev.name ?? "")) * 2, nameScore(spec.after!, m.name)) + (ev.id.toLowerCase().includes("boss") ? 1 : 0);
        return { id: s.id, score: nameScore(spec.after!, String(ev.name ?? "")) || nameScore(spec.after!, m.name) ? score : 0 };
      }
      return { id: s.id, score: 0 };
    }).filter((x) => x.score > 0).sort((a, b) => b.score - a.score);
    if (scored[0] && (!scored[1] || scored[1].score < scored[0].score)) return scored[0].id;
  }
  return beaten.length === 1 ? beaten[0]!.id : undefined;
}

function parseEndingLine(l: string | { readonly who?: string; readonly text: string }): { who?: string; text: string } {
  if (typeof l !== "string") return { who: l.who, text: String(l.text ?? "") };
  const ascii = l.indexOf(":");
  const wide = l.indexOf("：");
  const colon = ascii >= 0 && wide >= 0 ? Math.min(ascii, wide) : Math.max(ascii, wide);
  if (colon >= 1 && colon <= 12) {
    const who = l.slice(0, colon).trim();
    const text = l.slice(colon + 1).trim();
    if (who && text) return { who, text };
  }
  return { text: l };
}

export function buildEndingScene(run: BuildRun, spec: EndingSceneSpec): ContentBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const title = String(spec.title ?? "").trim() || "엔딩";
  const lines = (spec.lines ?? []).map(parseEndingLine)
    .filter((l) => l.text.trim()).slice(0, 16);
  if (!lines.length && !(spec.beats ?? []).some((b) => b.do === "say")) return result(false, run, first, "lines(엔딩 장면 대사 1줄 이상, 「이름: 대사」 또는 {who,text}) 또는 say 비트가 필요하다", warnings, []);
  const mapId = findMapId(run.ctx.project, spec.mapId) ?? (spec.mapId && run.ctx.project.maps[spec.mapId] ? spec.mapId : run.ctx.currentMapId);
  if (!mapId || !run.ctx.project.maps[mapId]) return result(false, run, first, `맵 「${spec.mapId ?? ""}」 을 찾지 못했다 — mapId(또는 맵 이름)를 준다`, warnings, []);
  const map = run.ctx.project.maps[mapId]!;
  const afterSw = pickAfterSwitch(run.ctx.project, spec);
  if (spec.afterSwitchId && !afterSw) warnings.push(`스위치 ${spec.afterSwitchId} 가 없다`);
  const talker = spec.talkTo ? eventsOf(map).filter((e) => nameScore(spec.talkTo!, String(e.name ?? "")) > 0).at(-1) : undefined;
  if (spec.talkTo && !talker) warnings.push(`「${spec.talkTo}」 인물이 ${map.name} 에 없다`);
  if (!afterSw && !talker) return result(false, run, first, `엔딩이 언제 열리는지 없다 — 그대로 두면 시작하자마자 끝난다. afterSwitchId(마왕 격파 같은 스위치) 또는 after(그 일의 낱말: 「마왕」) 또는 talkTo(말을 걸 인물)를 준다. 지금 스위치: ${((run.ctx.project.switches ?? []) as { id: string; name?: string }[]).slice(-8).map((s) => `${s.id}(${s.name ?? ""})`).join(", ")}`, warnings, [mapId]);
  // 엔딩 정의.
  const slug = title.replace(/[^\p{L}\p{N}]+/gu, "_").replace(/^_|_$/gu, "").slice(0, 24) || "scene";
  const endingId = `ending_${slug}`;
  const epilogue = clean(spec.epilogue);
  const def = run.call("define_ending", { id: endingId, name: title, conditions: [], ...(epilogue.length ? { epilogue: epilogue.map((text) => ({ kind: "say", text })) } : {}), presentation: { finalTitle: title.slice(0, 40), tone: "warm" } });
  if (!def.ok) return result(false, run, first, `엔딩 정의 실패: ${String(def.summary).slice(0, 200)}`, warnings, [mapId]);
  const say = lines.map((l) => ({ kind: "text", ...(l.who ? { speaker: l.who } : {}), body: l.text.trim() }));
  const commands = [...say, { kind: "triggerEnding", endingId }];
  const cond = afterSw ? [{ kind: "switch", switchId: afterSw, value: true }] : [];
  let ev: GameEvent;
  let how: string;
  // 무대 비트가 있으면(2026-10-31 씬 벤치 terra 엔딩: 대사 세 줄만 — 판정 「마을 사람들이 모여 축하하는 모습이 화면에 없다」) add_event 와 같은 무대 모의로
  // 들어오면 도는 장면을 짓고, 그 장면 페이지에 엔딩 조건과 엔딩 부르기를 붙인다. 사람·걸음·감정 표시는 모델이 비트로 정한다.
  if (spec.beats?.length && !talker) {
    const said = new Set(spec.beats.filter((b) => b.do === "say").map((b) => (b as { text?: string }).text?.trim()));
    // 끝의 암전(fade out)은 뺀다 — 엔딩 화면 전환이 그 일을 하고, 컷신 검증은 암전으로 끝나는 장면을 거절한다.
    const staged = [...spec.beats]; while (staged.length && staged.at(-1)!.do === "fade" && (staged.at(-1) as { dir?: string }).dir === "out") staged.pop();
    const beats: EventBeat[] = [...staged, ...lines.filter((l) => !said.has(l.text.trim())).map((l) => ({ do: "say", who: l.who ?? "", text: l.text.trim() } as EventBeat))];
    const hostId = `ev_ending_${slug}`.slice(0, 60);
    // 같은 엔딩을 다시 부르면(비트 없이 한 번 → 비트로 한 번) 앞 이벤트를 지우고 새로 짓는다 — 그대로 두면 옛 «대사 줄» 쪽과 새 무대 쪽이 한 이벤트에
    // 같이 남아 같은 대사가 두 번 돌았다(2026-10-31 sc-narr-a1 엔딩: 판정 「촌장 대사도 겹쳐 두 번」).
    if ((map.events ?? []).some((e) => e.id === hostId)) run.call("remove_event", { mapId, eventId: hostId });
    const built = buildEvent(run, { kind: "cutscene", mapId, when: "enter", hostId, beats });
    warnings.push(...built.warnings.map((w) => `장면: ${w}`));
    if (!built.ok) return result(false, run, first, `엔딩 장면 무대를 짓지 못했다 — ${String(built.summary).slice(0, 220)}`, warnings, [mapId]);
    const host = run.ctx.project.maps[mapId]?.events?.find((e) => e.id === (built.eventIds?.[0]?.eventId ?? hostId));
    if (!host) return result(false, run, first, "엔딩 장면 이벤트를 찾지 못했다", warnings, [mapId]);
    const pages = (host.pages ?? []).map((pg, i) => i === (host.pages ?? []).findIndex((p) => p.name === "컷신") || ((host.pages ?? []).every((p) => p.name !== "컷신") && i === 0)
      ? { ...structuredClone(pg), conditions: [...(pg.conditions ?? []), ...cond] as typeof pg.conditions, commands: [...(pg.commands ?? []), { kind: "triggerEnding", endingId }] as typeof pg.commands }
      : structuredClone(pg));
    run.ctx.project = replaceEvent(run.ctx.project, mapId, { ...host, pages } as GameEvent);
    const summaryTail = (() => {
      if (!built.summary.startsWith("컷신 '")) return built.summary;
      const end = built.summary.indexOf("' ", 4);
      return end >= 0 ? built.summary.slice(end + 2) : built.summary;
    })();
    return result(true, run, first, `엔딩 「${title}」 [${endingId}] — ${afterSw ? `${afterSw} 켜진 뒤 ` : ""}${map.name} 에 들어오면 무대 장면(비트 ${beats.length}, ${summaryTail.slice(0, 120)}) 뒤 엔딩(${host.id})${epilogue.length ? `, 에필로그 ${epilogue.length}줄` : ""}.`,
      warnings, [mapId], [...(built.eventIds ?? [{ mapId, eventId: host.id }])]);
  }
  if (talker) {
    // 그 인물의 새 맨 끝 페이지(조건이 맞으면 이 페이지가 이긴다).
    const base = (talker.pages ?? []).find((p) => triggerOf(talker, p) === "action") ?? (talker.pages ?? [])[0];
    if (!base) return result(false, run, first, `「${spec.talkTo}」(${talker.id}) 에 페이지가 없다`, warnings, [mapId]);
    const page = { ...structuredClone(base), id: `${talker.id}_ending`, name: "엔딩", conditions: cond, trigger: { kind: "action" }, commands } as unknown as NonNullable<GameEvent["pages"]>[number];
    ev = { ...talker, pages: [...(talker.pages ?? []).filter((p) => p.id !== page.id), page] } as GameEvent;
    how = `「${talker.name}」에게 말을 걸면${afterSw ? `(${afterSw} 켜진 뒤)` : ""}`;
  } else {
    // 맵에 들어오면 자동(투명, 아래 칸) — 걸어 닿는 빈 칸 하나에.
    const reach = reachableCells(run.ctx.project, map);
    const taken = new Set((map.events ?? []).map((e) => `${e.x},${e.y}`));
    let at: Pt = { x: 0, y: 0 };
    for (let i = 0; i < map.width * map.height; i++) { const x = i % map.width, y = Math.floor(i / map.width); if ((!reach || reach[i]) && !taken.has(`${x},${y}`)) { at = { x, y }; break; } }
    const id = `ev_ending_${slug}`.slice(0, 60);
    // 트리거 이름은 "auto"(events.ts Trigger). "autorun" 은 저장 왕복에서 거부돼 add_ending_scene 이 늘 commit-rejected 였다(2026-10-30 scenes-duel 14건).
    ev = { id, name: `엔딩 — ${title}`, x: at.x, y: at.y, trigger: { kind: "auto" }, commands: [],
      pages: [{ id: `${id}_p0`, name: "엔딩", conditions: cond, graphic: { transparent: true }, trigger: { kind: "auto" }, priority: "below", movement: { type: "fixed", speed: 3, frequency: 3 }, commands }] } as unknown as GameEvent;
    how = `${afterSw} 켜진 뒤 ${map.name} 에 들어오면 자동으로`;
  }
  run.ctx.project = replaceEvent(run.ctx.project, mapId, ev);
  return result(true, run, first, `엔딩 「${title}」 [${endingId}] — ${how} 대사 ${say.length}줄 뒤 엔딩(${ev.id})${epilogue.length ? `, 에필로그 ${epilogue.length}줄` : ""}.`, warnings, [mapId], [{ mapId, eventId: ev.id }]);
}

/** 이 이름의 적이 청사진의 싸우는 단계(마지막이 아님)이고 뒤 단계 가운데 하나가 같은 맵에 있는가. */
function blueprintStepBars(project: Project, mapId: string, name: string): boolean {
  const steps = project.gameBlueprint?.steps ?? [];
  const k = steps.findIndex((s) => s.kind === "battle" && findMap(project, s.place)?.id === mapId && (nameScore(name, s.who ?? "") >= 3 || nameScore(name, s.event ?? "") >= 3));
  if (k < 0 || k === steps.length - 1) return false;
  return steps.slice(k + 1).some((s) => findMap(project, s.place)?.id === mapId);
}
