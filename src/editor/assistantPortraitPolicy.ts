/** 조수가 얼굴·흉상 생성 실패를 임시 그림 등록으로 가리지 못하게 한다. */

const PORTRAIT_KINDS = new Set(["faceset", "picture"]);

export function assistantInventedPortraitError(kind: unknown, dataUrl: unknown): string | undefined {
  if (typeof kind !== "string" || !PORTRAIT_KINDS.has(kind)) return undefined;
  if (typeof dataUrl !== "string" || !dataUrl.trim()) return undefined;
  if (/^data:image\/svg(\+xml)?/i.test(dataUrl.trim())) {
    return "얼굴·흉상·대화 그림은 generate_character_appearance 로 그립니다. 생성에 실패하면 임시 SVG를 등록하지 말고 실패로 보고하세요.";
  }
  return undefined;
}

export const APPEARANCE_IMAGE_ASSET_HINT =
  "캐릭터 얼굴·흉상은 upsert_character_appearance 로 외형을 만든 뒤 generate_character_appearance 로 그리세요. ";
