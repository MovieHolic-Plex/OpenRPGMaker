// 추리 사건 읽기 — 추리 청사진인가(isMysteryBlueprint), 단계 이벤트 찾기(resolveSteps), 용의자 풀·낱말, 대사·내레이션 명령 만들기.
import type { Command, GameEvent, GameMap, Project } from "@/project/types";
import { withJosa } from "@/util/josa";

/** 레거시 호환용 매처 스텁 — 자연어 키워드 추측 대신 청사진 구조화 필드를 사용한다. */
export const TALK_STEP: { test(text: string): boolean } = { test: () => false };

export const ROLE_NAME: { exec(text: string): RegExpExecArray | null; test(text: string): boolean } = { exec: () => null, test: () => false };

export interface Suspect { readonly role: string; readonly name: string; readonly looks: string; readonly place: string }

export const POOL: readonly Suspect[] = [
  { role: "상인", name: "상인 도윤", looks: "merchant", place: "식당 구석 자리" },
  { role: "마부", name: "마부 한스", looks: "man", place: "마구간" },
  { role: "여행자", name: "여행자 미라", looks: "woman", place: "2층 복도 끝 방" },
  { role: "요리사", name: "요리사 베티", looks: "woman", place: "부엌" },
  { role: "악사", name: "악사 리노", looks: "man", place: "난롯가" },
  { role: "하녀", name: "하녀 로자", looks: "maid", place: "세탁실" },
];

export const LOOKS: Record<string, string> = { 상인: "merchant", 하녀: "maid", 집사: "butler", 경비병: "guard", 대장장이: "blacksmith", 요리사: "woman", 여행자: "woman" };

export type Obj = Record<string, unknown>;

const IGNORED_TEXT_KEYS: ReadonlySet<string> = new Set([
  "kind", "id", "switchId", "itemId", "endingId", "commandId", "surface",
]);
function collectReadableStrings(value: unknown, out: string[]): void {
  if (typeof value === "string") {
    if (value) out.push(value);
    return;
  }
  if (Array.isArray(value)) {
    for (const item of value) collectReadableStrings(item, out);
    return;
  }
  if (!value || typeof value !== "object") return;
  for (const [key, child] of Object.entries(value as Obj)) {
    if (IGNORED_TEXT_KEYS.has(key)) continue;
    collectReadableStrings(child, out);
  }
}
export const textOf = (value: unknown): string => {
  const parts: string[] = [];
  collectReadableStrings(value, parts);
  return parts.join(" ");
};

export const hash = (s: string): number => { let h = 7; for (const c of s) h = (h * 31 + c.charCodeAt(0)) | 0; return Math.abs(h); };

export const nameOf = (ev: GameEvent | undefined): string => String((ev as { name?: string } | undefined)?.name ?? "");

export const visiblePerson = (ev: GameEvent): boolean => (ev.pages ?? []).some((p) => Boolean((p.graphic as { sprite?: unknown } | undefined)?.sprite) && !(p.graphic as { transparent?: boolean }).transparent);

const COMMAND_BRANCH_KEYS: ReadonlySet<string> = new Set(["then", "else", "branch", "commands", "body"]);
export function walkCommands(list: unknown, visit: (cmd: Obj) => void): void {
  if (!Array.isArray(list)) return;
  for (const raw of list) {
    if (!raw || typeof raw !== "object") continue;
    const cmd = raw as Obj;
    visit(cmd);
    for (const [key, value] of Object.entries(cmd)) if (Array.isArray(value) && (COMMAND_BRANCH_KEYS.has(key) || key.endsWith("Branch"))) walkCommands(value, visit);
    if (Array.isArray(cmd.options)) for (const o of cmd.options) walkCommands((o as Obj | undefined)?.branch, visit);
  }
}

/** 구조화된 장르/프리셋으로 추리 청사진 여부를 판별한다. */
export function isMysteryBlueprint(project: Project): boolean {
  const bp = project.gameBlueprint;
  if (!bp) return false;
  const genre = (bp.genre ?? "").trim().toLowerCase();
  if (genre === "mystery" || genre === "whodunit" || genre === "추리" || genre === "미스터리") return true;
  return (bp.world?.tones ?? []).includes("mystery");
}

/** 모델이 이미 사건을 지었나 — presentItem, author_mystery_case 이벤트, 사람이 하는 범인 고르기(엔딩 갈래와 아닌 갈래가 섞인 선택지). */
export function modelBuiltCase(project: Project): boolean {
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) {
    if (ev.id.startsWith("ev_mystery_") || ev.id.startsWith("ev_case_")) return true;
    let found = false;
    for (const page of ev.pages ?? []) walkCommands(page.commands, (cmd) => {
      if (cmd.kind === "presentItem") found = true;
      if (cmd.kind === "choices" && Array.isArray(cmd.options) && cmd.options.length >= 2 && visiblePerson(ev)) {
        const ends = (cmd.options as Obj[]).map((o) => JSON.stringify(o.branch ?? []).includes('"triggerEnding"'));
        if (ends.some(Boolean) && ends.some((e) => !e)) found = true;
      }
    });
    if (found) return true;
  }
  return false;
}

export interface Resolved { readonly k: number; readonly step: { id: string; place: string; event: string; action: string; needs: string; gives: string }; readonly map: GameMap; readonly ev: GameEvent }

export function resolveSteps(project: Project): Resolved[] {
  const bp = project.gameBlueprint!;
  const norm = (s: string) => s.normalize("NFC").replace(/[\s·・,.!?'"「」『』()[\]~\-_/]+/gu, "").toLowerCase();
  const maps = Object.values(project.maps);
  const blueprintMapFor = (_: Project, place: string): GameMap | undefined => maps.find((m) => m.id === place || norm(m.name ?? "") === norm(place))
    ?? maps.find((m) => { const x = norm(m.name ?? ""), y = norm(place); return Math.min(x.length, y.length) >= 2 && (x.includes(y) || y.includes(x)); });
  const out: Resolved[] = [];
  bp.steps.forEach((step, k) => {
    const map = blueprintMapFor(project, step.place);
    const ev = map?.events.find((e) => e.id === step.event || norm(nameOf(e)) === norm(step.event))
      ?? map?.events.find((e) => !e.id.startsWith("ev_objective") && norm(nameOf(e)).length >= 2 && (norm(nameOf(e)).includes(norm(step.event)) || norm(step.event).includes(norm(nameOf(e)))));
    if (map && ev) out.push({ k, step: step as Resolved["step"], map, ev });
  });
  return out;
}

/** 빈 문자열 여부만 기계적으로 판별한다(키워드 추측 제거). */
export function isProgressWord(word: string): boolean {
  return !word.trim();
}

/** 조사만(괄호로 감싼 이름 뒤에 붙일 때). */
export const jo = (word: string, pair: "이/가" | "을/를" | "은/는" | "와/과"): string => withJosa(word, pair).slice(word.length);

export const KEY_ITEM: { test(text: string): boolean } = { test: () => false };

export const say = (speaker: string, lines: readonly string[]): Command[] => lines.map((body) => ({ kind: "text", speaker, body }) as unknown as Command);

/** 내레이션 줄 앞에 인물 얼굴을 내린다(얼굴이 남으면 그 인물이 서술하는 것처럼 보였다). */
export const CLEAR_FACE = { kind: "changeFace", resourceId: "", position: "left", flipHorizontally: false } as unknown as Command;

export const narrate = (lines: readonly string[]): Command[] => lines.map((body) => ({ kind: "text", body }) as unknown as Command);

/** `<사람 id>_evidence` 조사 칸 — 사람(그림 있는 NPC)이 그 id 를 쥐고 있으면 칸이 아니다. */
export const evidenceSpot = (map: GameMap, giverId: string): GameEvent | undefined => (map.events ?? []).find((e) => e.id === `${giverId}_evidence` && !visiblePerson(e));

export const ACCUSE_PROMPT = "범인은 누구일까?";

/**
 * 마지막(범인 지목) 단계가 잠겨 있을 때 남은 단서를 센다 — 「아직 단서가 모자라다. 남은 단서 2개: 「젖은 장화」(여관 동쪽)·「부엌 장부」」.
 * 앞 단계를 하나씩 마칠 때마다 켜지는 조건으로 페이지를 나눠, 지금 남은 것만 말한다. 되풀이 안전(이름 「남은 단서」 페이지를 다시 쓴다).
 * 왜(2026-10-29 vm3 terra 추리 판정): 단서 없이 장부 보관함을 조사하면 「먼저 금고를 살펴보자.」뿐 — 몇 개가 남았고 어디인지 몰라 맵을 뒤졌다.
 */
/**
 * 이벤트가 놓인 칸(몸 사각 포함)의 가구 이름 — 바닥·벽·깔개·그림자는 뺀다. 없으면 "".
 * 의자 칸 조사(단서 그림을 옆 탁자 위에 얹은 경우, examineArt)는 탁자 위 물건 이름(「책」)이 찾을 것이다.
 */
/**
 * 칩셋 이름표 꼬리(조각 자리·방향·크기 표식)를 떼어 물건 이름만 — 「책장 1w」「탁자 조각 LB」「긴 목재 탁자 상단」「거실 탁자 1,0」 → 책장·탁자·긴 목재 탁자·거실 탁자.
 * 왜(2026-10-29 vm6 terra 추리): 남은 단서 안내가 「「여관 장부」(남서쪽 책장 1w)」로 이름표 꼬리를 그대로 보였다.
 */
export function thingWords(label: string): string {
  const words = label.replace(/\s*\([^()]*\)/gu, "").trim().split(/\s+/u).filter(Boolean);
  return words.length === 1 && /[0-9A-Za-z]/u.test(words[0]!) && !/[가-힣]/u.test(words[0]!) ? "" : words.join(" ");
}
