import type { Project } from "@/project/types";

/**
 * 한 줄 고치기가 기존 명령을 빼도 되는지.
 *
 * 실측(2026-11-29): 「골드 말고 좀 특이한 아이템으로」는 골드 보상을 아이템으로
 * 바꾸라는 말인데, 판정 낱말에 「말고」「다르게」가 없어 올바른 교체가
 * 「기존 명령이 사라졌다」로 거절됐다. 「지우지 말고」「손대지 말고」처럼
 * 말리는 말은 지우라는 말이 아니다.
 */
const LOSS_STEMS = [
  "삭제하", "제거하", "교체하", "수정하", "변경하",
  "지워", "지우", "삭제", "제거", "없애", "빼",
  "바꿔", "바꾸", "교체", "수정", "변경", "고쳐", "고치",
].sort((a, b) => b.length - a.length);

const NEGATED_LOSS = new RegExp(`(?:${LOSS_STEMS.join("|")})지\\s*(?:말|마|않)`, "giu");
const ENGLISH_NEGATION = /\b(?:do not|don't|dont)\s+(?:remove|delete|change|replace|modify|swap)\b/giu;

const LOSS_INTENT = new RegExp(
  [
    ...LOSS_STEMS,
    "대신",
    "다르게",
    "다른\\s*(?:거|것|걸로|것으로|아이템|보상|물건)",
    "아니라",
    "아니고",
    "보다는",
    "보단",
    "대체",
    "바꿔치",
    "갈아",
    "(?<!지\\s*)말고",
    "instead",
    "rather",
    "swap",
    "modify",
    "replace",
    "remove",
    "delete",
    "change",
  ].join("|"),
  "iu",
);

const PRESERVE_INTENT = /유지|그대로|보존|남겨|keep|preserve/iu;

/** 추가만 하라는 요청이 명령을 빼면, 한 번 더 만들 때 생성기에게만 붙이는 말. 사용자에게 보이지 않는다. */
export const COMMAND_LOSS_RETRY_NOTE =
  "직전 결과는 남아 있어야 할 명령을 빠뜨렸다. 사용자는 그런 말을 하지 않았다. 원래 명령을 모두 포함한 최종 목록만 다시 출력하라. 요청한 내용만 손보거나 뒤에 더하라.";

/** 한 번 더 만들어도 명령이 빠질 때 사용자에게 보이는 말. 모드 이름·재시도 지시를 넣지 않는다. */
export const DROPPED_COMMANDS_MESSAGE =
  "원래 명령이 빠져서 반영하지 않았어요. 무엇을 어떻게 바꿀지 다시 적어 주세요.";

/** 페이지가 길어 목록 전체를 고칠 수 없을 때. 모델용 모드 이름을 넣지 않는다. */
export const LONG_PAGE_MESSAGE =
  "이 페이지는 명령이 너무 길어 목록 전체를 고칠 수 없어요. 뒤에 더할 내용만 적어 주세요.";

export function promptAllowsCommandLoss(prompt: string): boolean {
  const user = prompt.split(COMMAND_LOSS_RETRY_NOTE)[0] ?? prompt;
  if (PRESERVE_INTENT.test(user)) return false;
  const stripped = user.replace(NEGATED_LOSS, " ").replace(ENGLISH_NEGATION, " ");
  return LOSS_INTENT.test(stripped);
}

const REWARD_SWAP = /골드|금화|돈|머니|money|gold|\d+\s*G|보상|아이템|포션|물약|도구/iu;
const POTION_WORD = /포션|물약|회복|potion/iu;
const TREASURE_NAME = /부적|보석|유물|수정|열쇠|왕관|메달|비약|성수|고대|신비/u;

/** 골드·보상을 아이템으로 바꾸라는 요청이면 자료집에 있는 아이템 하나를 고른다. 없으면 null. */
export function rewardItemForPrompt(project: Project, prompt: string): { id: string; name: string } | null {
  if (!promptAllowsCommandLoss(prompt) || !REWARD_SWAP.test(prompt)) return null;
  const items = project.database.items.filter((item) => item.id && item.name?.trim());
  if (!items.length) return null;
  const named = (pattern: RegExp) => items.find((item) => pattern.test(`${item.name} ${item.id}`));
  if (POTION_WORD.test(prompt)) {
    const potion = named(POTION_WORD) ?? items.find((item) => item.type === "medicine");
    const chosen = potion ?? items[0]!;
    return { id: chosen.id, name: chosen.name };
  }
  // 새 프로젝트(슬림 스타터)에도 있는 열쇠·부적 이름을 포션보다 먼저 고른다.
  const treasure = items.find((item) => TREASURE_NAME.test(item.name));
  const special = items.find((item) => item.type === "special" || item.type === "switch");
  const chosen = treasure ?? special ?? items[0]!;
  return { id: chosen.id, name: chosen.name };
}

/** 페이지 작성기 시스템 지시. 교체가 아니면 null. */
export function rewardReplacementHint(project: Project, prompt: string): string | null {
  const item = rewardItemForPrompt(project, prompt);
  if (!item) return null;
  return [
    "## 보상 교체",
    `이 요청은 지금 보상을 「${item.name}」(itemId ${item.id}) 로 바꾸는 것이다.`,
    `돈을 주는 changeGold 는 최종 목록에서 빼고, {"kind":"changeItem","itemId":"${item.id}","op":"+=","amount":1} 을 넣는다.`,
    "골드·G·돈이 적힌 대사는 그 아이템을 얻었다는 말로 고친다.",
    "소리·대기·화면 연출처럼 보상과 상관없는 명령은 그대로 둔다. 위 목록에 없는 itemId 를 만들지 마라.",
  ].join("\n");
}
