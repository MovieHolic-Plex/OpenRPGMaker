// 할 일 검사기의 이름 정규화 — NFC·소문자·공백/문장부호 정규화만 수행한다(레거시 영-한 동의어·NPC 접미사·조사 제거 휴리스틱은 제거).

/** 비교용 순수 정규화 꼴: NFC·소문자·공백/문장부호/기호 제거. */
export function normName(raw: string | undefined | null, _keepParens = false): string {
  return String(raw ?? "").normalize("NFC").toLowerCase().replace(/[\s\p{P}\p{S}_]+/gu, "");
}

/** 두 이름이 같은 것을 가리키나: 0=아님, 2=포함(짧은 쪽 ≥ 긴 쪽 절반), 3=같음. */
export function nameScore(want: string, have: string | undefined | null): number {
  if (!have) return 0;
  const a = normName(want), b = normName(have);
  if (!a || !b) return 0;
  if (a === b) return 3;
  const short = a.length <= b.length ? a : b, long = a.length <= b.length ? b : a;
  return short.length >= 2 && short.length * 2 >= long.length && long.includes(short) ? 2 : 0;
}

export const nameMatches = (want: string, have: string | undefined | null): boolean => nameScore(want, have) > 0;

/** 편집 거리(글자 단위, 짧은 이름용). */
function editDistance(a: string, b: string): number {
  const A = [...a], B = [...b];
  let prev = Array.from({ length: B.length + 1 }, (_, i) => i);
  for (let i = 1; i <= A.length; i++) {
    const cur = [i];
    for (let j = 1; j <= B.length; j++) cur[j] = Math.min(prev[j]! + 1, cur[j - 1]! + 1, prev[j - 1]! + (A[i - 1] === B[j - 1] ? 0 : 1));
    prev = cur;
  }
  return prev[B.length]!;
}

/** 이름 후보 가운데 가까운 것 몇 개(맞춤 실패 설명용). */
function nearestNames(want: string, names: Iterable<string>, n = 3): string[] {
  const a = normName(want);
  const seen = new Set<string>();
  const scored: { name: string; d: number }[] = [];
  for (const name of names) {
    if (!name || seen.has(name)) continue;
    seen.add(name);
    const b = normName(name);
    if (!b) continue;
    const shared = [...new Set(a)].filter((ch) => b.includes(ch)).length;
    scored.push({ name, d: editDistance(a, b) - shared * 0.5 });
  }
  return scored.sort((x, y) => x.d - y.d).slice(0, n).map((s) => s.name);
}

export const hint = (want: string, names: Iterable<string>, en = false): string => {
  const near = nearestNames(want, names);
  if (en) return near.length ? ` Closest: ${near.map((x) => `"${x}"`).join(", ")}` : " There are no candidates at all.";
  return near.length ? ` 가까운 후보: ${near.map((x) => `「${x}」`).join(", ")}` : " 후보가 하나도 없다";
};

/** 역할명 추측 휴리스틱 제거 — TodoCheck.boss 필드를 사용한다. */
export const bossRoleOnly = (_name: string): boolean => false;
