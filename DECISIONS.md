# DECISIONS

## ADR-001: 하네스 두께와 실행 방식
- 맥락: 매일 GitHub 트렌딩(별 증가량) 레포 중 내 작업과 겹치고 안전 판정을 통과한 Top 3~5개를 골라 다크+오렌지 스타일 인스타그램 카드뉴스 1세트(HTML 6~8장 + PNG + 캡션)를 만든다 (도메인: 문서·보고서)
- 결정: 두께 `thick`, 역할 4개(planner, radar-analyst, card-writer, reviewer), 서브에이전트 위임 + 결정적 검사 + 독립 리뷰
- 근거: 적합성 판정 go — 매일 같은 형식, 별 증가량·스캔 결과라는 외부 정답 신호가 있고, 단계가 5개로 길며 공개 콘텐츠라 평판 비용이 커서 thick
- 버린 대안: 단일 에이전트(자기 검토만) — 만든 쪽이 판정하면 완료 주장과 실제가 벌어진다
- 재검토 조건: 리뷰가 10회 연속 지적 0건이거나, 반려 사유가 같은 종류로 반복될 때

## ADR-002: 기준 파일 보호
- 결정: inputs/, rubric.md, work_items.json, harness.json, rules/, docs/PRD.md, tools/oss_radar.py 는 훅으로 에이전트 편집을 막고, 사람만 바꾼다 (HARNESS_ALLOW_PROTECTED_EDIT=1).
- 이유: 기준을 바꿔 통과하는 지름길을 닫기 위해

## ADR-003: 기존 대시보드 프로젝트의 수집기 복사(독립 실행)
- 맥락: 사용자: 처음부터 모든 과정이 이 프로젝트 안에서 진행
- 결정: 기존에 쓰던 대시보드 프로젝트의 oss_radar.py 와 rules/discover·verify·dashboard.md 를 tools/·rules/ 로 1회 복사, 결과는 runs/{cycle}/radar/. 이후 실행에 원본 프로젝트는 필요 없다
- 버린 대안: 원본 프로젝트의 결과 폴더를 읽기 전용으로 연결 / 원본 루틴을 그 자리에서 실행
- 재검토 조건: 원본 규칙이 바뀌어도 자동 반영되지 않는다 — 필요할 때만 사람이 rules/·tools/oss_radar.py 를 직접 갱신

## ADR-004: 두께 thick + 사람 승인 2곳
- 맥락: 공개 콘텐츠라 차단 레포 소개·숫자 오류의 평판 비용이 큼
- 결정: W02(판정 후) · W05(게시 전) 사람 승인
- 버린 대안: 게시 전 1곳만
- 재검토 조건: 2주 운영 후 W02 판정 수정이 0건이면 승인① 제거 검토

## ADR-005: PNG 렌더는 python playwright (.venv)
- 맥락: playwright-cli 없음, 사용자 선택
- 결정: python3 -m venv .venv && .venv/bin/pip install playwright && .venv/bin/playwright install chromium (사람이 실행)
- 버린 대안: npx playwright / Chrome 헤드리스
- 재검토 조건: 렌더가 불안정하면

## ADR-006: 주기 라벨 YYMMDD
- 맥락: 260421 에피소드 폴더 규칙(YYMMDD_slug)과 맞춤
- 결정: cycle = YYMMDD, 매일 python3 scripts/work_gate.py cycle <YYMMDD>
- 버린 대안: YYYY-MM-DD
- 재검토 조건: -

## ADR-007: 웹 배포는 다음 단계
- 맥락: 사용자: 하네스+PRD+평가 먼저
- 결정: 이번에는 로컬 report.html 까지
- 버린 대안: 웹앱 동시 구축
- 재검토 조건: 평가 수용 기준 통과 후

## 2026-12-14 — 생성 후 보정과 검토 반영
- 맥락: 생성기 템플릿은 '작성' 단계를 편집 가능한 첫 역할(radar-analyst) 하나에 모두 맡긴다. 독립 검토에서 검사 우회(정리 카드의 지어낸 숫자, 대소문자 다른 차단 레포, 기간 라벨 무시)와 승인 우회(finalize --force), 훅 우회(work_gate 문자열 포함 명령, 따옴표로 감싼 approve)·오탐(읽기 명령 차단)이 확인됐다.
- 결정: 오케스트레이터에 작업별 담당 표와 W02 병렬 드릴다운(reset-parts → 병렬 radar-analyst → merge-review)을 넣는다. check_stage 는 모든 카드의 '+숫자'를 기간 라벨별로 candidates.json 과 대조하고, 레포 이름은 대소문자를 무시한다. finalize 에는 우회 옵션이 없다. 훅은 실제 쓰기 대상만 보고, 인라인 코드는 보호 경로를 언급하면 막으며, approve·cycle·collect --force 는 에이전트가 실행할 수 없다. 리뷰 판정은 첫 줄만 본다.
- 대안: 생성기 템플릿 자체 수정 (팩토리 스킬 범위라 이번엔 하네스 쪽에서만 고침)
- 재검토: install_protected.sh 실행 후 scripts/hooks/·tools/check_stage.py 등이 보호 목록에 들어갔는지, 실제 첫 실행(S1)에서 오탐이 없는지

## 2026-12-14 — PROGRESS 신선도 검사에서 도구 자동 기록 제외
- 맥락: 첫 실행(261214) 중 백그라운드 수집이 runs/*/radar/packets 를 계속 써서, Stop 훅(clean_state)이 매 답변마다 'PROGRESS.md 가 오래됨'으로 막았다. run_daily 가 claude -p 뒤에 쓰는 cost.jsonl 도 같은 문제를 낸다.
- 결정: scripts/clean_state.py 의 newest() 가 도구 자동 기록(runs/*/radar/*.json·packets/·trace.jsonl·cost.jsonl·agent_logs/·render.json)을 건너뛴다. 에이전트 산출물(agent_review.json, review_parts/, plan.md, report.html, episodes/)은 계속 비교한다. (사람 승인 후 적용)
- 재검토: 새 도구가 runs/ 에 자동 기록을 추가하면 AUTO_PATTERNS 에 넣는다

## 2026-12-14 — 무인 실행(claude -p) 허용 명령을 run_daily 에서 명시
- 맥락: 첫 실행에서 W02 merge-review 가 `… 2>&1 | tail -20` 형태라 거부되어 진전 없음 상한(3회)으로 멈췄다. 복합 명령은 각 부분이 모두 허용돼야 하는데 tail·echo 가 없었다. `$?` 같은 변수가 든 명령은 허용 목록과 무관하게 거부된다.
- 결정: tools/run_daily.py 가 claude -p 에 `--allowedTools` 로 하네스 도구 명령과 읽기 전용 꼬리 명령(tail·head·echo·cat·wc·grep·ls·sort)을 넘긴다. 프롬프트와 오케스트레이터 스킬에 '`$?` 쓰지 말 것'을 넣는다. settings.json(보호)은 건드리지 않았고, deny·protect_paths 훅이 위험 명령을 계속 막는다. (사람 승인 후 적용, claude -p 실제 호출로 파이프 허용·`$?` 거부 확인)
- 재검토: 대화형 세션에서도 같은 승인 요청이 잦으면 사람이 settings.json allow 에 같은 항목을 넣는다

## 2026-12-16 — 최근 7일 소개 레포는 레포 카드에서 제외
- 맥락: 261216 카드 4장(orca·rea·context-mode·ECC)이 261215 와 같았다. 선정 기준이 '편입 후보·관찰 중 +1일 순'뿐이라 트렌딩 상위가 며칠 유지되면 같은 레포가 숫자만 바뀌어 매일 다시 뽑힌다.
- 결정 (사람 승인): W03 선정 전에 tools/recent_featured.py 로 지난 7일 plan.md '## 선정' 레포를 뽑아 레포 카드 후보에서 뺀다. 오늘도 상위인 레포는 정리 카드에 '다시 뜨는 레포: owner/repo (MM/DD 소개)' 한 줄로만 알리고, 이 줄에는 숫자를 쓰지 않는다(check_stage cards 는 선정 레포 숫자만 허용 — 숫자는 캡션에만). 새 후보가 3개 미만이면 ① 최근 소개 레포를 '다시 소개' 표시로 다시 넣고 ② 편입 후보·관찰이 전체 3개 미만일 때만 보류(주의)로 보충한다(check_stage plan 의 보류 규칙과 충돌하지 않는 순서). plan.md 에 '## 제외한 상위 레포' 표를 남긴다.
- 버린 대안: 그대로 두기(독자에게 새 정보 없음) · 매일 완전 제외(흐름을 놓침) · 증가율(전일 대비) 정렬(기록 2일치로는 불안정)
- 강제 수준: 스킬 지시 + W03 독립 리뷰. check_stage plan 에서 FAIL 로 막으려면 보호 파일이라 사람이 고친다
- 재검토: 2주 뒤 레포 카드 후보가 3개 미만인 날이 잦으면 기간을 3~5일로 줄인다

## 2026-12-16 — 실행 중 화면: report.html 단계별 갱신 + live.html 실시간 페이지
- 맥락: report.html 은 승인 대기·완료에서 멈출 때만 다시 만들어져서, 사람이 실행 중에 열면 16분 전 상태(W02 승인 시점)에 머물렀다. 페이지에 자동 새로 고침도 없었다. ① 표의 '사람 승인' 칸은 승인 필요 여부, '증거' 칸은 검증 시각·승인자를 섞어 보여 줘 실제 승인 여부로 오해됐다.
- 결정 (사람 승인): ① run_daily 가 에이전트 호출이 끝날 때마다 `report_run.py --progress`(trace 기록 없음)로 다시 만든다 — 단 W05 가 시작된 뒤에는 하지 않는다(report.html 은 W05 산출물이고 work_gate 가 '리뷰 이후 산출물 변경'을 FAIL 로 보므로). ② 진행 중 report.html 은 30초마다 스스로 새로 고친다(스크롤 유지, 3시간 뒤 멈춤). ③ ① 표를 '승인 필요 / 검증 통과 시각 / 사람 승인(시각·승인자·대기·아직)'으로 나눈다. ④ 검사 대상이 아닌 runs/{cycle}/live.html 을 새로 둔다: trace.py 가 한 줄 쓸 때마다, run_daily 가 단계를 시작·끝낼 때, 수집 중 15초마다 갱신. 실행 중이면 10초마다 새로 고침, 멈추면 새로 고침도 멈춤, 20분 넘게 갱신이 없으면 경고.
- 범위 밖: 수집기(radar_step·oss_radar, 보호 파일) 내부 진행률 — 수집 중에는 패킷 수·풀만 보인다. live.html·live_run.json 은 clean_state 자동 기록, .gitignore, build_site·동기화 제외.
- 알려진 문제(기존): approve 가 report_run 을 불러 report.html 이 리뷰보다 새로워지므로, 승인 뒤 `work_gate verify W05` 회귀 확인은 FAIL 로 나온다(상태는 done 유지). 고치려면 보호 파일(work_gate)을 사람이 바꿔야 한다
