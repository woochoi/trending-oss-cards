---
name: card-news-writing
description: 승인된 plan.md 로 다크+오렌지 스타일(1080×1350, Pretendard) 카드 HTML 과 인스타 캡션을 쓸 때(W04) 사용한다. 레포 선정을 바꾸거나 PNG 렌더만 할 때는 쓰지 않는다.
---

# card-news-writing

이 스킬은 `오픈소스 트렌딩 데일리 카드뉴스` 하네스의 일부다. 목표: 매일 GitHub 트렌딩(별 증가량) 레포 중 내 작업과 겹치고 안전 판정을 통과한 Top 3~5개를 골라 다크+오렌지 스타일 인스타그램 카드뉴스 1세트(HTML 6~8장 + PNG + 캡션)를 만든다

## 왜 이렇게 하나
이 하네스에서 완료는 결정적 검사와 독립 리뷰로만 판정된다. 아래 절차는 그 판정을 통과하는 가장 짧은 길이다.

## 절차
1. python3 scripts/work_gate.py start W04 (이미 active 면 그대로)
2. runs/{cycle}/plan.md · inputs/design/README.md · inputs/design/styles/card.css 를 읽는다. 숫자는 runs/{cycle}/radar/candidates.json 에서만 옮긴다
3. episodes/{cycle}_oss-trending/ 을 만들고, inputs/design/README.md 의 '예시 카드 → 틀' 표대로 예시 HTML 을 Read 로 읽어 구조를 그대로 두고 내용만 바꿔 Write 로 새 파일을 쓴다 (백지 제작 금지)
   - 파일명: `NN-slug.html` (01부터 빈틈없이, slug 는 소문자·숫자·하이픈. 예: 01-cover, 02-hook, 03-repo-ecc, 07-summary, 08-cta). 6~8장
   - CSS·로고 경로: `../../inputs/design/styles/card.css`, `../../inputs/design/logo.svg`
   - 헤더 라벨: `오픈소스 트렌딩 데일리` · 오른쪽 해시태그: `#{YYYY.MM.DD} GitHub Trending`
4. 레포 카드 1장 = 레포 1개. 반드시 들어갈 것:
   - `owner/repo` 전체 이름(카드에 글자 그대로) · 한 줄 소개(무엇인지)
   - 별 증가량: `+1일 +1,234 · +7일 +5,678` 처럼 candidates.json 의 gain_1d / gain_7d 값 그대로. 값이 null 이면 숫자 없이 `+1일 기록 쌓는 중`, 둘 다 null 이면 `+1일·+7일 기록 쌓는 중` (정리 카드도 `+7일 기록 쌓는 중`. 총 별 수는 '★ 12.3k' 처럼 '+' 없이)
   - 겹치는 내 작업(overlap) · 적합도(agent_fit) · SkillSpector 판정(scan_rec)
   - 판정이 `보류` 인 레포는 `주의` 배지와 이유 한 줄 (예: '주의 · 권한형 신호(SSRF) — 기능상 필요한지 확인')
   - 하단 배너: '써도 되나?'에 대한 한 줄 결론
   - 순위·기간 표현은 plan.md 의 실제 순위 그대로: '상위 3개'처럼 전체 1~3위로 읽히는 말 대신 `주간 별 증가량 2·7·8위`, 주간·월간이 섞이면 '이번 주' 대신 `지금 뜨는`·`주간·월간` 으로 쓴다
4-1. 줄바꿈 (261214 사람 수정 반영 — 줄이 바뀌는 칸은 렌더 PNG 로 직접 확인):
   - 모든 카드 `<style>` 맨 앞에 `body { word-break: keep-all; overflow-wrap: break-word; }` 를 넣는다 (한국어 단어 중간 끊김 방지. 레포 이름의 `word-break: break-all` 은 그대로 둔다. 공통 card.css 에 같은 규칙이 들어가면 생략 가능)
   - '겹치는 내 작업' 칸: 범주마다 `<span style="white-space:nowrap">타 에이전트 CLI</span>` 로 묶고, 구분자는 쉼표(`, `). 줄 끝에 가운뎃점이 남지 않게 한다
   - 설명 줄의 제품명(`Claude Code` 등)도 nowrap span 으로 묶는다. 줄이 바뀔 수 있는 나열은 `·` 대신 쉼표로 쓴다 (예: `CLI, MCP 서버, Claude Code 플러그인`)
   - content.md 원고도 카드와 같은 글자로 쓴다 (영문 뒤 조사는 붙여 쓰기: `Claude Code로`, `macOS의`)
4-2. 마무리 카드(CTA): 예시 틀의 팔로우·구독 버튼(`follow-btn`)은 옮기지 않는다 — 제목·부제·하단 배너만 (artifacts/lessons.md)
4-3. 최근 소개 레포 (261216 사람 결정 — 같은 레포 연속 게시 금지, topic-selection 3~6):
   - plan.md '## 카드 구성'에 `다시 뜨는 레포:` 줄이 있으면 정리 카드(07) 아래쪽에 한 줄로 그대로 옮긴다. 예: `다시 뜨는 레포: stablyai/orca (12/15 소개) · morluto/rea (12/15 소개)`
   - **이 줄에는 +1일·+7일 숫자나 순위를 쓰지 않는다.** 카드 숫자 검사(check_stage cards)는 선정 레포의 숫자만 허용해서, 다른 레포 숫자는 FAIL 이 된다. 숫자가 필요하면 캡션에만 candidates.json 값 그대로 쓴다
   - 선정 표의 한 줄 이유가 `다시 소개(마지막 YYMMDD)` 로 시작하는 레포는 그 레포 카드 eyebrow 옆에 '다시 소개' 배지를 달고, 지난번과 다른 각도(새 릴리스·증가 추세·이슈 변화)를 한 줄 넣는다
5. content.md 에 '## 카드' (카드별 원고), '## 캡션' (인스타 본문 + 해시태그 10개 이내), '## 출처' (선정 레포마다 `https://github.com/owner/repo` · `runs/{cycle}/radar/candidates.json`) 를 쓴다
6. python3 tools/check_stage.py cards 로 숫자·차단 레포·구조를 먼저 확인하고 고친다
7. python3 tools/trace.py W04 write "<카드 n장, 레포 …>" --why "카드 작성" 후 python3 scripts/check_deliverable.py W04

## 출력 형식
episodes/{cycle}_oss-trending/NN-slug.html 6~8개 + content.md

## 하지 않는 것
- 기준 파일 수정: inputs/, rubric.md, work_items.json, harness.json, rules/, docs/PRD.md, tools/oss_radar.py
- 여러 작업 항목을 한꺼번에 진행
- 검증 없이 완료 주장

(경로 메모: 이 파일은 `.claude/skills/card-news-writing/SKILL.md`)
