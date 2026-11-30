// 호스트 모듈(scripts/lib/*)이 저장소(Electron 에서는 앱) 뿌리를 찾는 곳. 부를 때만 계산한다.
//
// 왜 한 곳인가: Electron 메인은 CJS 번들이라 import.meta 가 빈 객체다. `fileURLToPath(import.meta.url)` 을
// 함수 안에 두어도 부르는 순간 던진다 — 2026-11-30 캐릭터 만들기가 'The "path" argument … Received undefined' 로
// 죽었다(workshopGen). Electron 메인은 OPRN_REPO_ROOT 를 앱 경로로 정해 두고, 스크립트로 돌 때만 모듈 URL 을 쓴다.
// build-electron.mjs 검사는 메인 번들의 import.meta.url 읽기를 이 함수·try·존재 확인 밖에서 하면 막는다.
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

/** @param {string | undefined} moduleUrl scripts/lib 아래 모듈의 import.meta.url (CJS 번들에서는 undefined) */
export function hostRepoRoot(moduleUrl) {
  const fromEnv = process.env.OPRN_REPO_ROOT?.trim();
  if (fromEnv) return fromEnv;
  if (moduleUrl) return resolve(dirname(fileURLToPath(moduleUrl)), "..", "..");
  throw new Error("저장소 위치를 모른다 — 번들된 호스트(Electron 메인)는 OPRN_REPO_ROOT 를 정해야 한다(CJS 번들에는 import.meta.url 이 없다).");
}

const META_URL = /\bimport_meta\d*\.url\b/g;
// 부를 때 던지지 않는 읽기: hostRepoRoot(import.meta.url), 존재 확인 그 자체(`X.url ?`·`X.url &&`·`typeof X.url`),
// 그리고 **같은 이름**을 확인한 갈래 안의 읽기(`X.url ? f(X.url) : null` 의 참 갈래, `X.url && f(X.url)` 의 뒤).
// 줄 전체를 봐 주지 않는다 — `a.url ? f(a.url) : f(b.url)` 의 b 는 확인 없이 읽는다.
const ROOT_READ = /\bhostRepoRoot\d*\)?\(import_meta\d*\.url\)/g;
const GUARD = /(typeof\s+)?\b(import_meta\d*)\.url\b(\s*(?:\?(?![.?])|&&))?/g;

/** 한 줄 안에서 안전한 읽기의 시작 위치들. */
function safeReadOffsets(line) {
  const safe = new Set();
  for (const hit of line.matchAll(ROOT_READ)) safe.add(hit.index + hit[0].indexOf("import_meta"));
  /** @type {{ name: string, from: number, to: number }[]} */
  const guarded = [];
  for (const hit of line.matchAll(GUARD)) {
    const [, typeofPrefix, name, op] = hit;
    if (!typeofPrefix && !op) continue;
    const at = hit.index + (typeofPrefix?.length ?? 0);
    safe.add(at);
    const from = hit.index + hit[0].length;
    // typeof 는 «쓸 수 있는 URL» 을 세우는 비교(=== "string" · !== "undefined")일 때만 확인이다 — `=== "undefined" ? f(X.url)` 는 아니다.
    let guardOp = op, guardEnd = from;
    if (typeofPrefix && !op) {
      const compared = /^\s*(?:===?\s*["']string["']|!==?\s*["']undefined["'])\s*(\?(?![.?])|&&)/.exec(line.slice(from));
      if (!compared) continue;
      guardOp = compared[1];
      guardEnd = from + compared[0].length;
    }
    if (guardOp?.includes("&&")) { guarded.push({ name, from: guardEnd, to: line.length }); continue; }
    // `?` 확인(또는 typeof … ?) — 참 갈래는 그 뒤 첫 `:` 까지다.
    const question = guardEnd - 1;
    if (question < 0) continue;
    const colon = line.indexOf(":", question);
    guarded.push({ name, from: question, to: colon < 0 ? line.length : colon });
  }
  for (const hit of line.matchAll(META_URL)) {
    const name = hit[0].slice(0, -".url".length);
    if (guarded.some((g) => g.name === name && hit.index >= g.from && hit.index < g.to)) safe.add(hit.index);
  }
  return safe;
}

/**
 * CJS 번들 글에서 import.meta.url 을 위험하게 읽는 줄. 최상위 읽기는 로드 때 앱을 죽이고(2026-09-22·10-04),
 * 함수 안의 맨 읽기(fileURLToPath·new URL)는 부를 때 그 기능을 죽인다(2026-11-30 workshopGen).
 * try 블록 바로 안(앞 줄이 `try {`)은 던져도 잡히므로 둔다.
 * @param {string} text @returns {{ no: number, line: string, topLevel: boolean }[]}
 */
export function unguardedImportMetaReads(text) {
  const lines = text.split("\n");
  const offenders = [];
  lines.forEach((line, index) => {
    if (!META_URL.test(line)) return;
    META_URL.lastIndex = 0;
    const topLevel = /^\S/.test(line) && !/^(?:var|let|const) [\w$]+ = (?:async )?(?:\([^)]*\)|[\w$]+) =>/.test(line) && !/^(?:async )?function\b/.test(line);
    const safe = safeReadOffsets(line);
    const unsafe = [...line.matchAll(META_URL)].filter((hit) => !safe.has(hit.index)).length;
    const inTry = /\btry\s*\{\s*$/.test(lines[index - 1] ?? "") || /\btry\s*\{.*\bimport_meta\d*\.url\b.*\}\s*catch\b/.test(line);
    if (topLevel || (unsafe > 0 && !inTry)) offenders.push({ no: index + 1, line, topLevel });
  });
  return offenders;
}
