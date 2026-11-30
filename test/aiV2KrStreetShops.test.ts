// 한국 거리 빌더(kr-modern street)는 가게를 spec.features 의 정확한 이름으로만 받는다 — 이름·목적 글을 낱말로 읽지 않는다(AUDIT §7, §10 9번).
import { describe, expect, it } from "vitest";
import { KR_STREET_SHOPS, krStreetShops } from "@/ai/v2/place/builders/modernCity";
import type { PlaceSpec } from "@/ai/v2/shared/types";

const spec = (over: Partial<PlaceSpec>): PlaceSpec => ({ type: "street", name: "카페 거리", style: "kr-modern", ...over }) as PlaceSpec;

describe("krStreetShops", () => {
  it("features 가운데 가게 이름과 정확히 같은 말만 가게다", () => {
    expect(krStreetShops(spec({ features: ["편의점", "카페", "카페", " 은행 "] }))).toEqual({ shops: ["편의점", "카페", "은행"], unknown: [] });
  });
  it("이름·목적 글은 가게를 부르지 않는다", () => {
    expect(krStreetShops(spec({ name: "편의점 앞 카페 골목", zones: [{ id: "a", kind: "카페", purpose: "은행 옆" }] as PlaceSpec["zones"] })).shops).toEqual([]);
  });
  it("가게 이름이 아닌 말은 따로 돌려준다(빌더가 알린다)", () => {
    expect(krStreetShops(spec({ features: ["커피숍", "편의점 하나", "창고"] }))).toEqual({ shops: ["창고"], unknown: ["커피숍", "편의점 하나"] });
  });
  it("목록은 열세 가게", () => {
    expect(KR_STREET_SHOPS).toHaveLength(13);
  });
});
