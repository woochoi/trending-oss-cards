# 작업 흐름 — 오픈소스 트렌딩 데일리 카드뉴스

## 역할
| 역할 | 맡는 일 | 편집 |
| --- | --- | --- |
| planner | 작업 항목별 실행 계약과 W03 의 Top N 선정·카드 기획을 맡는다 | 가능 |
| radar-analyst | rules/ 의 수집·판정 규칙으로 수집(W01)과 드릴다운(W02)을 수행한다 | 가능 |
| card-writer | plan.md 로 다크+오렌지 스타일 카드 HTML·캡션을 쓰고 PNG 로 렌더한다 (W04·W05) | 가능 |
| reviewer | 산출물을 루브릭·candidates.json·패킷과 대조해 독립 판정한다 | 읽기 전용 |

## 흐름 (항목 하나당)
```
start → [planner] 계약 → [작성 담당] 작성 → precheck(결정적 검사) → [reviewer] 독립 리뷰 → verify → (사람 승인) → done
```

## 작업별 담당 (보정: 생성기 기본값은 모든 작성을 radar-analyst 에게 맡기므로 오케스트레이터에 표를 넣었다)
| ID | 패턴 | 작성 담당 | 결정적 도구 | 사람 승인 |
| --- | --- | --- | --- | --- |
| W01 수집 | 결정적 도구 실행 (계약·리뷰 생략) | radar-analyst | `tools/radar_step.py collect` | - |
| W02 드릴다운 | 병렬 팬아웃(≤4) → 결정적 병합 → 독립 리뷰 | radar-analyst ×N | `radar_step.py merge-review`, `check_stage.py drilldown` | 승인① |
| W03 선정 | 도구 실행 → 계획 → 독립 리뷰 | planner | `radar_step.py finalize`, `check_stage.py plan` | - |
| W04 카드 | 작성–검토 루프 (숫자 대조 검사 먼저) | card-writer | `check_stage.py cards` | - |
| W05 렌더 | 도구 실행 + 육안 검토 | card-writer | `render_png.py`, `report_run.py`, `check_stage.py render` | 승인② |

## 도구 (tools/)
| 도구 | 언제 | 권한 |
| --- | --- | --- |
| `radar_step.py collect|merge-review|finalize|html` | W01·W02·W03 | 네트워크(GitHub 읽기), runs/ 쓰기. finalize 는 W02 승인 후만 |
| `check_stage.py collect|drilldown|plan|cards|render` | 각 항목 검사 (check_deliverable 이 호출) | 읽기 전용 |
| `render_png.py` (.venv) | W05 | 로컬 HTTP + 헤드리스 Chromium, episodes/ 쓰기 |
| `report_run.py` | W05, 수시 (부를 때마다 `build_episode_page.py` 도 같이 실행) | runs/ 쓰기 |
| `build_episode_page.py` | W05 렌더 뒤, 수시 | episodes/{cycle}_oss-trending/index.html 쓰기 — 카드 01~NN 한 페이지 + 게시용 캡션 |
| `trace.py` | 모든 도구 호출 뒤 | runs/{cycle}/trace.jsonl 추가 |
| `live_status.py` | trace 마다(trace.py 가 부름)·run_daily 단계마다 | runs/{cycle}/live.html 쓰기 — 실시간 관찰용, 검사·리뷰 대상 아님 |
| `recent_featured.py` | W03 선정 전 | 읽기 전용 — 지난 7일 runs/*/plan.md '## 선정' 표에서 최근 소개 레포 목록 |
| `run_daily.py` / `run_daily.sh` | 매일 무인 루프 | claude -p, cost.jsonl |
| `check_env.py` | init.sh | 읽기 전용 |


## 산출물 계약
| 파일 | 누가 쓰나 | 누가 읽나 |
| --- | --- | --- |
| artifacts/contracts/{ID}.md | planner | 작성 역할, 리뷰어 |
| 산출물 (work_items.json deliverable) | 작성 역할 | 검사, 리뷰어, 사람 |
| artifacts/checks/{ID}.txt | work_gate.py precheck/verify | 리뷰어, 오케스트레이터 |
| artifacts/reviews/{ID}.md | 오케스트레이터 (리뷰어의 답변을 저장) | work_gate.py verify, 작성 역할 |
| PROGRESS.md | 오케스트레이터 | 다음 세션 |

## 사람 승인 지점
- W02 드릴다운 판정(agent_review.json) 후 finalize 전
- W05 PNG 렌더 후 인스타그램 게시 전
