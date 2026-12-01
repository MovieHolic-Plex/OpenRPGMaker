---
name: face-gen
description: "Generate custom character bust/face portraits and expression sets directly with generate_character_appearance instead of settling for ill-fitting bundled faces. Defaults to 144px high-density pixel art (portraitStyle:'pixel-hd') to harmonize with pixel maps, or 256px smooth illustration (portraitStyle:'smooth') when requested."
---

# face-gen — 맞춤 캐릭터 흉상·얼굴 생성 스킬 (144px 고밀도 도트 기본 / 256px Smooth 선택)

도구: `generate_character_appearance` (원스텝), `upsert_character_appearance`, `upsert_actor`.

## 언제 번들 대신 바로 생성하는가

번들(`list_npc_graphics` / `list_resources`)에만 매달려 어설픈 대역을 끼워 넣지 않는다. 아래 중 하나라도 해당하면 **바로 `generate_character_appearance`로 새 초상을 그린다**:

1. 사용자가 **특정 외형·분위기·직업·특징**을 말했을 때 (예: "은발에 안대 쓴 여검사", "고양이 귀 연금술사", "사이버펑크 의수 해커").
2. 게임의 **핵심 주연(주인공·동료·히로인·메인 빌런·간판 NPC)** 인데 번들에 딱 들어맞는 인물이 없을 때.
3. 사용자가 **"새로 그려줘 / 흉상 만들어줘 / 초상 바꿔줘"** 등 생성·교체를 요청했을 때.

일반 행인·마을 단역처럼 번들에 정확히 맞는 짝이 있을 때만 번들을 쓴다.

## 이중 출력 규격 (`portraitStyle`)

- **`portraitStyle: "pixel-hd"` (기본 · 추천)**: **높이 144px 고밀도 도트 (`pixelated`)**. 고해상도 2D JRPG 원화에서 눈·장식 원색을 보존하며 144px 이진 알파로 구워 도트 맵·걷기칩과 가장 자연스럽게 어우러진다.
- **`portraitStyle: "smooth"` (선택)**: **높이 256px 매끈한 일러스트 (`smooth`)**. 사용자가 "부드러운 일러스트 / 256px smooth / 비주얼노벨·현대 애니풍"을 원하거나 현대 연애 프로젝트일 때 선택한다.
- **프로젝트 전체 공용 초상 일괄 전환**: 사용자가 게임 전체 공용 초상(541종)을 256px Smooth 또는 144px 도트로 바꾸고 싶어하면 `set_project_settings({ dialogue: { portraitStyle: "smooth" | "pixel-hd" } })` 를 호출한다. `generate_character_appearance`에서 `portraitStyle`을 생략하면 프로젝트의 `system.portraitStyle` 기본값을 따른다.
- **얼굴 (`slot: "face"`)**: 48px 대화창 얼굴칸·메뉴용 초상.
- **표정 세트 (`expressions`)**: 대사 감정 변화가 있는 주요 인물은 `["neutral", "happy", "sad", "angry", "surprised"]` 를 한 번에 넘겨 일관된 표정 세트를 만든다.

## 원스텝 호출 패턴 (가장 쉬운 방법)

`upsert_character_appearance` → `generate_character_appearance` → `upsert_actor` 를 3번 나눠 부를 필요 없이 **한 번에** 호출한다:

```json
{
  "name": "세라",
  "description": "긴 은발과 오른쪽 검은 안대를 쓴 젊은 여기사, 남색 망토와 은빛 흉갑, 차분한 눈빛",
  "slot": "bust",
  "portraitStyle": "pixel-hd",
  "expressions": ["neutral", "happy", "sad", "angry", "surprised"],
  "actorIds": ["actor_1"],
  "replace": true
}
```

- `portraitStyle` 을 생략하면 기본 `"pixel-hd"` (144px 고밀도 도트)로 생성된다. 매끈한 일러스트를 원하면 `"smooth"` (256px)를 넘긴다.
- `appearanceId`를 생략하고 `name`을 주면 외형 레코드를 자동으로 만든다.
- `actorIds`를 주면 생성 직후 해당 배우에 `appearanceId`를 자동으로 연결한다(배우에 `bustResourceId` 필드는 없고, 외형 `bust` 칸을 런타임이 읽는다).
- `charset` (`{ resourceId, characterIndex }`)을 같이 주면 기존 걷기 칩의 머리색·복장을 참조해 얼굴·흉상을 일치시킨다.
- 이미 번들/초상이 붙은 인물의 그림을 새로 그리거나 교체할 때는 반드시 `replace: true`를 준다.

## 외형 설명(`description`) 작성 요령

짧더라도 **시각적으로 결정적인 5요소**를 구체적으로 적는다:
1. **성별·연령대·종족** (예: 20대 초반 여성 엘프 / 50대 수염 난 대장장이)
2. **머리 모양·색 + 눈 색** (예: 허리까지 오는 은발 포니테일, 에메랄드빛 눈)
3. **상반신 복장·주 색상** (예: 금장 테두리 남색 마법학교 재킷, 붉은 리본)
4. **시그니처 장식** (예: 이마 위 황동 고글, 둥근 안경, 흉터, 모자)
5. **분위기·표정** (예: 자신감 있는 미소 / 냉철하고 무표정한 눈매)

## 금지 사항

- 생성에 실패했을 때 `upsert_resource`로 임시 SVG나 가짜 그림을 등록하지 않는다 — 실패 원인을 정직하게 보고한다.
- `generate_image_asset`으로 캐릭터 얼굴·흉상을 우회 등록하지 않는다 — 항상 `generate_character_appearance`를 쓴다.
- 한 장짜리 초상을 4×4 페이스셋 격자라고 부르지 않는다.
