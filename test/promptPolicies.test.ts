import { describe, expect, it } from "vitest";
import { OBJECT_GEN_POLICY_LINE } from "@/ai/promptPolicies";

describe("OBJECT_GEN_POLICY_LINE", () => {
  it("tells the assistant to pick by context among same-name, same-rank rows, and otherwise let the tool diversify by seed and placement", () => {
    expect(OBJECT_GEN_POLICY_LINE).toContain("같은 이름·같은 순위");
    expect(OBJECT_GEN_POLICY_LINE).toContain("맥락에 맞게");
    expect(OBJECT_GEN_POLICY_LINE).toContain("자리마다 시드");
    expect(OBJECT_GEN_POLICY_LINE).toContain("있는 것을 찾는다");
  });
});
