# 디자인 원본 (카드뉴스 디자인 — 읽기 전용)

- 크기: 1080×1350 (4:5). 다크 배경 + 오렌지 액센트(`--accent`), 폰트 Pretendard Variable(jsDelivr CDN).
- 공통 스타일: `styles/card.css` — 토큰(`--accent`, `--bad-*`, `--good-*`, `--info-*`, `--cyan-*`)과 컴포넌트
  (`.card`, `.card-header`, `.page-number`, `.card-body`, `.eyebrow`, `.title-xl`, `.accent`, `.box-bad/.box-good`, `.num-card`, `.bottom-banner`).
- 로고: `logo.svg`.
- 모든 카드의 구조: ① 상단 헤더(로고 + 라벨 | 해시태그) ② 우상단 페이지 번호 ③ 본문 ④ 하단 오렌지 반투명 배너(요약 한 줄).

## 예시 카드 → 오늘 카드에 쓸 틀
| 오늘 카드 | 복사할 예시 |
| --- | --- |
| 01 표지 | `episodes/260416_opus-4-7/01-cover.html` |
| 02 훅 (오늘 숫자 요약) | `episodes/260416_opus-4-7/02-hook.html` 또는 `07-benchmark.html` |
| 레포 카드 (1장 = 레포 1개) | `episodes/260416_opus-4-7/03-tip-01-prompt.html` · `05-tip-03-token.html` (비교 박스·수치 카드) |
| 정리 (한눈에 표) | `episodes/260415_session-management/07-decision.html` |
| CTA | `episodes/260416_opus-4-7/08-cta.html` |

## 오늘 에피소드에서 경로 바꾸기
예시는 `../../styles/card.css`, `../../logo.svg` 를 쓴다. 오늘 카드는 `episodes/{YYMMDD}_oss-trending/` 에 있으므로
`../../inputs/design/styles/card.css`, `../../inputs/design/logo.svg` 로 바꾼다.
