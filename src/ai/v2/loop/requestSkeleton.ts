// 요청 뼈대(H1)와 자연어 부정 표현 제거 휴리스틱은 지웠다 — 의도는 declare_turn 이 선언한다.

/** 레거시 호환용 항등 함수(자연어 부정 키워드 정규식 제거). */
export const withoutDeclinedFights = (text: string): string => text;
