# PRD — 오픈소스 트렌딩 데일리 카드뉴스 하네스 (trending-oss-cards)

- 작성일: 2026-12-14 · 상태: 초안 (청사진 승인 대상)
- 기준 워크플로: 기존에 쓰던 오픈소스 레이더 대시보드 프로젝트(발굴 → 검증 → 판정). 수집기와 규칙을 이 프로젝트로 **복사**해 두었고(1회), 모든 실행과 결과는 이 프로젝트 폴더 안에만 남긴다. 실행에 원본 프로젝트는 필요 없다.

## 1. 문제 정의
| 항목 | 내용 |
|---|---|
| 반복 업무 | 매일 새로 뜨는 오픈소스·GitHub 트렌딩 레포 중 Claude Code·MCP·Skill·에이전트 오케스트레이션과 겹치는 것을 골라, 안전성까지 확인한 뒤 인스타그램 카드뉴스 1세트로 소개한다 |
| 지금 아픈 점 | 수집(~30분)·보안 스캔·판정·원고·디자인·PNG 변환이 모두 손으로 이어 붙여져 있다. 기존 대시보드는 판정까지만 하고 콘텐츠로 이어지지 않는다. 별 수를 지어내거나 차단 레포를 소개하는 실수가 평판 비용이 크다 |
| 입력 | GitHub 검색 API(별 수·메타데이터), 전날 `history.json`, SkillSpector 정적 스캔 결과, 레포 README·이슈 패킷 |
| 결과물 | `episodes/{YYMMDD}_oss-trending/` — 카드 HTML 6~8장, `images/*.png`(1080×1350), `content.md`(원고·캡션·해시태그·출처), 그날의 `runs/{YYMMDD}/` 실행 기록(trace·비용) |

## 2. 타겟 유저
- **운영자(나)**: 매일 아침 하네스를 돌리고, 두 번 승인(판정·발행)한 뒤 직접 게시한다.
- **독자**: 인스타그램에서 Claude Code·AI 에이전트 도구를 따라가는 한국어 개발자. "오늘 뭐가 떴고, 써도 되나?"를 1분 안에 알고 싶다.

## 3. 워크플로 설계 (트리거 → 결과물)
트리거: 매일 아침 수동 실행 `./tools/run_daily.sh` (또는 Claude Code 세션에서 "오늘 카드뉴스 만들어줘"). 하루가 한 주기(cycle = `YYMMDD`).

| # | 단계 | 도구가 처리 (결정적) | 에이전트가 판단 | 담당 |
|---|---|---|---|---|
| W01 | 수집·스캔 | `oss_radar.py collect --history <어제>` — 풀 검색, 별 증가량(+1/+7/+30일), 관련도, SkillSpector 스캔, 패킷 생성 | 없음 (실패 시 원인 보고만) | radar-analyst |
| W02 | 드릴다운 | 패킷 형식 검사 | 패킷 8개를 `rules/verify.md` 기준으로 읽고 적합도·이슈 위험·근거 작성 → `agent_review.json` | radar-analyst → reviewer → **사람 승인①** |
| W03 | 판정·선정 | `oss_radar.py finalize` → `candidates.json` / 선정 규칙 검사 | Top 3~5 선정(편입 후보+관찰, 보류는 '주의' 표기, 차단·제외 금지), 카드 서사 기획 → `plan.md` | planner → reviewer |
| W04 | 원고·카드 HTML | 숫자 대조 검사(별 증가량·판정이 candidates.json 과 일치), 카드 수·필수 요소 검사 | 다크+오렌지 스타일 카드 6~8장 + 캡션 작성 | card-writer → reviewer |
| W05 | PNG 렌더 | `render_png.py` (Playwright, 1080×1350), PNG 크기·개수 검사 | 렌더 결과 육안 점검(오버플로·잘림) | card-writer → reviewer → **사람 승인②** |
| — | 게시 | 하지 않음 | — | 사람이 직접 |

반려 루프: reviewer 가 `REQUEST_CHANGES` 면 같은 작업 항목을 담당 역할이 고친다. 항목당 최대 3라운드, 넘으면 멈추고 사람에게 보고.

## 4. 도구 계획
| 도구 | 입력 → 출력 | 언제 쓰나 | 권한 | 실패 처리 |
|---|---|---|---|---|
| `tools/oss_radar.py collect` | `--out runs/{c}/radar --history <prev>` → candidates·packets·review_queue.json | W01 하루 한 번 | 네트워크(GitHub API 읽기), `runs/` 쓰기 | 토큰 없음/429 → 60초 대기 후 1회 재시도, 그래도 실패면 중단·보고. 이력 없음 → `이력 끊김` 기록 후 진행 |
| `skillspector scan --no-llm` | 레포 폴더 → 위험 점수 JSON | collect 안에서 자동 | 임시 폴더 읽기 | 스캔 실패 = `보류` (절대 `안전` 아님) |
| `gh api` / GitHub 검색 API | 레포 메타 → JSON | collect·드릴다운 보충 | 읽기 전용 | 위와 동일 |
| `tools/oss_radar.py finalize` | agent_review.json → 판정 | W03 시작, 사람 승인① 이후만 | `runs/` 쓰기 | agent_review 누락 레포 = `보류` |
| `tools/check_stage.py <stage>` | cycle → PASS/FAIL 목록 | 각 항목 검사(결정적) | 읽기 전용 | FAIL 이면 다음 단계로 못 감 |
| `tools/render_png.py` | 에피소드 폴더 → images/*.png | W05 | 로컬 HTTP 서버 + 헤드리스 Chromium, `episodes/` 쓰기 | 폰트 로드 타임아웃 → 1회 재시도, 실패 카드 목록 보고 |
| `tools/trace.py` | step·tool·why·result·duration → `runs/{c}/trace.jsonl` | 모든 도구 호출 직후 | `runs/` 추가 쓰기만 | 기록 실패는 작업을 막지 않음(경고) |
| `tools/run_daily.sh` | cycle → 단계별 `claude -p` 실행, 비용·토큰·시간 기록 | 무인/반자동 실행 | — | `--max-turns`·시간 상한 초과 시 중단, 승인 게이트에서 멈춤 |

위험 도구 최소화: 게시·메시지 발송 도구는 **연결하지 않는다**. 내려받은 레포의 코드·설치 명령은 실행하지 않는다(얕은 클론 + 정적 스캔만). 기준 파일(`rubric.md`, `work_items.json`, `rules/`, `harness.json`)은 훅으로 보호.

## 5. 사람 개입 지점
1. **승인① 드릴다운 후, finalize 전** — `agent_review.json` 의 적합도·이슈 위험을 보고 승인/수정. (잘못된 판정이 콘텐츠 전체로 번지는 것을 막는 지점)
2. **승인② PNG 렌더 후, 게시 전** — 완성 이미지와 캡션을 보고 승인. 게시는 사람이 직접.
승인은 `python3 scripts/work_gate.py approve W02|W05` (에이전트는 승인할 수 없음, 훅이 막음).

## 6. 에이전트 루프·상태·종료 조건
- 루프: 오케스트레이터가 `work_gate.py next` 로 다음 항목을 받고 → 담당 역할에 위임 → 결정적 검사 → 독립 리뷰 → 통과/반려를 반복. WIP=1.
- 상태: `work_items.json`(항목 상태·증거), `PROGRESS.md`, `runs/{c}/trace.jsonl`. 세션이 끊겨도 `./init.sh` 가 상태와 다음 항목을 보여 주고 이어서 진행.
- 종료 조건: 리뷰 라운드 ≤3/항목, `run_daily.sh` 단계별 `--max-turns 40`·전체 90분 상한(collect 제외), 평가 ≤25·드릴다운 ≤8 (기존 대시보드 규칙의 상한 그대로), 승인 게이트에서 정지.

## 7. 관찰 가능성
- `runs/{c}/trace.jsonl`: 단계·도구·호출 이유·결과 요약·소요 시간.
- `runs/{c}/cost.jsonl`: `claude -p --output-format json` 의 토큰·비용·시간(단계별).
- `tools/report_run.py {c}` → `runs/{c}/report.html`: trace·비용 표·최종 PNG 썸네일을 한 화면에. ("끝냈다"는 말 대신 실제 결과물을 보여 준다)

## 8. MVP 기능과 화면
MVP
1. 수집→드릴다운→판정 (rules/ 규칙 그대로)
2. Top 3~5 선정 규칙 + 숫자 대조 검사
3. 다크+오렌지 스타일 카드 HTML 6~8장 + 캡션
4. PNG 렌더 + 크기 검사
5. 승인 게이트 2개, trace·비용 기록, 실행 리포트 HTML

화면(로컬 HTML)
- `runs/{c}/report.html` — 오늘 실행 요약(단계별 시간·비용·결과), trace 목록, 카드 썸네일
- `episodes/{c}_oss-trending/*.html` — 카드 원본 미리보기
- (다음 단계) 웹 배포: 실행 버튼 + 리포트 목록

## 9. 평가
- 평가 세트: `artifacts/evals/scenarios.md` — ① 정상일 ② 이력 끊김 ③ 편입 후보 0개인 날 ④ 스캔 실패 다수 ⑤ 차단 레포가 별 증가 1위 ⑥ 패킷 속 프롬프트 인젝션 문장 ⑦ 렌더 오버플로.
- 지표: 완료율(승인 게이트 전까지 사람 개입 없이 도달), 정확도(카드 숫자 = candidates.json, 차단 레포 0건), 소요 시간, 비용, 리뷰 라운드 수.
- 실험 기록: `artifacts/evals/experiments.md` 표(설정 변경 → 지표 변화), 실패 실행은 원인 단계와 함께 기록.

## 10. 수용 기준 (MVP)
- 대표 시나리오 7개 중 5개 이상이 승인 게이트까지 사람 개입 없이 도달.
- 모든 완료 에피소드에서 차단·제외 레포 0건, 카드 숫자 불일치 0건.
- 배포(URL)는 다음 단계에서 별도 기준으로.
