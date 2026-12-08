// 4x4 얼굴 시트를 48x48 낱장 PNG 로 물리 분할하고, 낱장 리소스 목록
// src/assets/facesetFaceAssets.ts 를 다시 생성한다.
//
// 왜 파일을 쪼개는가: 얼굴은 "시트 + 칸 번호" 쌍이 아니라 **그림 한 장**이다.
// 데이터·에디터·런타임 어디에도 시트 칸 번호 계약이 남지 않게 하려면 파일부터 낱장이어야 한다.
//
// 칸 번호 -> 좌표 규약(레거시 시트와 동일한 row-major): col = n % 4, row = floor(n / 4),
// 잘라낼 영역 = (col*48, row*48, 48, 48). 파일 이름은 00..15 (2자리 0 채움).
//
// 사용:
//   node scripts/slice-faceset-sheets.mjs            # 낱장 PNG + TS 목록 생성(멱등)
//   node scripts/slice-faceset-sheets.mjs --verify    # 쓰지 않고 검사만. 불일치 1개라도 있으면 exit 1
import { existsSync } from "node:fs";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import * as JimpModule from "jimp";

const Jimp = JimpModule.Jimp ?? JimpModule.default ?? JimpModule;

const SCRIPT_NAME = "scripts/slice-faceset-sheets.mjs";
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const ROOT_DIR = path.resolve(SCRIPT_DIR, "..");
const GENERATED_TS_PATH = path.join(ROOT_DIR, "src", "assets", "facesetFaceAssets.ts");

const FACE_SIZE = 48;
const COLUMNS = 4;
const ROWS = 4;
const FACE_COUNT = COLUMNS * ROWS;

// 시트 목록은 하드코딩이다 — 디렉터리 스캔으로 자동 수집하면 낱장 결과물(하위 디렉터리)이나
// 얼굴이 아닌 정사각 이미지까지 다시 쪼개려 든다.
const SHARED_EXPRESSION_NAMES = [
  "기본 미소", "행복한 눈웃음", "활짝 웃음", "흐뭇함 / 만족",
  "놀람", "당황 / 민망함", "의심 / 시큰둥함", "진지함 / 무표정",
  "불만 / 짜증", "분노 / 고함", "슬픔 / 울먹임", "울음 / 눈물",
  "걱정 / 불안", "자신감 / 결의", "수줍은 미소 / 호감", "윙크 / 장난스러움",
];

const SHARED_SETS = JSON.parse(await readFile(path.join(SCRIPT_DIR, "shared-face-expression-sources.json"), "utf8"));

// 생성 짝 얼굴 칸 이름(짝 걷기 그림의 라벨). 빈 칸은 이름 없이 남는다.
const MISSING_FACE_NAMES = {
  "missing-people": [
    "닌자 소녀", "삐쭉머리 안경 소년", "이국적인 모자 청년", "머리 장식 이국 여성",
    "대머리 이국 주민", "노란 전통옷 남성", "청년 병사", "붉은 머리띠 청년 전사",
    "기모노 여성", "난쟁이 병사", "청록 머리 무도가", "갈색 고양이",
    "붉은 머리 하피", "황동 기계 병사", "검은 후드 인물", "보라 후드 마족",
  ],
  "missing-scarloxy": [
    "빨간 테두리 흰 모자 소년", "금발 소년", "초록 벙거지 소년", "보라 머리 소녀",
    "갈래머리 소녀", "남색 머리 소년", "밀짚모자 농부", "물 도장 관장",
    "불 도장 관장", "풀 도장 관장", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-monster": [
    "보물상자 미믹", "붉은 드래곤", "붉은 불꽃", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-party-people": [
    "금발 갑옷 전사", "중절모 신사", "빵모자 소년", "주황 터번 노인",
    "보라 두건 노파", "양갈래 소녀", "붉은 머리 하녀", "대머리 수염 은자",
    "초록 옷 노학자", "빈 칸", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-party-monster1": [
    "황금 비룡", "개미귀신", "업화 정령", "마장군",
    "트렌트", "버섯 요정", "갓파", "구미호",
    "너구리 둔갑사", "이끼 골렘", "얼음 요정", "만드라고라",
    "살아있는 갑옷", "초롱 귀신", "저주 인형", "마도서",
  ],
  "missing-party-monster2": [
    "허수아비", "촛불 임프", "예티", "인어 전사",
    "사이클롭스", "나방 인간", "바실리스크", "지니",
    "키메라", "타락 천사", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-party-vehicles": [
    "쪽배", "범선", "철갑선", "열기구",
    "굴착기", "전차", "비공정", "미확인 비행체",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-fantasy-people1": [
    "마을 대장장이 장인", "마법학회 우등생", "숲 엘프 궁수", "진홍 베레모 음유시인",
    "태양성전 여기사", "철권 무도가 사부", "별빛 연금술사 소녀", "화염수염 룬 전사",
    "달빛 신사 무녀", "태엽 거리 명탐정", "숲속 약초사 소년", "창해 해적 선장",
    "장미 결투 펜서", "별지기 점성술사", "백은 성녀 클레릭", "교황청 대주교",
  ],
  "missing-fantasy-people2": [
    "역병 의사 약제사", "등짐 보부상 행상인", "모험가 길드 접수원", "주점 간판 웨이트리스",
    "왕실 주방장 셰프", "백수염 대현자", "은랑 수인 무사", "고양이 수인 의적",
    "용인족 진홍 창기사", "칠흑 가면 마검사", "암흑 교단 사령술사", "탄광 곡괭이 광부",
    "항구 노선원 어부", "황금 사자 국왕", "사파이어 왕비", "푸른 왕세자",
  ],
  "missing-fantasy-people3": [
    "장미 에메랄드 왕녀", "왕국 근위대장", "왕국 재상", "성문 경비병",
    "은발 저택 노집사", "홍련 화염 마도사", "빙결 수정 마녀", "뇌전 마도 술사",
    "전통 뿔 소환사 소녀", "마법 도서관 사서", "성좌 연금술사", "그림자 암살 자객",
    "방랑 카드 도박사", "황야 현상금 사냥꾼", "할리퀸 궁정 광대", "인자한 마을 촌장",
  ],
  "missing-fantasy-people4": [
    "해바라기 빵집 소녀", "그리핀 기사단 성전사", "수도원 수련 수녀", "순례 수도승",
    "대성당 종지기 소년", "제국 해군 제독", "산호 진주 잠수사", "조선소 선박 목수",
    "비단길 대상인", "설원 부족 족장", "오로라 무희", "고원 매사냥꾼",
    "설원 순록지기 소녀", "궁정 바이올린 연주가", "스테인드글라스 유리공예가", "청록 모자 유랑 음유시인",
  ],
  "missing-fantasy-people5": [
    "왕실 조향사 숙녀", "고대 유적 고고학자", "진홍 마수 조련사", "비취 연꽃 권법가",
    "약초 다관 여주인", "천공 비공정 함장", "비공정 항법사", "증기 기관 정비공",
    "비공정 신호수 소년", "고대수 대드루이드", "꽃숲 수호 처녀", "황금벌꿀 양봉가",
    "버섯 채집꾼 소녀", "사막 신기루 검무사", "오아시스 물의 무녀", "대상단 호위무사",
  ],
  "missing-fantasy-people6": [
    "태양신전 서기관", "은화살 마녀사냥꾼", "진홍 밤의 귀족", "묘지 등불지기",
    "오페라 프리마돈나", "왕립 학술원 학장", "왕립 구호 의무관", "혜성 관측소 천문학자",
    "태엽 자동인형 집사", "풍차 방앗간 주인", "포도원 소믈리에", "목장 양치기 처녀",
    "마을 우편배달 소년", "대투기장 검투사 챔피언", "창공 페가수스 여기사", "강철 포병대 사수",
  ],
  "missing-fantasy-people7": [
    "마상시합 전령관", "주홍 단풍 낭인 검객", "청자 부채 가희", "화산 흑요석 대장장이",
    "성운 신탁 예언자", "포구 청년 어부", "꽃바구니 꽃집 소녀", "벽난로 뜨개질 할머니",
    "순백 레이스 드레스 숙녀", "어물전 여주인 상인", "방어구점 주인 장인", "만물상 도구점 주인",
    "의상실 재단사 아가씨", "훈제 정육점 주인", "도자기 가마 도공", "가죽 구두 노수선공",
  ],
  "missing-fantasy-people8": [
    "시계탑 노시계공", "여관 안주인 아주머니", "우물가 빨래터 아낙", "사과밭 과수원 농부",
    "목장 치즈 아가씨", "약초방 산파 할머니", "장터 심부름꾼 소년", "글방 책가방 소녀",
    "야경꾼 순찰 경비", "골동품 감정사 상인", "밀랍 양초 공방녀", "석조 다리 석공",
    "약초원 원예 할아버지", "적창 기병대 기사", "은방패 구호기사", "청록 깃털 총사",
  ],
  "missing-fantasy-people9": [
    "왕실 의전 시종관", "자수정 공작부인", "젊은 자작 도련님", "귀족 저택 가정교사",
    "성채 저택 메이드", "저택 총괄 메이드장", "왕립 재무관 판관", "모험가 길드 총단장",
    "왕립 지도제작사", "전서구 통신병 소녀", "왕실 숲 여사냥꾼", "지하감옥 철쇠 간수장",
    "영지 징세관 집달관", "궁정 초상화 화가", "기사단 견습 종자 소년", "에메랄드 외교 특사",
  ],
  "missing-scarloxy-people1": [
    "열혈 에이스 카이", "약초 원예사 플로라", "일렉트릭 보더 볼트", "몬스터 치유사 세레나",
    "곤충채집 소년 레오", "몬스터 생태박사 시더", "설산 무녀 관장 유키", "고대유적 탐사가 바위",
    "화염 관장 볼케이노", "심해 관장 코랄", "일렉트로 관장 비트", "격투 사범 강철",
    "점성술 관장 루나", "강철 관장 아이언", "드래곤 관장 드레이크", "페어리 스타 리본",
  ],
  "missing-scarloxy-people2": [
    "냉혹한 라이벌 실버", "명랑 라이벌 벨라", "네뷸라단 단원 남", "네뷸라단 단원 여",
    "네뷸라단 간부 아레스", "몬스터 레인저 레온", "폭주 배틀러 스파크", "영계 영매사 미즈키",
    "상점 점원 민트", "몬스터 브리더 하나", "배틀 카페 셰프 피에르", "항구 선원 마린",
    "신사 수집가 아서", "트레이너 스쿨 유나", "박물관 학예사 올리비아", "마을 순찰경관 제니",
  ],
  "missing-fantasy-people10": [
    "상아탑 연대기 사관", "현상수배소 기록 서기", "백전노장 방패 여전사", "왕실 온실 정원사",
    "은퇴한 검성 노사부", "드워프 맥주 양조장인", "드워프 보석세공 여장인", "하이엘프 달빛 부여술사",
    "우드엘프 약초 파수꾼", "하플링 파이 제빵사", "청랑 수인 정찰병", "여우 수인 영술사",
    "황금갈기 수인 투사", "흑각 마족 계약술사", "별빛 룬 각인사", "연금 호문쿨루스 소녀",
  ],
  "missing-fantasy-people11": [
    "결계 방호 마도사", "초록 온실 식물마녀", "태양신전 원로 성기사", "대성당 성가대 수녀",
    "산사 종루 노승려", "수정구 점술사 여인", "마법 두루마리 필사가", "마법지팡이 세공 장인",
    "마도 태엽 기공사", "해안 절벽 등대지기", "범선 일등 항해사", "남해 향신료 무역상",
    "부두 그물 직조 아낙", "사막 유목 풍수사", "오아시스 유리병 여상인", "황금 바자르 보석상",
  ],
  "missing-fantasy-people12": [
    "대초원 기마 궁수", "초원 독수리 노샤먼", "북방 피오르드 음유전사", "설원 모피 사냥꾼",
    "온천 여관 여장", "청죽 피리 유랑 악사", "동방 비취 어사 관료", "동방 성문 파수 포졸",
    "비단 자수 직녀", "고산 차밭 청년 일꾼", "방울 부적 도사", "빙하 썰매꾼 청년",
    "화산 유황 연금사", "보물상자 자물쇠 장인", "미궁 등불 길잡이", "미궁 야영지 요리사",
  ],
  "missing-fantasy-people13": [
    "고대유물 감정사 소녀", "유랑단 곡예 무용수", "향로 정화 수녀", "유랑 인형극 단장",
    "참나무 숲 나무꾼", "나루터 강 뱃사공", "봄축제 화관 아가씨", "밤까마귀 비밀 전령",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-heroes1": [
    "양서 기사", "원시 전사 소녀", "마법사 소녀", "고철 로봇",
    "도적 정찰병", "연보라 마법사", "노장군", "무대 가수",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-scarloxy-people3": [
    "경찰관 · 남색 제복", "연구원 · 흰 가운", "간호사 · 분홍 머리 흰 드레스", "단원 · 검은 코트(남)",
    "단원 · 검은 코트(여)", "낚시꾼 · 카키 모자", "캠퍼 · 밀짚모자", "등산가 · 갈색 모자",
    "곤충채집 소년", "숲지기 · 초록 튜닉", "탐험가 · 황토 옷(여)", "라이벌 · 붉은 모자",
    "여자 트레이너 · 분홍 재킷", "여학생 · 남색 리본", "신관 · 청록 로브", "얼음 도장 보스",
  ],
  "missing-scarloxy-people4": [
    "전기 도장 보스", "바위 도장 보스", "에스퍼 도장 보스", "어린이 · 금발 갈래머리",
    "해변 관광객", "박사 · 흰 가운", "학생 · 흰 셔츠 붉은 넥타이(남)", "요리사 · 높은 흰 모자",
    "레인저 · 초록 챙 모자", "점원 · 청록 캡·앞치마(남)", "점원 · 하늘색 리본·앞치마(여)", "행상인 · 갈색 둥근 모자",
    "수영 선수 · 파란 수영모(남)", "수영 선수 · 분홍 수영모(여)", "뱃사람 · 흰 선원 모자", "인명구조원 · 흰 선캡 붉은 십자",
  ],
  "missing-wizarding1": [
    "노년 지팡이 장인", "지팡이 시험 학생", "마법약 교사", "마법약 학생",
    "마법약 조교", "그리핀도르 학생", "슬리데린 학생", "래번클로 학생",
    "후플푸프 학생", "교수", "성 관리인", "사서",
    "부엉이 우편 담당 학생", "겨울 마법 우편 배달원", "마법약 앞치마 학생", "기어 정비사",
  ],
  "missing-wizarding2": [
    "마차 승차 안내인", "여행 망토 학생", "귀마개 약초학 학생", "온실 담당 교수",
    "야간 치료사", "붕대 환자", "퀴디치 선수 (그리핀도르)", "퀴디치 선수 (슬리데린)",
    "퀴디치 선수 (래번클로)", "퀴디치 선수 (후플푸프)", "보트 안내인", "노 젓는 학생",
    "허니듀크 포장 작업자", "마법 상점 직원", "헛간부엉이 (걷기 시트)", "수리부엉이 (걷기 시트)",
  ],
  "missing-wizarding3": [
    "흰부엉이 (걷기 시트)", "맨드레이크", "초콜릿 개구리", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
    "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-scarloxy-people5": [
    "노인 · 흰 머리(남)", "노인 · 회색 머리 보라 숄(여)", "마을 아저씨 · 갈색 납작모자", "마을 아주머니 · 하늘색 머릿수건 앞치마",
    "마을 소년 · 초록 민소매", "우비 어린이 · 노란 후드", "어린이 · 붉은 리본 분홍 원피스(여)", "점쟁이 · 노란 터번 보라 로브",
    "땅 도장 보스", "불 도장 보스(검은 코트)", "물 도장 보스(청록 머리)", "격투 도장 보스",
    "비행 도장 보스", "독 도장 보스", "벌레 도장 보스", "고스트 도장 보스",
  ],
  "missing-scarloxy-people6": [
    "강철 도장 보스", "드래곤 도장 보스", "남학생 · 회색 블레이저 붉은 넥타이", "역무원 · 남색 제복 붉은 띠 모자",
    "배달원 · 붉은 캡 노란 제복", "등대지기 · 노란 우비", "낚시 대회 참가자 · 베이지 버킷햇", "포획 대회 참가자 · 노란 바이저",
    "연구소 조수 · 하늘색 머리띠 가운(여)", "연구소 조수(남) · 회백 가운", "목장 주인 · 카우보이 모자", "사육사 · 노란 두건 갈색 앞치마",
    "요리사 · 높은 흰 모자(여)", "야구 소년 · 남색 캡", "서퍼 · 금발 하늘색 상의", "체조 소년 · 노란 상의",
  ],
  "missing-scarloxy-people7": [
    "사진가 · 붉은 캡 회색 조끼", "소풍 소녀 · 분홍 머리", "캡 소녀 · 자주 캡", "신입 트레이너(소년) · 남색 모자",
    "금발 소년 · 팥색 십자 후드", "청록 머리 · 주황 조끼 초록 반바지", "보라 머리 · 민트 십자 후드", "회청 머리 · 흰 탱크톱",
    "황갈 머리 소녀 · 연두 줄무늬 후드", "붉은 머리 · 초록 줄무늬 후드", "보라 올림머리 소녀 · 청록 상의", "적갈 머리 · 흰 탱크톱 보라 띠",
    "갈색 머리 · 보라 줄무늬 후드", "올리브 머리 · 붉은 재킷 흰 탱크톱", "파란 캡 · 올리브 십자 상의", "갈색 둥근 모자 · 연두 티셔츠",
  ],
  "missing-undead-boss1": [
    "리치 대군주", "고대 해골 드래곤", "거대 시체 누더기 괴수", "심연 사령 기마왕", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-undead1": [
    "감염된 시민 좀비", "감염된 여학생 좀비", "감염된 직장인 좀비", "감염된 경찰관 좀비", "방호복 생물재해 좀비", "폐병원 간호사 좀비", "변이 거구 좀비", "굶주린 구울 추적자", "역병 걸린 마을 좀비", "타락한 망자 기사", "해골 보병 전사", "해골 숲 사수", "고대 사막 미라", "부적 붙은 강시", "통곡의 밴시 망령", "기워 만든 누더기 골렘",
  ],
  "missing-scarloxy-people8": [
    "흰 머리 · 청록 십자 상의", "갈색 머리 · 하늘색 조끼", "금발 · 파란 조끼", "청록 머리 소녀 · 카키 줄무늬 상의",
    "남색 캡 · 초록 십자 상의", "자주 머리 · 분홍 십자 상의", "청록 캡 · 노란 상의", "갈색 머리 · 하늘색 반팔",
    "검은 모자 · 붉은 줄무늬 상의", "남청 머리 · 갈색 십자 상의", "아스트라 엄마", "아스트라 천문박사",
    "아스트라 주인공", "아스트라 센터 직원", "빈 칸", "빈 칸",
  ],
  "missing-modern-school1": [
    "남학생 1", "남학생 2", "남학생 3", "남학생 4", "남학생 5", "남학생 6", "남학생 7", "남학생 8", "남학생 9", "남학생 10", "여학생 1", "여학생 2", "여학생 3", "여학생 4", "여학생 5", "여학생 6",
  ],
  "missing-modern-school2": [
    "여학생 7", "여학생 8", "여학생 9", "여학생 10", "운동부 남학생", "운동부 여학생", "미술부 여학생", "방송·밴드부 남학생", "남교사", "여교사", "체육 교사", "보건 교사", "교장 선생님", "학교 경비원", "급식·매점 직원", "학생회장",
  ],
  "missing-modern-city1": [
    "사복 청년 남 1", "사복 청년 남 2", "사복 청년 남 3", "사복 청년 남 4", "사복 청년 여 1", "사복 청년 여 2", "사복 청년 여 3", "사복 청년 여 4", "사복 청년 남 5", "사복 청년 여 5", "직장인 남 1", "직장인 남 2", "직장인 남 3", "직장인 남 4", "직장인 여 1", "직장인 여 2",
  ],
  "missing-modern-city2": [
    "직장인 여 3", "직장인 여 4", "경찰관 (남)", "경찰관 (여)", "소방관", "의사 (남)", "간호사 (여)", "구급대원", "편의점 직원 (남)", "편의점 직원 (여)", "바리스타", "요리사", "배달원", "정비공", "기자·사진사", "운전기사",
  ],
  "missing-modern-city3": [
    "현대 어린이 남 1", "현대 어린이 여 1", "현대 어린이 남 2", "중년 시민 남 1", "중년 시민 여 1", "중년 상인 여 2", "노년 할아버지", "노년 할머니", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
  "missing-fantasy-crowd1": [
    "마을 평민 남 1", "마을 평민 남 2", "마을 농부 남 3", "마을 나무꾼 남 4", "항구 어부 남 5", "주점 손님 남 6", "도시 직인 남 7", "마을 중년 남 8", "마을 평민 여 1", "마을 평민 여 2", "마을 평민 여 3", "농가 아가씨 여 4", "도시 아낙 여 5", "시녀·하녀 여 6", "항구 아가씨 여 7", "마을 중년 여 8",
  ],
  "missing-fantasy-crowd2": [
    "왕국 경비병 1", "왕국 경비병 2", "왕국 창병 3", "왕국 궁수병 4", "성문 위병 5", "여기사 경비병 6", "경비대장 7", "마을 민병대원 8", "마법학원 남학생 1", "마법학원 남학생 2", "검술학원 남학생 3", "신전 견습생 남 4", "마법학원 여학생 1", "마법학원 여학생 2", "검술학원 여학생 3", "치유학원 여학생 4",
  ],
  "missing-fantasy-crowd3": [
    "연금학원 남학생 5", "별점학원 여학생 5", "마을 소년 1", "마을 소년 2", "마을 소년 3", "마을 소녀 1", "마을 소녀 2", "마을 소녀 3", "촌장 할아버지", "노인 농부", "노인 학자", "마을 할머니 1", "마을 할머니 2", "노파 약초사", "여행자 남", "행상인 여",
  ],
  "missing-theme-crowd1": [
    "조선 평민 남 1", "조선 평민 남 2", "조선 평민 여 1", "조선 평민 여 2", "서당 학동", "조선 선비", "무협 문하생 남 1", "무협 문하생 여 2", "무협 사형 남 3", "무협 사매 여 4", "조선 포졸 1", "조선 포졸 2", "조선 관군 병사", "조선 무관 장수", "객잔 점소이", "보부상 행상",
  ],
  "missing-theme-crowd2": [
    "SF 연구원 남 1", "SF 연구원 여 2", "SF 수석 과학자", "SF 엔지니어", "SF 보안요원 남", "SF 보안요원 여", "SF 함교 오퍼레이터", "SF 메딕", "사이버 시민 남 1", "사이버 시민 여 2", "사이버 해커 남 3", "사이버 라이더 여 4", "사이버 상인 남 5", "사이버 배달원 여 6", "사이버 기업원 남 7", "사이버 스트리트 키드",
  ],
  "missing-fantasy-realms1": [
    "용사 견습 소년", "창공 검사 소녀", "대검 중갑 전사", "쌍도끼 광전사", "백마도사 치유소녀", "흑마도사 견습소년", "적마도사 귀공사", "용기사 창병 남", "발키리 창기사 여", "시프 도적 소년", "여도적 트레저헌터", "궁수 레인저 남", "사냥꾼 여궁수", "격투가 무투소녀", "권성 무도가 청년", "성기사 팔라딘 남",
  ],
  "missing-fantasy-realms2": [
    "암흑기사 마검여전사", "닌자 시노비 남", "쿠노이치 여닌자", "사무라이 검사 남", "무희 댄서 여", "청마도사 마물술사", "시간마도사 크로노메이지", "기공사 거너 남", "연금 약사 여모험가", "하이엘프 왕자", "하이엘프 공주", "다크엘프 여검사", "다크엘프 마도사 남", "드워프 왕전사", "드워프 여전사", "드워프 대장장이 노인",
  ],
  "missing-fantasy-realms3": [
    "고양이수인 여마법사", "고양이수인 소년 상인", "여우수인 무녀", "여우수인 검사 남", "늑대수인 전사 여", "토끼수인 정찰소녀", "곰수인 용병 대장", "용인족 여마도사", "용인족 성기사 남", "천사족 날개 성녀", "타천사 흑익 검사", "마족 여귀족", "마족 장군 남", "숲의 요정 페어리", "불의 정령술사 아이", "물의 운디네 무녀",
  ],
  "missing-fantasy-realms4": [
    "호빗 하플링 모험가", "오크 용병 전사", "제국 황제", "제국 여황제", "제국 흑기사 장군", "제국 여장군", "제국 참모 군사", "제국 정예병", "왕국 기사단장", "영주 공작 남", "영애 귀족 소녀", "귀족 도련님 소년", "궁정 마법사 남", "교황 성하 노인", "이단심문관 남", "성전사 전투수녀",
  ],
  "missing-fantasy-realms5": [
    "마왕군 사천왕 화염", "마왕군 사천왕 빙결", "마왕군 사천왕 암흑", "마왕군 사천왕 질풍", "암흑 교단 광신도", "흑마녀 보스", "산적 두목", "산적 부하 도적", "해적 부선장 여", "해적 선원", "배신자 암살 간부", "무기점 주인", "마법상점 노파", "여관 주인 아저씨", "주점 바텐더 남", "도구점 소녀 점원",
  ],
  "missing-fantasy-realms6": [
    "대장장이 제자 청년", "마구간 마부", "은행원 금고지기", "점쟁이 집시 여인", "유랑 서커스 단장", "사막 술탄 왕자", "사막 무희 공주", "사막 도적단원", "북방 바이킹 전사", "북방 여전사 방패처녀", "동방 음양사", "동방 무녀 소녀", "마도공학 교수 노인", "성당 수녀원장", "투기장 진행자", "항구 선장 노인",
  ],
  "missing-fantasy-realms7": [
    "약초 채집가 할머니", "마법학교 여교수", "모험가 길드 신입 남", "모험가 길드 신입 여", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸", "빈 칸",
  ],
};

const SHEETS = [
  sheet("assets/easyrpg/faceset/Actor1.png", "easyrpg-faceset-actor1", "easyrpg"),
  sheet("assets/easyrpg/faceset/Actor2.png", "easyrpg-faceset-actor2", "easyrpg"),
  sheet("assets/easyrpg/faceset/Monster.png", "easyrpg-faceset-monster", "easyrpg"),
  sheet("assets/easyrpg/faceset/People1.png", "easyrpg-faceset-people1", "easyrpg"),
  sheet("assets/easyrpg/faceset/People2.png", "easyrpg-faceset-people2", "easyrpg"),
  ...SHARED_SETS.map(set => sheet(`assets/shared/faceset/${set.stem}.png`, `shared-${set.stem}`, "shared")),
  // 2026-09-28: 원본 얼굴 시트에 없는 걷기 그림(People2·4·5·Actor3·Monster3·Scarloxy)의 짝 얼굴. AI 생성 → 48px 4x4 시트.
  // 저작 목록에 올린다(생성 시리즈 hero-XX 와 달리 "missing" 은 공용 대응표의 정식 짝이다). 원본은 assets/generated/faceset/source/.
  sheet("assets/generated/faceset/missing-people.png", "generated-faceset-missing-people", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy.png", "generated-faceset-missing-scarloxy", "missing"),
  sheet("assets/generated/faceset/missing-monster.png", "generated-faceset-missing-monster", "missing"),
  // 2026-11-28: 기본 파티 로스터 잔여 누락 43명(인간 9·몬스터 26·탈것 8)의 48px 4x4 짝 얼굴.
  sheet("assets/generated/faceset/missing-party-people.png", "generated-faceset-missing-party-people", "missing"),
  sheet("assets/generated/faceset/missing-party-monster1.png", "generated-faceset-missing-party-monster1", "missing"),
  sheet("assets/generated/faceset/missing-party-monster2.png", "generated-faceset-missing-party-monster2", "missing"),
  sheet("assets/generated/faceset/missing-party-vehicles.png", "generated-faceset-missing-party-vehicles", "missing"),
  // 2026-11-29: FantasyPeople 1~2 짝 얼굴 (48x48, 24색 도트화 — 흉상·전신 초상과 1:1 쌍).
  sheet("assets/generated/faceset/missing-fantasy-people1.png", "generated-faceset-missing-fantasy-people1", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people2.png", "generated-faceset-missing-fantasy-people2", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people3.png", "generated-faceset-missing-fantasy-people3", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people4.png", "generated-faceset-missing-fantasy-people4", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people5.png", "generated-faceset-missing-fantasy-people5", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people6.png", "generated-faceset-missing-fantasy-people6", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people7.png", "generated-faceset-missing-fantasy-people7", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people8.png", "generated-faceset-missing-fantasy-people8", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people9.png", "generated-faceset-missing-fantasy-people9", "missing"),
  // 2026-11-29: ScarloxyPeople 15~18 짝 얼굴 (1:1 48x48 무왜곡 클로즈업, #82b9e4 배경 — 5표정 64px 흉상과 1:1 쌍).
  sheet("assets/generated/faceset/missing-scarloxy-people1.png", "generated-faceset-missing-scarloxy-people1", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy-people2.png", "generated-faceset-missing-scarloxy-people2", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people10.png", "generated-faceset-missing-fantasy-people10", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people11.png", "generated-faceset-missing-fantasy-people11", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people12.png", "generated-faceset-missing-fantasy-people12", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-people13.png", "generated-faceset-missing-fantasy-people13", "missing"),
  sheet("assets/generated/faceset/missing-heroes1.png", "generated-faceset-missing-heroes1", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy-people3.png", "generated-faceset-missing-scarloxy-people3", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy-people4.png", "generated-faceset-missing-scarloxy-people4", "missing"),
  sheet("assets/generated/faceset/missing-wizarding1.png", "generated-faceset-missing-wizarding1", "missing"),
  sheet("assets/generated/faceset/missing-wizarding2.png", "generated-faceset-missing-wizarding2", "missing"),
  sheet("assets/generated/faceset/missing-wizarding3.png", "generated-faceset-missing-wizarding3", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy-people5.png", "generated-faceset-missing-scarloxy-people5", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy-people6.png", "generated-faceset-missing-scarloxy-people6", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy-people7.png", "generated-faceset-missing-scarloxy-people7", "missing"),
  sheet("assets/generated/faceset/missing-scarloxy-people8.png", "generated-faceset-missing-scarloxy-people8", "missing"),
  sheet("assets/generated/faceset/missing-undead1.png", "generated-faceset-missing-undead1", "missing"),
  sheet("assets/generated/faceset/missing-undead-boss1.png", "generated-faceset-missing-undead-boss1", "missing"),
  sheet("assets/generated/faceset/missing-modern-school1.png", "generated-faceset-missing-modern-school1", "missing"),
  sheet("assets/generated/faceset/missing-modern-school2.png", "generated-faceset-missing-modern-school2", "missing"),
  sheet("assets/generated/faceset/missing-modern-city1.png", "generated-faceset-missing-modern-city1", "missing"),
  sheet("assets/generated/faceset/missing-modern-city2.png", "generated-faceset-missing-modern-city2", "missing"),
  sheet("assets/generated/faceset/missing-modern-city3.png", "generated-faceset-missing-modern-city3", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-crowd1.png", "generated-faceset-missing-fantasy-crowd1", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-crowd2.png", "generated-faceset-missing-fantasy-crowd2", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-crowd3.png", "generated-faceset-missing-fantasy-crowd3", "missing"),
  sheet("assets/generated/faceset/missing-theme-crowd1.png", "generated-faceset-missing-theme-crowd1", "missing"),
  sheet("assets/generated/faceset/missing-theme-crowd2.png", "generated-faceset-missing-theme-crowd2", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-realms1.png", "generated-faceset-missing-fantasy-realms1", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-realms2.png", "generated-faceset-missing-fantasy-realms2", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-realms3.png", "generated-faceset-missing-fantasy-realms3", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-realms4.png", "generated-faceset-missing-fantasy-realms4", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-realms5.png", "generated-faceset-missing-fantasy-realms5", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-realms6.png", "generated-faceset-missing-fantasy-realms6", "missing"),
  sheet("assets/generated/faceset/missing-fantasy-realms7.png", "generated-faceset-missing-fantasy-realms7", "missing"),
];

function sheet(sheetPath, sheetResourceId, origin) {
  const stem = path.posix.basename(sheetPath, ".png");
  const dirPath = path.posix.join(path.posix.dirname(sheetPath), stem);
  return { sheetPath, sheetResourceId, origin, stem, dirPath };
}

function faceEntries(sheetSpec) {
  const entries = [];
  for (let index = 0; index < FACE_COUNT; index += 1) {
    const cell = String(index).padStart(2, "0");
    entries.push({
      id: `${sheetSpec.sheetResourceId}-${cell}`,
      name: faceName(sheetSpec, index),
      path: `${sheetSpec.dirPath}/${cell}.png`,
      sheetResourceId: sheetSpec.sheetResourceId,
      sheetIndex: index,
    });
  }
  return entries;
}

// EasyRPG 시트에서 온 얼굴만 " · EasyRPG" 출처를 붙인다. 생성 에셋은 우리가 만든 그림이다.
function faceName(sheetSpec, index) {
  if (sheetSpec.origin === "shared") return `${SHARED_SETS.find(set => set.stem === sheetSpec.stem).name} · ${String(index + 1).padStart(2, "0")} ${SHARED_EXPRESSION_NAMES[index]}`;
  if (sheetSpec.origin === "missing") return `${MISSING_FACE_NAMES[sheetSpec.stem]?.[index] ?? `${sheetSpec.stem} 얼굴 ${index + 1}`} · 생성`;
  const label = `${sheetSpec.stem} 얼굴 ${index + 1}`;
  return sheetSpec.origin === "easyrpg" ? `${label} · EasyRPG` : label;
}

function faceRect(index) {
  return {
    x: (index % COLUMNS) * FACE_SIZE,
    y: Math.floor(index / COLUMNS) * FACE_SIZE,
  };
}

async function readSheet(sheetSpec) {
  const absolute = path.join(ROOT_DIR, "public", sheetSpec.sheetPath);
  if (!existsSync(absolute)) throw new Error(`시트 파일이 없습니다: public/${sheetSpec.sheetPath}`);
  const image = await Jimp.read(absolute);
  const { width, height } = image.bitmap;
  if (width !== COLUMNS * FACE_SIZE || height !== ROWS * FACE_SIZE) {
    throw new Error(
      `public/${sheetSpec.sheetPath} 크기가 ${COLUMNS * FACE_SIZE}x${ROWS * FACE_SIZE} 가 아닙니다: ${width}x${height}`
    );
  }
  return image;
}

function cropFace(sheetImage, index) {
  const { x, y } = faceRect(index);
  return typeof sheetImage.writeAsync === "function"
    ? sheetImage.clone().crop(x, y, FACE_SIZE, FACE_SIZE)
    : sheetImage.clone().crop({ x, y, w: FACE_SIZE, h: FACE_SIZE });
}

async function sliceSheet(sheetSpec) {
  const sheetImage = await readSheet(sheetSpec);
  await mkdir(path.join(ROOT_DIR, "public", sheetSpec.dirPath), { recursive: true });
  let written = 0;
  let unchanged = 0;
  for (const entry of faceEntries(sheetSpec)) {
    const face = cropFace(sheetImage, entry.sheetIndex);
    const absolute = path.join(ROOT_DIR, "public", entry.path);
    // 멱등성: 이미 같은 픽셀이면 다시 쓰지 않는다(PNG 인코더 출력이 바이트 단위로
    // 같다는 보장에 의존하지 않는다).
    if (await facePixelsMatch(absolute, face)) {
      unchanged += 1;
      continue;
    }
    if (typeof face.writeAsync === "function") await face.writeAsync(absolute);
    else await face.write(absolute);
    written += 1;
  }
  console.log(`[slice] ${sheetSpec.stem}: ${written} written, ${unchanged} unchanged -> public/${sheetSpec.dirPath}/`);
  return { written, unchanged };
}

async function facePixelsMatch(absolute, face) {
  if (!existsSync(absolute)) return false;
  const existing = await Jimp.read(absolute);
  if (existing.bitmap.width !== FACE_SIZE || existing.bitmap.height !== FACE_SIZE) return false;
  return Buffer.compare(Buffer.from(existing.bitmap.data), Buffer.from(face.bitmap.data)) === 0;
}

async function verifySheet(sheetSpec) {
  const sheetImage = await readSheet(sheetSpec);
  const problems = [];
  for (const entry of faceEntries(sheetSpec)) {
    const absolute = path.join(ROOT_DIR, "public", entry.path);
    if (!existsSync(absolute)) {
      problems.push(`${entry.path}: 파일 없음`);
      continue;
    }
    const face = await Jimp.read(absolute);
    if (face.bitmap.width !== FACE_SIZE || face.bitmap.height !== FACE_SIZE) {
      problems.push(`${entry.path}: ${face.bitmap.width}x${face.bitmap.height} (${FACE_SIZE}x${FACE_SIZE} 이어야 함)`);
      continue;
    }
    const expected = cropFace(sheetImage, entry.sheetIndex);
    if (Buffer.compare(Buffer.from(face.bitmap.data), Buffer.from(expected.bitmap.data)) !== 0) {
      problems.push(`${entry.path}: 원본 crop 과 픽셀이 다름`);
    }
  }
  const ok = problems.length === 0;
  console.log(
    `[verify] ${sheetSpec.stem}: ${FACE_COUNT - problems.length}/${FACE_COUNT} faces ${FACE_SIZE}x${FACE_SIZE} pixel-identical -> ${ok ? "OK" : `FAIL (${problems.length})`}`
  );
  for (const problem of problems) console.error(`  - ${problem}`);
  return ok;
}

function generatedSource(entries) {
  const generatedSheetIds = new Set(SHEETS.filter((sheetSpec) => sheetSpec.origin === "generated").map((sheetSpec) => sheetSpec.sheetResourceId));
  // 생성 짝 시트의 빈 칸도 저작 목록에서 뺀다(파란 배경뿐인 칸을 조수가 얼굴로 고르지 않게).
  const isBlankMissingCell = (entry) => {
    const spec = SHEETS.find((sheetSpec) => sheetSpec.sheetResourceId === entry.sheetResourceId);
    return spec?.origin === "missing" && MISSING_FACE_NAMES[spec.stem]?.[entry.sheetIndex] === "빈 칸";
  };
  const generatedFaceIds = entries.filter((entry) => generatedSheetIds.has(entry.sheetResourceId) || isBlankMissingCell(entry)).map((entry) => entry.id);
  const rows = entries
    .map(
      (entry) =>
        `  { id: ${json(entry.id)}, name: ${json(entry.name)}, path: ${json(entry.path)}, sheetResourceId: ${json(entry.sheetResourceId)}, sheetIndex: ${entry.sheetIndex} },`
    )
    .join("\n");
  const sheetIds = SHEETS.map((sheetSpec) => `  ${json(sheetSpec.sheetResourceId)},`).join("\n");
  const generatedIds = generatedFaceIds.map((id) => `  ${json(id)},`).join("\n");
  return `// Generated by ${SCRIPT_NAME}. Do not edit by hand.
// 얼굴 한 칸 = 파일 한 장. 시트를 물리 분할한 결과물 목록이다.
// 다시 만들기: node ${SCRIPT_NAME}   검사: node ${SCRIPT_NAME} --verify

export type FacesetFaceAsset = {
  readonly id: string;
  readonly name: string;
  /** public/ 아래 경로. 런타임 URL 은 \`/\${path}\` 다(EASYRPG_RTP_ASSETS 와 같은 규약). */
  readonly path: string;
  /** 이 얼굴이 잘려 나온 레거시 시트의 리소스 id. */
  readonly sheetResourceId: string;
  /** 레거시 시트에서의 칸 번호(0..${FACE_COUNT - 1}). 마이그레이션 대조용으로만 남긴다. */
  readonly sheetIndex: number;
};

export const FACE_CELL_COUNT = ${FACE_COUNT};

/** 분할 전 시트 리소스 id. 저장된 프로젝트가 이 id 를 들고 있어 등록 자체는 유지한다. */
export const LEGACY_FACESET_SHEET_IDS: readonly string[] = [
${sheetIds}
];

export const FACESET_FACE_ASSETS: readonly FacesetFaceAsset[] = [
${rows}
];

/** 생성 시리즈(hero-XX-face) 낱장 얼굴 id. 저장본 해석·검증을 위해 FACESET_FACE_ASSETS 등록은
 *  유지하지만, 저작 목록(리소스 관리자·얼굴 피커·AI 카탈로그)에는 올리지 않는다. */
export const GENERATED_FACESET_FACE_IDS: ReadonlySet<string> = new Set([
${generatedIds}
]);

/** 저작 목록에 보이는 낱장 얼굴 — 생성 시리즈를 뺀 목록이다. */
export const AUTHORABLE_FACESET_FACE_ASSETS: readonly FacesetFaceAsset[] =
  FACESET_FACE_ASSETS.filter((face) => !GENERATED_FACESET_FACE_IDS.has(face.id));

const FACE_ID_BY_SHEET_CELL = new Map<string, string>(
  FACESET_FACE_ASSETS.map((face) => [\`\${face.sheetResourceId}#\${face.sheetIndex}\`, face.id])
);

/**
 * 레거시 (시트 id, 칸 번호) 쌍을 낱장 얼굴 id 로 바꾼다. 모든 입력에 대해 정의된 함수다 — 절대 던지지 않는다.
 * - 시트 id 가 아니면(이미 낱장 id 이거나 남의 리소스면) 입력을 그대로 돌려준다.
 * - 칸 번호가 undefined·NaN·무한이면 0 (RM2K 계보의 "생략은 0칸" 계약).
 * - 범위를 벗어나면 0..${FACE_COUNT - 1} 로 가둔다.
 */
export function faceIdForSheetCell(sheetResourceId: string, legacySheetCell: number | undefined): string {
  const cell = clampFaceCell(legacySheetCell);
  return FACE_ID_BY_SHEET_CELL.get(\`\${sheetResourceId}#\${cell}\`) ?? sheetResourceId;
}

function clampFaceCell(legacySheetCell: number | undefined): number {
  if (legacySheetCell === undefined || !Number.isFinite(legacySheetCell)) return 0;
  return Math.max(0, Math.min(FACE_CELL_COUNT - 1, Math.trunc(legacySheetCell)));
}
`;
}

function json(value) {
  return JSON.stringify(value);
}

async function writeGeneratedSource(entries) {
  const source = generatedSource(entries);
  const current = existsSync(GENERATED_TS_PATH) ? await readFile(GENERATED_TS_PATH, "utf8") : null;
  if (current === source) {
    console.log("[slice] src/assets/facesetFaceAssets.ts unchanged");
    return;
  }
  await writeFile(GENERATED_TS_PATH, source, "utf8");
  console.log(`[slice] src/assets/facesetFaceAssets.ts written (${entries.length} faces)`);
}

async function verifyGeneratedSource(entries) {
  const source = generatedSource(entries);
  const current = existsSync(GENERATED_TS_PATH) ? await readFile(GENERATED_TS_PATH, "utf8") : null;
  const ok = current === source;
  console.log(`[verify] src/assets/facesetFaceAssets.ts: ${ok ? "up to date" : "STALE — run node " + SCRIPT_NAME}`);
  return ok;
}

async function main() {
  const verifyOnly = process.argv.slice(2).includes("--verify");
  const entries = SHEETS.flatMap((sheetSpec) => faceEntries(sheetSpec));
  if (verifyOnly) {
    let ok = true;
    for (const sheetSpec of SHEETS) ok = (await verifySheet(sheetSpec)) && ok;
    ok = (await verifyGeneratedSource(entries)) && ok;
    console.log(`[verify] ${entries.length} faces across ${SHEETS.length} sheets: ${ok ? "OK" : "FAIL"}`);
    process.exit(ok ? 0 : 1);
  }
  for (const sheetSpec of SHEETS) await sliceSheet(sheetSpec);
  await writeGeneratedSource(entries);
  console.log(`[slice] ${entries.length} faces across ${SHEETS.length} sheets`);
}

main().catch((error) => {
  console.error(`[slice] ${error instanceof Error ? error.message : String(error)}`);
  process.exit(1);
});
