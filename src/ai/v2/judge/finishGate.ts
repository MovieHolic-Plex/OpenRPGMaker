// 끝맺음 관문 — 모델이 «끝» 이라 할 때 남은 문제를 모은다: 고칠 수 있는 장소 문제(비평·기계 검사), 게임 검사·출하 차단 줄, 자동 플레이, 그림 생성 시도.
// 할 일 고리(loop/gates.ts)가 이 문제들을 gate·critic 항목으로 덧붙인다. 2026-11-11 리팩토링 R2: verbs.ts 끝에 있던 것을 옮겼다.
import { sceneCraftProblems } from "./sceneCraft";
import { shipBlockers } from "./shipChecks";
import { buildsWholeGame } from "../request/readers";
import { askedFeatures, NO_ASKS, type TodoAsk } from "../todo/types";
import { runBaseOf, type PiAssistantV2Env } from "../shared/env";
import { type StageWrites } from "../shared/stageWrites";
import type { Project } from "@/project/types";
import { audioOnly } from "../request/readers";
import { gameContentProblems } from "./gameChecks";
import { variationStructureProblems } from "./variationChecks";
import { unaskedChanges } from "./sideEffectChecks";
import { AUTOPLAY_GATE_PREFIX, playProblems } from "./playCheck";
import { combatProblems } from "./combatChecks";
import { fieldBattleStrain } from "../story/fieldBattleStrain";
import { placeLayoutProblems } from "../place/builders/placeLayout";
import { V2Session } from "../turn/session";
import { placeFixVerbs } from "./placeFix";
import { repairCapOf } from "../turn/session";
import { findingBody, findingKey, findingLine, tagged, type Finding } from "./finding";
import { findingEn, refNames, type RefNames } from "./findingEn";
import { endsAtMvp } from "./blueprintScale";
import { isRomanceCheckTarget } from "@/qa/gameCheck/romance";
import { listGallerySlots } from "@/project/vnExtras";
import { jsonEqual } from "@/util/structuralJson";

/** 안 바뀌어도 정상인 도구 — 설정(이미 기본값일 수 있다) 및 프로젝트 파일을 바꾸지 않는 스토어 조회·제안 카드 도구. */
const NO_CHANGE_OK_TOOLS: ReadonlySet<string> = new Set([
  "set_project_settings",
  "store_search", "store_my_items", "store_game_reviews", "store_game_changes",
  "store_game_post", "store_review_reply", "store_publish", "store_set_visibility",
]);
const NO_CHANGE_OK = (name: string): boolean => NO_CHANGE_OK_TOOLS.has(name);

/** 음악 요청의 일감인 게임 검사 — 나머지(이미 있던 위협·출하 차단 등)는 음악만 바라는 요청에서 참고다. */
const MUSIC_WORK: ReadonlySet<string> = new Set(["음악", "효과음", "실행", "부작용"]);
const isMusicWork = (f: Finding) => f.judge === "game" && MUSIC_WORK.has(f.id);

/**
 * 끝맺음 관문이 짚은 문제 하나 — 할 일 고리(src/ai/v2/loop)가 gate·critic 항목으로 덧붙인다. key 가 같으면 같은 문제다.
 * finding = 판정이 낸 문제(장소 고치기 묶음에는 없다). textKey = 글로 만든 열쇠(2026-11-11 전의 열쇠) — 시작 저장본 대조와 저장된 할 일의 옛 열쇠 옮기기에 쓴다.
 * en = 모델이 받는 영어 글(judge/findingEn.ts 표에 있는 규칙만) — text(한국어)는 보고·장부·화면에 그대로 실린다.
 */
export interface V2GateProblem { readonly key: string; readonly text: string; readonly source: "gate" | "critic"; readonly finding?: Finding; readonly textKey?: string; readonly en?: string }

const gateKey = (text: string): string => text.replace(/\d+/gu, "#").replace(/\s+/gu, " ").trim().slice(0, 160);
const textKey = (f: Finding): string => (f.judge === "play" ? `${AUTOPLAY_GATE_PREFIX}${f.target?.ref ?? ""}` : `game:${gateKey(findingLine(f))}`);

/** 판정이 낸 문제들을 관문 문제로 — 열쇠는 규칙·대상(findingKey). 한 번에 같은 열쇠가 둘 이상이면 글로 갈라 하나로 뭉개지 않는다. names = 영어 글의 대상에 붙일 프로젝트 이름표. */
export function gateProblems(findings: readonly Finding[], names?: RefNames): V2GateProblem[] {
  const count = new Map<string, number>();
  for (const f of findings) count.set(findingKey(f), (count.get(findingKey(f)) ?? 0) + 1);
  return findings.map((f) => {
    const en = findingEn(f, names);
    return {
      key: count.get(findingKey(f))! > 1 ? `${findingKey(f)}:${gateKey(findingLine(f))}` : findingKey(f),
      text: findingLine(f), source: "gate" as const, finding: f, textKey: textKey(f), ...(en ? { en } : {}),
    };
  });
}

/**
 * 끝맺음 관문의 재료 — 고칠 수 있는 장소 문제(비평 major·기계 검사, 맵당 고치기 상한 전)와 게임 검사·출하 차단 줄.
 * leftovers = 고치기 상한에 닿아 보고로만 갈 장소 문제, missing = 그림·부품이 없어 못 한 것. 사용자에게 물은 실행은 비운다.
 */
/** 게임 내용 검사(날씨·엔딩·상태·물건·깃발·부작용 + 전투 + 출하 차단). before = 요청 시작 저장본. */
function gameFindings(before: Project, after: Project, task: string, writes?: StageWrites, asked: ReadonlySet<TodoAsk> = NO_ASKS): Finding[] {
  const game: Finding[] = [];
  try { game.push(...gameContentProblems(before, after, task, asked), ...unaskedChanges(before, after, writes, asked)); } catch { game.length = 0; }
  // 끝까지 깰 수 있는 전투인가(2026-10-25 판정 J55·J4): 회복 수단 없음·시키지 않은 무작위 조우·첫 구역이 너무 센 조우.
  try { game.push(...combatProblems(before, after, task, asked)); } catch { /* 검사 실패는 무시 */ }
  // 새로 둔 보이는 적을 시작 파티로 재기(2026-10-30 omo-fr-o: 「약한 몬스터」 숲에 승률 93% 무리를 두어 판정자가 졌다) — 청사진 길 밖 전투까지.
  try { game.push(...fieldBattleStrain(before, after, task)); } catch { /* 검사 실패는 무시 */ }
  // 장면 손질(2026-10-31 서사): 새로 쓴 장면의 반복 대사·대사 속 이름·한두 줄짜리 장면·멈춘 화면·혼잣말 대화·제자리 못 찾는 사람.
  try { game.push(...sceneCraftProblems(before, after, task)); } catch { /* 검사 실패는 무시 */ }
  // 출하 차단(2026-10-25 사용자 규칙): 게임을 만드는 요청이면 편집기 기본값·한 줄 엔딩이 남은 채 «다 됐다»고 하지 못한다.
  try {
    game.push(...shipBlockers(after, task, asked).filter((b) => b.id !== "combat-no-healing" /* combatProblems no-healing 이 같은 것을 짚는다 */)
      .map((b) => tagged("ship", b.id, `${b.message} 고치지 못하면 «완성»이라고 쓰지 말고 남은 기본값으로 보고한다.`, { evidence: b.evidence })));
  } catch { /* 검사 실패는 무시 */ }
  return game;
}

/**
 * 시작 저장본에 이미 있던 게임 검사 문제의 글 열쇠(textKey — before=after=시작 저장본). 할 일 고리는 글이 같은 관문 문제를 «기존 결함»으로 보고에만 싣고
 * 완료를 막지 않는다(2026-10-30 omo-loop-1030: 버들마을 출입구 그림 없음이 세 장면 모두 할 일이 됐다).
 */
export function v2BaselineGameKeys(project: Project, task: string): Set<string> {
  const baselineGame = gameFindings(project, project, task).filter(
    (f) => !(f.requestScoped === true || (f.judge === "game" && (findingBody(f).startsWith("요청에 ") || findingBody(f).startsWith("요청은 ")))),
  );
  return new Set([...baselineGame, ...autoPlayFindings(project, task)].map(textKey));
}

/** 끝까지 플레이되는가(2026-11-09 assistant-reward 기준선: 몬스터 수집 두 판이 «완료»인데 엔딩까지 걸어갈 길이 없었다) — 게임을 만드는 요청만. 열쇠는 막힌 실행·단계마다 하나다. */
function autoPlayFindings(project: Project, task: string): readonly Finding[] {
  if (!buildsWholeGame(project, task)) return [];
  try { return playProblems(project); } catch { return []; }
}

export function v2GateProblems(session: V2Session, env?: PiAssistantV2Env): { problems: V2GateProblem[]; leftovers: string[]; missing: string[] } {
  if (session.questions.length) return { problems: [], leftovers: [], missing: [] };
  const open = session.unresolved();
  const missing = [...session.missingArt];
  const fixable = open.filter((o) => o.rounds < o.cap);
  // 게임 내용 검사(날씨·엔딩·상태·물건 고르기·깃발·부작용) — 요청 낱말과 실제로 바뀐 이벤트를 맞댄다.
  // 요청 대조 검사는 할 일 목록이 선언한 바란 장치(todo check kind:"asked")만 읽는다 — 요청 글 낱말을 맞추지 않는다(2026-11-30 하네스 걷기 §10 4번).
  let game: Finding[] = env ? gameFindings(runBaseOf(env), env.ctx.project, env.request.task, session.stageWrites, askedFeatures(session.todo.items)) : [];
  // 변주 카드의 구조 장치·순서(2026-11-26 variant-remeasure) — 카드 씨앗이 프로젝트 열쇠라 env 가 있을 때만 잰다.
  if (env) try { game.push(...variationStructureProblems(runBaseOf(env), env.ctx.project, env.request.task, env.request.projectKey ? String(env.request.projectKey) : undefined)); } catch { /* 검사 실패는 무시 */ }
  // 첫 판 MVP 는 엔딩을 만들지 않는다 — 요청 글(첫 화면 지시문)의 «엔딩» 낱말로 엔딩을 요구하지 않는다(judge/blueprintScale.endsAtMvp).
  if (env && endsAtMvp(env.ctx.project)) game = game.filter((g) => g.id !== "엔딩");
  // 아무것도 안 바꾸고 «도구가 없다»며 끝내기(2026-10-24 g3-edit-move: 대장장이 옮기기를 묻기만 했다, g3-apple-count: 그림 카드만 남겼다).
  // 설정이 이미 기본값(켜짐)이면 set_project_settings 가 아무것도 안 바꾸는 것이 맞다(2026-10-25 데모 과업: 탭 걷기·팡파레·빠른 달려들기는 기본 켜짐).
  // 스토어 평가 읽기·답글·소식 카드는 프로젝트를 바꾸지 않는 것이 맞다(2026-10-25).
  // 요청 낱말(설정·스토어·질문)로 가르지 않고 이 턴이 부른 쓰기 도구로 잰다(2026-11-30): 설정·스토어 도구만 불렀으면 안 바뀌어도 정상이다.
  // «아무것도 안 바꿨다» 는 이 턴이 한 일로 잰다 — 요청 낱말(「정리해서」「보여 줘」)이 아니라(2026-11-16 db-review B #2 #10: 「…정리해서 지워 줘」가 질문으로 갈려
  // 아무것도 안 하고 끝나도 판정이 없었다). 쓰기 도구를 하나라도 불렀는데 프로젝트가 그대로면 짚고, 묻기만 한 턴(쓰기 호출 0)은 짚지 않는다.
  // 용어(meta.terms)·제목(meta)도 바뀐 것으로 센다 — 용어만 고친 턴이 «하나도 안 바뀜» 으로 막혔다.
  // 설정·스토어 도구만 부른 턴 — 자동 플레이 검사도 걸지 않는다.
  const settingsOrStoreOnly = session.loop.writeTools.size > 0 && [...session.loop.writeTools].every(NO_CHANGE_OK);
  // 쓰기를 부르지 않은 턴도 할 일에 기계 확인 항목(무엇을 바꾸겠다는 선언)을 적었으면 짚는다 — 묻기만 하고 끝낸 턴(2026-10-24 g3-edit-move).
  const projectWrites = [...session.loop.writeTools].filter((name) => !NO_CHANGE_OK(name));
  const plannedChange = session.todo.items.some((i) => i.source === "model" && i.status !== "dropped" && i.check && i.check.kind !== "none" && i.check.kind !== "asked");
  const triedWrite = projectWrites.length > 0;
  if (env && (triedWrite || plannedChange)) {
    const pick = (p: typeof env.ctx.project) => [p.maps, p.database, p.endings ?? null, p.commonEvents ?? null, p.switches, p.variables, p.startMapId, p.startPos ?? null, p.system ?? null, p.dialogueDesk ?? null, p.meta ?? null, p.session ?? null, p.quests ?? null, (p as { characters?: unknown }).characters ?? null, (p as { worldCanon?: unknown }).worldCanon ?? null];
    try {
      if (jsonEqual(pick(runBaseOf(env)), pick(env.ctx.project))) game.push(tagged("game", "실행", "이 요청으로 맵·데이터가 하나도 바뀌지 않았다. 묻거나 «도구가 없다»·«도구 호출 횟수 초과»라고 끝내지 말고 실행한다(도구 호출 횟수 제한은 없다 — 2026-10-29 3c Argon 이 room_parts 한 번 뒤 «호출 횟수 초과»라며 짓지 않았다). 장소·방은 make_place(방은 zones[].design 을 채워서)로 짓는다. 있는 NPC·물건은 move_event·upsert_event·patch_event_page 로 고치고, 새 것은 add_people·add_event·upsert_event 로 만든다. 꼭 맞는 그림이 없으면 가장 비슷한 기존 그림·물건으로 두고 보고에 적는다(아이템·이벤트·대사는 그림과 상관없이 만든다)."));
    } catch { /* 비교 실패는 무시 */ }
  }
  // 음악만 바라는 요청: 음악 밖 지적(이미 있던 체크포인트 위협·출하 차단…)은 일감이 아니다 — 한 바퀴를 더 돌리지 않고 기록에만 남긴다.
  if (env && audioOnly(env.request.task)) {
    const outside = game.filter((g) => !isMusicWork(g));
    game = game.filter(isMusicWork);
    if (outside.length) env.emit({ type: "execution_status", name: "v2.music-only.notes", ok: true, summary: `음악 요청 밖 참고 ${outside.length}건 — 고치지 않음`, data: { notes: outside.map(findingLine) } });
  }
  // 작은 수정·음악 요청 턴이 «게임으로 시작한 프로젝트»의 옛 맵 화면 그림 때문에 막히지 않게: 이번 턴이 게임 하나를 짓는 일(buildsWholeGame — 이어 하기 턴도)이거나 시작 저장본에는 없던 map-view 일 때만.
  if (env && (buildsWholeGame(env.ctx.project, env.request.task) || mapViewArtProblems(env.request.project, session, !!env.generateImage, env.request.task).length === 0)) {
    game.push(
      ...mapViewArtProblems(env.ctx.project, session, !!env.generateImage, env.request.task),
      ...bespokeArtProblems(env.ctx.project, session, !!env.generateImage, env.request.task),
    );
  }
  const problems: V2GateProblem[] = [
    ...gateProblems([...game, ...(env && !settingsOrStoreOnly ? autoPlayFindings(env.ctx.project, env.request.task) : [])], env ? refNames(env.ctx.project, env.request.project) : undefined),
    // 열쇠는 맵(과 장소/컷신)마다 하나 — 고칠 때마다 문제 글이 바뀌어도 같은 항목이 다시 열려 시도 상한(3)이 센다.
    ...fixable.map((o) => ({ key: `place:${o.mapId}:${o.name.includes("컷신(") ? "stage" : "place"}`, text: `${o.name}(${o.mapId}) 고치기 — ${placeFixVerbs(session, env?.ctx.project, o.mapId)}, 컷신은 add_event: ${o.problems.slice(0, 5).join(" / ")}`,
      source: o.problems.some((p) => p.startsWith("[비평")) ? "critic" as const : "gate" as const })),
  ];
  // 칸 배치 장소(placeLayout.ts): 배치 항목이 맵에 있나·이어짐·보스 앞방·문앞 길·자기 비평 두 바퀴 — 지금 맵에서 다시 잰다.
  if (env) problems.push(...placeLayoutProblems(env.ctx.project, session, (m) => (session.places.get(m)?.rounds ?? 0) < repairCapOf(session.places.get(m)?.spec)));
  const leftovers = open.filter((o) => o.rounds >= o.cap).map((o) => `${o.name}: ${o.problems.slice(0, 4).join(" / ")}`);
  return { problems, leftovers, missing };
}

/**
 * 오너 2026-11-09 「인게임 스크린샷은 AI 가 그림을 그릴 수 없을 때로만」: 타이틀·엔딩 그림이 맵 화면(map-view)이면, 이 실행에 그림 생성 경로가 있는 한
 * generate_art 를 먼저 시도해야 한다. 시도가 오류/불가로 기록돼 있으면(artAttempts) 그 실패가 증거라 맵 화면을 받아 준다.
 * 시도가 성공했는데 그림이 여전히 맵 화면이면(그 뒤에 다시 덮어씀) 다시 열린다.
 */
export function mapViewArtProblems(project: Project, session: V2Session, canGenerate: boolean, task: string): Finding[] {
  if (!canGenerate || !buildsWholeGame(project, task)) return [];
  const out: Finding[] = [];
  const isView = (id: string | undefined): boolean => typeof id === "string" && id.startsWith("map-view:");
  const attempt = (t: "title" | "ending") => session.artAttempts.get(t);
  // 열리는 경우: 이 실행에 생성기가 없었다(unavailable) 또는 같은 대상에서 두 번 실패(failed ≥ 2). 성공(ok)은 문을 열지 않는다.
  const accepted = (t: "title" | "ending") => { const a = attempt(t); return !!a && (a.status === "unavailable" || (a.status === "failed" && (a.failures ?? 1) >= 2)); };
  const title = (project.system.titleScreen ?? {}) as { backgroundResourceId?: string };
  const titleBg = title.backgroundResourceId ?? ((project.system as unknown as { titleResourceId?: string }).titleResourceId);
  if (isView(titleBg) && !accepted("title")) out.push(tagged("ship", "art-generation", "타이틀 그림이 게임 속 맵 화면(" + titleBg + ")이다 — 그림을 만들 수 있으니 맵 화면으로 두지 않는다. generate_art{target:\"title\", prompt:<이 이야기의 장면>} 으로 그림을 만든다. 생성이 오류로 실패하면(기록됨) 그때는 맵 화면을 받아 준다. 고치지 못하면 «완성» 이라고 하지 않는다.", { variant: "title" }));
  for (const ending of project.endings ?? []) {
    const bg = ending.presentation?.backgroundResourceId;
    if (isView(bg) && !accepted("ending")) { out.push(tagged("ship", "art-generation", "엔딩 「" + (ending.name || ending.id) + "」 그림이 게임 속 맵 화면(" + bg + ")이다 — generate_art{target:\"ending\", prompt:<엔딩 장면>} 으로 그림을 만든다. 생성이 오류로 실패하면(기록됨) 그때는 맵 화면을 받아 준다.", { variant: "ending" })); break; }
  }
  return out;
}

const BOSS_TROOP_NAME = /보스|boss|수호자|마왕|드래곤|군주|지배자|왕|대장|guardian|lord|dragon/iu;

function collectBattleEventTroops(project: Project): Array<{ readonly mapId: string; readonly troopId: string }> {
  const hits: Array<{ readonly mapId: string; readonly troopId: string }> = [];
  const walk = (mapId: string, node: unknown): void => {
    if (!node || typeof node !== "object") return;
    if (Array.isArray(node)) { for (const item of node) walk(mapId, item); return; }
    const o = node as Record<string, unknown>;
    if ((o.kind === "battle" || o.commandId === "m2-012-battle") && typeof o.troopId === "string" && o.troopId) {
      hits.push({ mapId, troopId: o.troopId });
    }
    if (o.fields && typeof o.fields === "object") {
      const f = o.fields as Record<string, unknown>;
      if (typeof f.troopId === "string" && f.troopId) hits.push({ mapId, troopId: f.troopId });
    }
    for (const v of Object.values(o)) if (v && typeof v === "object") walk(mapId, v);
  };
  for (const map of Object.values(project.maps ?? {})) walk(map.id, map.events ?? []);
  return hits;
}

/**
 * 생성형 이미지가 켜진 전체 게임 제작 턴에서 핵심 비주얼(타이틀·주인공 흉상·보스 전투 배경·게임오버 배경·핵심 이벤트/오프닝 CG)을
 * 번들 대역으로만 때우지 않고 실제로 생성하게 하는 마감 관문.
 * 각 항목은 session.artAttempts 에 unavailable 또는 실패 2회 이상이 기록되면 문을 열어 무한 재시도를 막는다.
 */
export function bespokeArtProblems(project: Project, session: V2Session, canGenerate: boolean, task: string): Finding[] {
  if (!canGenerate || !buildsWholeGame(project, task)) return [];
  const out: Finding[] = [];
  const uploaded = project.assets?.uploaded ?? {};
  const isUploaded = (id: string | undefined): id is string => typeof id === "string" && !!id && !!uploaded[id];
  const isView = (id: string | undefined): boolean => typeof id === "string" && id.startsWith("map-view:");
  type ArtAttemptKey = "title" | "ending" | "opening" | "cg" | "gameOver" | "battleBackdrop" | "portrait";
  const accepted = (t: ArtAttemptKey): boolean => {
    const a = session.artAttempts.get(t);
    return !!a && (a.status === "unavailable" || (a.status === "failed" && (a.failures ?? 1) >= 2));
  };

  // 1) 타이틀 원화 — map-view 는 mapViewArtProblems 가 짚으므로, 번들/기본/빈 타이틀을 여기서 잡는다.
  const title = (project.system?.titleScreen ?? {}) as { backgroundResourceId?: string };
  const titleBg = title.backgroundResourceId ?? ((project.system as unknown as { titleResourceId?: string } | undefined)?.titleResourceId);
  if (!isUploaded(titleBg) && !isView(titleBg) && !accepted("title")) {
    out.push(tagged("ship", "art-generation", "타이틀 화면에 이 게임 전용 생성 원화가 없다 — 이미지 생성이 가능하므로 번들/기본 배경 대신 generate_art{target:\"title\", prompt:<이 게임의 대표 장면>} 으로 타이틀 키아트를 만든다.", { variant: "title" }));
  }

  // 2) 주인공 + 핵심 주요 화자(라이벌·히로인·보스 등) 커스텀 흉상/초상 — 기본 번들 흉상(shared-*/easyrpg-*) 그대로 사용 금지
  const appearances = project.database?.characterAppearances ?? [];
  const hasUploadedAppearancePortrait = (app: (typeof appearances)[number] | undefined): boolean =>
    Boolean(app && (isUploaded(app.bust?.resourceId) || isUploaded(app.face?.resourceId)));
  const hero = project.database?.actors?.[0];
  if (hero) {
    const app = hero.appearanceId ? appearances.find((a) => a.id === hero.appearanceId) : undefined;
    const hasHeroPortrait = hasUploadedAppearancePortrait(app) || isUploaded(hero.faceResourceId);
    if (!hasHeroPortrait && !accepted("portrait")) {
      out.push(tagged(
        "ship",
        "art-generation",
        `주인공 「${hero.name || hero.id}」(${hero.id})의 흉상·초상이 번들 기본 그림이다 — generate_character_appearance{name:${JSON.stringify(hero.name || "주인공")}, description:<외형·복장·분위기>, slot:"bust", portraitStyle:"pixel-hd", actorIds:[${JSON.stringify(hero.id)}], replace:true} 로 이 게임 전용 흉상을 그린다.`,
        { variant: "hero-portrait" },
      ));
    }
  }
  if (!accepted("portrait")) {
    const GENERIC_SPEAKER = /^(?:안내|시스템|나레이션|내레이션|해설|표지판|게시판|방송|목소리|주민|시민|행인|손님|직원|상인|경비원|경비병|병사|해적|선원|학생|선생님|의사|간호사|주인공|플레이어|narrator|system|voice|guard|villager)$/iu;
    const heroName = (hero?.name ?? "").trim();
    const speakerLines = new Map<string, number>();
    const walkSpeakers = (node: unknown): void => {
      if (!node || typeof node !== "object") return;
      if (Array.isArray(node)) { for (const item of node) walkSpeakers(item); return; }
      const o = node as Record<string, unknown>;
      if (o.kind === "text" && typeof o.speaker === "string") {
        const sp = o.speaker.trim();
        if (sp.length >= 2 && sp !== heroName && !GENERIC_SPEAKER.test(sp) && !/[0-9_]/u.test(sp)) {
          speakerLines.set(sp, (speakerLines.get(sp) ?? 0) + 1);
        }
      }
      for (const v of Object.values(o)) if (v && typeof v === "object") walkSpeakers(v);
    };
    for (const m of Object.values(project.maps ?? {})) walkSpeakers(m.events ?? []);
    const keySpeakers = [...speakerLines.entries()]
      .filter(([, count]) => count >= 2)
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .slice(0, 1)
      .map(([name]) => name);
    const speakerHasCustomBust = (speakerName: string): boolean => {
      if (appearances.some((a) => hasUploadedAppearancePortrait(a) && (a.name.trim() === speakerName || a.name.includes(speakerName) || speakerName.includes(a.name.trim())))) {
        return true;
      }
      for (const m of Object.values(project.maps ?? {})) {
        for (const ev of m.events ?? []) {
          const en = (ev.name ?? "").trim();
          if (!en || (en !== speakerName && !en.includes(speakerName) && !speakerName.includes(en))) continue;
          for (const pg of ev.pages ?? []) {
            const appId = (pg.graphic as { appearanceId?: string } | undefined)?.appearanceId;
            if (appId && hasUploadedAppearancePortrait(appearances.find((a) => a.id === appId))) return true;
          }
        }
      }
      return false;
    };
    const missingCast = keySpeakers.filter((sp) => !speakerHasCustomBust(sp));
    if (missingCast.length > 0) {
      out.push(tagged(
        "ship",
        "art-generation",
        `핵심 화자 ${missingCast.map((n) => `「${n}」`).join("·")}이(가) 기본 번들 흉상(shared-*/easyrpg-*)을 그대로 쓰고 있다(기본 에셋 사용 감점) — 각 인물마다 generate_character_appearance{name:${JSON.stringify(missingCast[0])}, description:<외형·복장·표정>, slot:"bust", portraitStyle:"pixel-hd", replace:true} 로 전용 흉상을 생성해 대사에 연결한다.`,
        { variant: "cast-portrait" },
      ));
    }
  }

  // 2.5) 엔딩 전용 배경 원화 (map-view 는 mapViewArtProblems 가 짚으므로, 비어 있거나 번들 기본 배경인 엔딩을 여기서 잡는다)
  for (const ending of project.endings ?? []) {
    const bg = ending.presentation?.backgroundResourceId;
    if (!isUploaded(bg) && !isView(bg) && !accepted("ending")) {
      out.push(tagged(
        "ship",
        "art-generation",
        `엔딩 「${ending.name || ending.id}」에 전용 생성 배경 원화가 없다 — 기본/빈 배경으로 두지 말고 generate_art{target:"ending", endingId:${JSON.stringify(ending.id)}, prompt:<엔딩 장면>} 으로 전용 엔딩 일러스트를 만든다.`,
        { variant: "ending" },
      ));
      break;
    }
  }

  // 3) 전투가 있는 게임: 보스/핵심 전투 측면 배경 + 게임오버 전용 배경
  const battleHits = collectBattleEventTroops(project);
  const maps = Object.values(project.maps ?? {});
  const hasEncounters = maps.some((m) => Array.isArray((m as { encounters?: unknown[] }).encounters) && (m as { encounters?: unknown[] }).encounters!.length > 0);
  const bpBattlesOff = project.gameBlueprint?.battles === false;
  const hasBlueprintBattle = !!project.gameBlueprint?.steps?.some((s) => s.kind === "battle") || !!project.gameBlueprint?.cast?.boss;
  const hasCombat = !bpBattlesOff && (battleHits.length > 0 || hasEncounters || hasBlueprintBattle);

  if (hasCombat) {
    const troops = project.database?.troops ?? [];
    const troopsById = new Map(troops.map((t) => [t.id, t]));
    const battleMapIds = new Set<string>();
    for (const hit of battleHits) battleMapIds.add(hit.mapId);
    for (const m of maps) {
      if (Array.isArray((m as { encounters?: unknown[] }).encounters) && (m as { encounters?: unknown[] }).encounters!.length > 0) {
        battleMapIds.add(m.id);
      }
    }
    const hasAnyCustomBattleBg = troops.some((t) => isUploaded(t.previewBackgroundResourceId)) || maps.some((m) => isUploaded(m.battleBackground));
    const uncoveredBattleMaps = hasAnyCustomBattleBg ? [] : [...battleMapIds].filter((mapId) => {
      const m = project.maps?.[mapId];
      if (!m) return false;
      if (isUploaded(m.battleBackground)) return false;
      const mapTroops = battleHits.filter((h) => h.mapId === mapId).map((h) => troopsById.get(h.troopId)).filter(Boolean);
      if (mapTroops.length > 0 && mapTroops.every((t) => isUploaded(t?.previewBackgroundResourceId))) return false;
      return true;
    });
    if ((uncoveredBattleMaps.length > 0 || (!battleMapIds.size && !troops.some((t) => isUploaded(t.previewBackgroundResourceId)) && !maps.some((m) => isUploaded(m.battleBackground)))) && !accepted("battleBackdrop")) {
      const targetMapId = uncoveredBattleMaps[0] ?? battleHits[0]?.mapId ?? project.startMapId;
      const targetMap = project.maps?.[targetMapId];
      const mapHitTroopIds = new Set(battleHits.filter((h) => h.mapId === targetMapId).map((h) => h.troopId));
      const bossTroop = troops.find((t) => BOSS_TROOP_NAME.test(t.name) && mapHitTroopIds.has(t.id))
        ?? troops.find((t) => mapHitTroopIds.has(t.id))
        ?? troops.find((t) => BOSS_TROOP_NAME.test(t.name))
        ?? troops[0];
      const callHint = `generate_battle_backdrop{mapId:${JSON.stringify(targetMapId)}, target:"map"} (또는 generate_art{target:"battleBackdrop", mapId:${JSON.stringify(targetMapId)}, prompt:<이 장소에 맞는 측면 전투 배경>})`;
      out.push(tagged(
        "ship",
        "art-generation",
        `전투가 있는 맵 「${targetMap?.name || targetMapId}」의 전투 배경이 기본 바이옴/풀밭이다 — ${callHint} 로 이 장소에 맞는 320×180 측면 도트 전투 배경을 생성해 연결한다.`,
        { variant: "battle-backdrop", target: { mapId: targetMapId, ...(bossTroop ? { troopId: bossTroop.id } : {}) } },
      ));
    }

    const gameOverBg = project.system?.gameOver?.backgroundResourceId;
    if (!isUploaded(gameOverBg) && !accepted("gameOver")) {
      out.push(tagged(
        "ship",
        "art-generation",
        "전투가 있는 게임인데 게임오버 화면 전용 배경 그림이 없다 — generate_art{target:\"gameOver\", prompt:<이 게임 분위기의 패배 장면>} 으로 게임오버 배경을 만들어 연결한다.",
        { variant: "gameover" },
      ));
    }
  }

  // 4) 오프닝 연출 패러다임(생성 CG · 3D/2.5D 공간 엔진 · 2D 모션그래픽 · 인맵 라이브 무대 · 스토리북) 및 핵심 이벤트 CG
  const openingSeq = (project.system as unknown as {
    opening?: {
      enabled?: boolean;
      stage?: unknown;
      scenes?: Array<{ id?: string; kind?: string; resourceId?: string; composition?: Record<string, unknown> }>;
    };
  } | undefined)?.opening;
  const openingHasCustomArt = Boolean(
    openingSeq?.enabled && Array.isArray(openingSeq.scenes) && openingSeq.scenes.some((sc) => {
      if (sc.kind === "image") return isUploaded(sc.resourceId);
      if (sc.kind === "animatic" && sc.composition) {
        const serialized = JSON.stringify(sc.composition);
        return Object.keys(uploaded).some((id) => !id.startsWith("appearance-") && serialized.includes(id));
      }
      return false;
    }),
  );
  const openingHas3dEngine = Boolean(
    openingSeq?.enabled && Array.isArray(openingSeq.scenes) && openingSeq.scenes.some((sc) =>
      sc.kind === "animatic" && Boolean(sc.composition && sc.composition.engine3d)),
  );
  const openingHasLiveStage = Boolean(openingSeq?.enabled && openingSeq.stage);
  const openingHasProcedural2dCraft = Boolean(
    openingSeq?.enabled && Array.isArray(openingSeq.scenes) && openingSeq.scenes.some((sc) => {
      if (String(sc.id ?? "").startsWith("bp-open-") || sc.kind !== "animatic" || !sc.composition) return false;
      const comp = sc.composition as {
        paper?: unknown;
        ground?: unknown;
        scanlines?: unknown;
        layers?: Array<{ kind?: string; clip?: unknown; particles?: unknown; shaft?: unknown; glow?: unknown }>;
      };
      if (comp.paper || comp.ground || comp.scanlines) return true;
      return (comp.layers ?? []).some((l) =>
        l.kind === "path" || l.kind === "shape" || Boolean(l.clip) || Boolean(l.particles) || Boolean(l.shaft) || Boolean(l.glow));
    }),
  );
  const openingHasStorybook = Boolean(
    project.meta?.oprnOpeningBook
    && openingSeq?.enabled
    && Array.isArray(openingSeq.scenes)
    && openingSeq.scenes.length >= 4
    && !openingSeq.scenes.some((sc) => sc.kind === "image" && !isUploaded(sc.resourceId)),
  );
  const openingHasAuthoredParadigm =
    openingHasCustomArt || openingHas3dEngine || openingHasLiveStage || openingHasProcedural2dCraft || openingHasStorybook;

  if (openingSeq?.enabled && !openingHasAuthoredParadigm && !accepted("opening")) {
    const refHint = isUploaded(titleBg) ? `, referenceResourceId:${JSON.stringify(titleBg)}` : "";
    out.push(tagged(
      "ship",
      "art-generation",
      `오프닝이 아직 자동 조립된 맵 캡처(bp-open-*)나 기본 스틸 수준에 머물러 있다 — recommend_opening_engine{genre, setting, mood} 로 이 작품에 가장 어울리는 방식을 골라 ① compose_3d_opening(hd2d-diorama · voxel-baked-ao · ps1-retro-3d · pixelated-3d · depth-mesh-25d), ② compose_opening(generate_art{target:"opening", prompt:<도입 핵심 장면>${refHint}} 전용 CG + 2D 60기법/에디토리얼 OP/자유 레이어), ③ author_opening_stage(실제 맵 라이브 무대), ④ make_opening_storybook(전용 삽화 그림책) 중 하나로 연출한다.`,
      { variant: "opening-art" },
    ));
  }
  const nonCgIds = new Set<string>();
  if (titleBg) nonCgIds.add(titleBg);
  if (project.system?.gameOver?.backgroundResourceId) nonCgIds.add(project.system.gameOver.backgroundResourceId);
  for (const e of project.endings ?? []) if (e.presentation?.backgroundResourceId) nonCgIds.add(e.presentation.backgroundResourceId);
  for (const t of project.database?.troops ?? []) if (t.previewBackgroundResourceId) nonCgIds.add(t.previewBackgroundResourceId);
  for (const m of maps) if (m.battleBackground) nonCgIds.add(m.battleBackground);
  for (const a of project.database?.characterAppearances ?? []) {
    if (a.bust?.resourceId) nonCgIds.add(a.bust.resourceId);
    if (a.face?.resourceId) nonCgIds.add(a.face.resourceId);
    for (const id of Object.values(a.portraitExpressions?.bust ?? {})) if (id) nonCgIds.add(id);
    for (const id of Object.values(a.portraitExpressions?.face ?? {})) if (id) nonCgIds.add(id);
  }
  const hasStoryCg = openingHasCustomArt || Object.values(uploaded).some((asset) => {
    if (!asset || nonCgIds.has(asset.id)) return false;
    if (asset.kind !== "picture" && asset.kind !== "backdrop") return false;
    return !asset.id.startsWith("appearance-");
  });
  const totalEvents = maps.reduce((sum, m) => sum + (m.events?.length ?? 0), 0);
  const hasOpening = Boolean(openingSeq?.enabled);
  if ((hasOpening || totalEvents >= 2) && !hasStoryCg && !accepted("cg") && !accepted("opening")) {
    const refHint = isUploaded(titleBg) ? `, referenceResourceId:${JSON.stringify(titleBg)}` : "";
    const keepOpeningNote = (openingHas3dEngine || openingHasLiveStage || openingHasProcedural2dCraft || openingHasStorybook)
      ? " (이미 연출한 3D·모션·라이브 무대·스토리북 오프닝은 덮어쓰지 말고 인게임 컷신용 target:\"cg\" 로 생성해 이벤트 picture 명령에 연결한다)"
      : " (또는 target:\"opening\" 으로 생성해 compose_opening / depth-mesh-25d / make_opening_storybook 에 연결한다)";
    out.push(tagged(
      "ship",
      "art-generation",
      `이 게임에 핵심 장면용 전용 일러스트 CG가 한 장도 없다 — generate_art{target:"cg", prompt:<핵심 사건·회상·대면 장면>${refHint}} 로 1장 이상 생성해 이벤트 picture 명령에 연결한다${keepOpeningNote}.`,
      { variant: "event-cg" },
    ));
  } else if (isRomanceCheckTarget(project, task) && !accepted("cg")) {
    const galleryCgCount = listGallerySlots(project).length;
    const uploadedCgCount = Object.values(uploaded).filter(
      (asset) => asset && (asset.kind === "picture" || asset.kind === "backdrop") && !asset.id.startsWith("appearance-"),
    ).length;
    const romanceCgCount = Math.max(galleryCgCount, uploadedCgCount);
    if (romanceCgCount < 50) {
      const refHint = isUploaded(titleBg) ? `, referenceResourceId:${JSON.stringify(titleBg)}` : "";
      out.push(tagged(
        "ship",
        "art-generation",
        `연애 시뮬레이션 게임의 고유 CG가 ${romanceCgCount}장뿐이다(최소 50장 이상 필수) — generate_art{target:"cg", prompt:<일상·단계별 데이트·선물·갈등/화해·고백·엔딩 장면>${refHint}} 로 50장 이상 제작해 각 이벤트의 showPicture(recordInGallery:true) 및 멀티엔딩 시퀀스에 연결한다.`,
        { variant: "romance-cg-quota" },
      ));
    }
  }

  return out;
}
