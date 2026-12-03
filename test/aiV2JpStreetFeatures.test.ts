// 일본 거리 빌더는 spec.features 를 정확한 id 로만 읽는다 — 가게는 키트 id·꼬리, 소품은 JP_STREET_PROPS 의 id(AUDIT §7, §10 9번).
import { describe, expect, it } from "vitest";
import { JP_CITY_CARD, JP_CITY_PRESETS_CARD, JP_STREET_PROPS, jpKitForFeature } from "@/ai/v2/place/builders/jpCity";

describe("jpKitForFeature", () => {
  it("키트 id · kit:jp_city/ 앞붙임 · 새 가족 꼬리를 받는다", () => {
    expect(jpKitForFeature("ramen")).toBe("jp-bldg-f-ramen");
    expect(jpKitForFeature(" Konbini ")).toBe("jp-bldg-f-konbini");
    expect(jpKitForFeature("jp-bldg-f-furuhon")).toBe("jp-bldg-f-furuhon");
    expect(jpKitForFeature("kit:jp_city/jp-bldg-f-koban")).toBe("jp-bldg-f-koban");
    expect(jpKitForFeature("jp-bldg-shop-fish")).toBe("jp-bldg-shop-fish");
  });
  it("이름·별칭·비슷한 말은 키트가 아니다", () => {
    for (const word of ["라멘집", "police box", "파출소", "conbini", "bookshop", "convenience store", "상점가", "shop", ""]) expect(jpKitForFeature(word), word).toBeUndefined();
  });
  it("소품 id 는 키트가 아니다 — 키트 꼬리와 같은 clinic · mansion 은 거리에서 소품으로 읽고 카드 꼬리 줄에 없다", () => {
    const shared = ["clinic", "mansion"];
    for (const id of Object.keys(JP_STREET_PROPS).filter((k) => !shared.includes(k))) expect(jpKitForFeature(id), id).toBeUndefined();
    for (const id of shared) expect(JP_CITY_PRESETS_CARD, id).not.toMatch(new RegExp(`street features shop kit tails: [^\\n]*\\b${id}\\b`, "u"));
  });
  it("카드는 id 를 싣는다 — 낱말 짝(자판기/vending) 대신", () => {
    expect(JP_CITY_CARD).toContain("features = exact ids");
    expect(JP_CITY_CARD).not.toContain("no bicycle");
    expect(JP_CITY_CARD).not.toContain("books·cafe");
    const m = /exact kit tails from ([^…]+)…/u.exec(JP_CITY_CARD);
    expect(m).not.toBeNull();
    for (const tail of m![1]!.split("·")) expect(jpKitForFeature(tail), tail).toBe(`jp-bldg-f-${tail}`);
    expect(JP_CITY_PRESETS_CARD).toContain("street features shop kit tails: ");
    expect(JP_CITY_PRESETS_CARD).toContain(" ramen ");
  });
});
