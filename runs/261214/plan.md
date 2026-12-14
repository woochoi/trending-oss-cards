# 261214 카드뉴스 기획 (W03, 라운드 2)

선정 근거: candidates.json 의 decision 이 편입 후보·관찰인 풀을 rules/discover.md 대로 기간별 별 증가량으로 줄 세웠다. +1일은 풀 전체가 null 이라 +7일 값이 있는 5개(sleepytoken 1261, awesome-chatgpt-trading 1006, geminidock 720, prompt-and-agent-engineering 541, Plumb 488)를 먼저 봤고, 그다음 +30일 값이 큰 순(fast-anything 7503, opengame 6859, mobile-agent-testers 4469, KuroCat 3357)을 봤다. 별 총량·stars_per_day 는 줄 세우는 데 쓰지 않았다. 증가량이 null 인 칸은 `쌓는 중`으로 표기한다.

단어만 겹침·주의 확인 결과:
- 51bodila/awesome-chatgpt-trading: 주제가 ai-trading·algorithmic-trading 이다. 겹침 범주(멀티 에이전트·타 에이전트 CLI)가 'agent' 단어 수준이라 건너뛴다.
- Exploit-Garbage/Plumb: 제로데이 취약점 연구 시스템이다. 겹침 범주가 멀티 에이전트·타 에이전트 CLI 뿐이고 내 작업과 직접 닿는 근거가 약해 건너뛴다.
- 선정한 sleepytoken·prompt-and-agent-engineering 은 scan_rec 가 `해당 없음`이라 스캔 결과가 없다. 안전 판정이 아니므로 주의점으로 적는다.
- 선정한 sleepytoken·geminidock·prompt-and-agent-engineering 은 에이전트 검토(agent_fit)가 미검토다.
- 보류는 풀이 충분해 고르지 않았다.

## 선정

| 레포 | 판정 | +1일 | +7일 | 관련도 | 겹치는 내 작업 | 한 줄 이유 |
| --- | --- | --- | --- | --- | --- | --- |
| erkamyaman/sleepytoken | 관찰 | 쌓는 중 | 1261 | 92 | Claude Code 확장, 타 에이전트 CLI | 남는 AI 토큰으로 자는 동안 노트 속 아이디어를 프로젝트로 만드는 도구로, 주간 2위(+7일 1261)이나 스캔 결과가 없고 에이전트 검토도 아직 없다. |
| hejingzhouai/geminidock | 관찰 | 쌓는 중 | 720 | 100 | Claude Code 확장, MCP 서버, 타 에이전트 CLI | macOS 의 Gemini.app 을 MCP·CLI 서브에이전트로 만들어 Claude Code 등에서 부르게 하며, 주간 7위(+7일 720)이고 스캔 결과는 SAFE 이나 에이전트 검토는 아직 없다. |
| O2eg/prompt-and-agent-engineering | 관찰 | 쌓는 중 | 541 | 83 | Claude Code 확장, 개발 생산성 | 프롬프트 작성부터 코딩 에이전트에 스펙·지침·코드 리뷰를 주는 방법까지 다룬 실무 가이드로, 주간 8위(+7일 541)이나 스캔 결과가 없고 에이전트 검토도 아직 없다. |
| EL4CTEO/fast-anything | 편입 후보 | 쌓는 중 | 쌓는 중 | 100 | Claude Code 확장, MCP 서버, 타 에이전트 CLI | 느린 명령을 프로파일링하고 비공개 사본에서 개선을 검증하는 CLI·MCP·Claude Code 플러그인으로, 월간 3위이며 스캔 SAFE·에이전트 적합 판정이나, 사칭 도메인이 악성코드를 배포한다는 경고 이슈가 있어 공식 GitHub·공식 npm 패키지 출처로만 설치해야 한다. |

## 카드 구성

총 8장 (표지 1 · 훅 1 · 레포 4 · 정리 1 · CTA 1). 카드 본문에 쓸 숫자는 위 선정 표에 있는 값(+7일 증가량, 관련도, 주간·월간 순위)만 쓰고, 표에 없는 숫자는 새로 만들지 않는다. 트렌딩 순위는 표의 한 줄 이유에 적힌 것만 인용한다.

1. 01 표지: 주간·월간 별 증가량 기준 오픈소스 Top 4, Claude Code 로 일하는 사람 기준으로 골랐다는 한 줄.
2. 02 훅: 에이전트 도구가 쏟아지는데 내 작업과 겹치는 것만 추렸다. 주간 별 증가량 상위 3개와 월간 상위 1개를 본다. 아직 검토 전인 것은 관찰로 따로 표시한다.
3. 03 erkamyaman/sleepytoken: 무엇인지는 남는 AI 토큰으로 노트 속 아이디어를 프로젝트로 만드는 도구. 왜 지금 뜨는지는 주간 2위, +7일 1261 이라는 증가량. 써도 되는지는 관찰 단계이고 스캔 결과가 없으며 에이전트 검토 전이라 설치 전 확인이 필요하다는 주의점.
4. 04 hejingzhouai/geminidock: 무엇인지는 Gemini.app 을 MCP·CLI 서브에이전트로 쓰게 하는 도구. 왜 지금 뜨는지는 주간 7위, +7일 720. 써도 되는지는 스캔 SAFE 이나 에이전트 검토 전이라 관찰로 소개한다.
5. 05 O2eg/prompt-and-agent-engineering: 무엇인지는 프롬프트·코딩 에이전트 활용 실무 가이드. 왜 지금 뜨는지는 주간 8위, +7일 541. 써도 되는지는 읽는 자료 성격이지만 스캔 결과가 없고 에이전트 검토 전이라 관찰로 안내한다.
6. 06 EL4CTEO/fast-anything: 무엇인지는 느린 명령을 프로파일링하고 개선을 검증하는 CLI·MCP·Claude Code 플러그인. 왜 지금 뜨는지는 월간 3위라는 순위(+7일은 쌓는 중). 써도 되는지는 편입 후보, 스캔 SAFE, 에이전트 적합. 주의점: 사칭 도메인이 악성코드를 배포한다는 경고 이슈가 있으니 공식 GitHub·공식 npm 패키지 출처로만 설치한다(사칭 도메인 주소는 카드에 적지 않는다).
7. 07 정리: 관찰 3개와 편입 후보 1개를 한 표로 비교하고, 판정·관련도·+7일 값만 나란히 보여 준다. 검토 전인 레포는 도입 전 확인할 것을 한 줄로 묶는다.
8. 08 CTA: 내 작업과 겹치는 레포부터 저장해 두고, 다음 트렌딩도 같은 기준으로 골라 올린다는 팔로우·저장 안내.
