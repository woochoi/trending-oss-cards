# 261215 오픈소스 트렌딩 카드뉴스 원고

## 카드

### 01 표지 (01-cover.html)
- 배지: GITHUB 트렌딩 · 2026.12.15
- 제목: 오늘의 오픈소스 트렌딩 4선
- 부제: 하루 별 증가량 기준 4개. 내 작업(Claude Code, MCP, 멀티 에이전트)과 겹치는 레포만 골랐습니다
- 범주: Claude Code 확장 · MCP 서버 · 멀티 에이전트 · 컨텍스트·메모리

### 02 훅 (02-hook.html)
- 제목: 안전 판정을 통과한 후보 중 오늘 별이 가장 많이 늘어난 4개
- 1. 하루 별 증가량 순서 — orca +2,281, rea +888, context-mode +884, ECC +409
- 2. 하루 증가량만 비교 — +7일 기록은 아직 쌓는 중
- 3. 판정과 주의점까지 함께 — 편입 후보 3개, 관찰 1개(주의)
- 하단 배너: 별이 많이 늘어난 순서 × 내 작업과 겹치는 것만

### 03 stablyai/orca (03-repo-orca.html) — 관찰, 주의 배지
- 무엇인지: Claude Code, Codex를 병렬 작업공간에서 조율하는 멀티 에이전트 IDE입니다.
- 왜 지금 뜨는지: +1일 +2,281 · +7일 쌓는 중. 오늘 하루 별이 2,281개 늘어 오늘 고른 4개 중 증가량이 가장 큽니다.
- 써도 되는지: 관찰 · 주의. 주의 · 이슈 위험 높음 — 열린 bug 라벨 1078개, 워크트리 삭제 시 git status 기록이 깨진다는 이슈(데이터 손실 가능)가 있습니다.
- 겹치는 내 작업: Claude Code 확장, 멀티 에이전트, 타 에이전트 CLI, 개발 생산성
- 적합도: 적합 · 이슈 위험: 높음(열린 bug 라벨 1078개) · SkillSpector: SAFE 0, 탐지 범주 없음
- 하단 배너: 써도 되나? 바로 도입은 이르다 — 작은 작업에서 먼저 써 보기

### 04 morluto/rea (04-repo-rea.html) — 편입 후보
- 무엇인지: 코딩 에이전트가 앱과 바이너리를 분석하게 하는 MCP 연동 도구입니다.
- 왜 지금 뜨는지: +1일 +888 · +7일 쌓는 중. 오늘 하루 별이 888개 늘었습니다.
- 써도 되는지: 편입 후보. 적합도가 '부분'이라 내 작업과 일부만 겹칩니다. 열린 bug 라벨 31개가 있고 이슈 위험은 중간입니다.
- 겹치는 내 작업: Claude Code 확장, MCP 서버, 백엔드 스택
- 적합도: 부분 · 이슈 위험: 중간(열린 bug 라벨 31개) · SkillSpector: SAFE 0, 탐지 범주 없음
- 하단 배너: 써도 되나? 앱 분석이 필요할 때만 — 일부만 겹침

### 05 mksglu/context-mode (05-repo-context-mode.html) — 편입 후보
- 무엇인지: 도구 출력을 SQLite 색인에 두어 에이전트의 컨텍스트 사용량을 줄이는 로컬 MCP 플러그인입니다.
- 왜 지금 뜨는지: +1일 +884 · +7일 쌓는 중. 오늘 하루 별이 884개 늘었습니다.
- 써도 되는지: 편입 후보. 열린 bug 라벨 17개, README 보안 문구가 코드보다 과장됐다는 이슈, 스캔 탐지 MCP Rug Pull×1이 있습니다. 라이선스는 noassertion(README 배지 ELv2)입니다.
- 겹치는 내 작업: Claude Code 확장, MCP 서버, 컨텍스트·메모리, 타 에이전트 CLI
- 적합도: 적합 · 이슈 위험: 중간(열린 bug 라벨 17개) · SkillSpector: SAFE 7, MCP Rug Pull×1
- 하단 배너: 써도 되나? 써 볼 만함 — 라이선스와 보안 이슈는 먼저 확인

### 06 affaan-m/ECC (06-repo-ecc.html) — 편입 후보
- 무엇인지: Claude Code, Codex, Cursor용 스킬, 훅, 메모리, 보안을 묶은 에이전트 하네스입니다.
- 왜 지금 뜨는지: +1일 +409 · +7일 쌓는 중. 오늘 하루 별이 409개 늘었습니다.
- 써도 되는지: 편입 후보. 열린 bug 라벨 18개가 있고 최근 이슈에 훅, 워크플로 관련 열린 버그가 있습니다. 스캔 탐지는 Agent Snooping×1입니다.
- 겹치는 내 작업: Claude Code 확장, MCP 서버, 타 에이전트 CLI
- 적합도: 적합 · 이슈 위험: 중간(열린 bug 라벨 18개) · SkillSpector: SAFE 8, Agent Snooping×1
- 하단 배너: 써도 되나? 써 볼 만함 — 훅은 하나씩 켜 보며 확인

### 07 정리 (07-summary.html)
- 머리말: SUMMARY · +7일 기록 쌓는 중
- 제목: 오늘의 4개 한눈에 비교
- stablyai/orca — 관찰 · 주의 — +1일 +2,281 · 이슈 위험 높음, 열린 bug 라벨 1078개
- morluto/rea — 편입 후보 — +1일 +888 · 적합도 부분, 일부만 겹침
- mksglu/context-mode — 편입 후보 — +1일 +884 · 라이선스와 보안 문구 이슈 확인
- affaan-m/ECC — 편입 후보 — +1일 +409 · 훅, 워크플로 관련 열린 버그 확인
- 하단 배너: 이슈 위험이 높은 orca는 작은 작업에서 먼저 써 보세요

### 08 CTA (08-cta.html)
- 제목: 저장해 두고, 내 환경에 맞는 레포부터 읽어 보세요
- 부제: 설치 전에 스캔 결과와 이슈를 직접 확인하세요
- 하단 배너: 오픈소스 트렌딩 데일리 · 매일 업데이트

## 캡션

오늘의 오픈소스 트렌딩 4선 (2026.12.15)

안전 판정을 통과한 후보 중 오늘 별이 가장 많이 늘어난 4개를 골랐습니다. 모두 Claude Code, MCP, 멀티 에이전트 작업과 겹치는 레포입니다.

1. stablyai/orca (+1일 +2,281) — Claude Code, Codex를 병렬 작업공간에서 조율하는 멀티 에이전트 IDE. 이슈 위험이 높아 관찰(주의)로 둡니다.
2. morluto/rea (+1일 +888) — 코딩 에이전트가 앱과 바이너리를 분석하게 하는 MCP 연동 도구. 내 작업과는 일부만 겹칩니다.
3. mksglu/context-mode (+1일 +884) — 도구 출력을 SQLite 색인에 두어 컨텍스트 사용량을 줄이는 로컬 MCP 플러그인. 라이선스는 noassertion(README 배지 ELv2)입니다.
4. affaan-m/ECC (+1일 +409) — 스킬, 훅, 메모리, 보안을 묶은 에이전트 하네스. 훅, 워크플로 관련 열린 버그를 확인하세요.

+7일 기록은 아직 쌓는 중이라 하루 증가량만 비교했습니다.
설치 전에 스캔 결과와 이슈를 직접 확인하세요.

#오픈소스 #GitHub트렌딩 #ClaudeCode #MCP #AI에이전트 #멀티에이전트 #개발생산성 #오픈소스트렌딩

## 출처

- https://github.com/stablyai/orca
- https://github.com/morluto/rea
- https://github.com/mksglu/context-mode
- https://github.com/affaan-m/ECC
- 별 증가량·판정·스캔·적합도·이슈 위험: `runs/261215/radar/candidates.json` (evaluated_at 2026-12-15, date 2026-12-15). 주의점 문장 근거: `runs/261215/radar/agent_review.json`

### 숫자별 출처 위치 (candidates.json 필드)
| 레포 | +1일 (gain_1d) | +7일 (gain_7d) | 판정 (decision) | 적합도 (agent_fit) | 이슈 위험 (agent_issue_risk) | 스캔 (scan_rec · scan_score · scan_top) | 열린 bug 라벨 (agent_note) | 기타 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stablyai/orca | 2281 | null → 쌓는 중 | 관찰 | 적합 | 높음 | SAFE · 0 · 빈 값(탐지 범주 없음) | 1078 | 워크트리 삭제 시 git status 이슈: agent_review.json note (데이터 손실로 이어질 수 있음) |
| morluto/rea | 888 | null → 쌓는 중 | 편입 후보 | 부분 | 중간 | SAFE · 0 · 빈 값(탐지 범주 없음) | 31 | - |
| mksglu/context-mode | 884 | null → 쌓는 중 | 편입 후보 | 적합 | 중간 | SAFE · 7 · MCP Rug Pull×1 | 17 | license: noassertion, README 보안 문구 과장 이슈: agent_note |
| affaan-m/ECC | 409 | null → 쌓는 중 | 편입 후보 | 적합 | 중간 | SAFE · 8 · Agent Snooping×1 | 18 | 훅·워크플로 관련 열린 버그: agent_note |

- 겹치는 내 작업: 각 레포의 `overlap` 필드 그대로 (plan.md 선정 표와 같음)
- 'README 배지 ELv2'는 runs/261215/plan.md 카드 구성 5번과 W04 계약의 표기를 따른 것이다 (candidates.json의 license 값은 noassertion)
