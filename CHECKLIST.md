# 사용자가 제출하기 전에 할 일 (마감 2026-12-27 23:59 PST = 한국시간 12-28 16:59)
1. [x] Sentry 무료 계정과 프로젝트(Python)를 만들고 DSN을 `~/.sentry-dsn`에 저장했습니다.
2. [x] DeepSeek API 키(`DEEPSEEK_API_KEY`)와 Anthropic 호환 주소(`https://api.deepseek.com/anthropic`)로 실제 실행을 마쳤습니다.
3. [x] `PYTHONPATH=src .venv/bin/python -m scout_trace.demo --model deepseek --out artifacts/real-demo-summary.json` 재실행 완료 (`auto_enabling_integrations=False` 적용, `naive` `3b08ced53b8b4f7092f1e761d613e79e`, `fixed` `c9af43ef54dc4305bb7b2fb34e88b481`).
4. [x] 브라우저에서 Sentry의 `Explore -> Traces` 폭포수 화면에서 `naive`(16스팬·이슈 1건)와 `fixed`(13스팬·이슈 0건)를 중복 없이 확인하고 캡처했습니다.
5. [x] 1080p 시연 영상(`artifacts/demo-video.mp4`, 34초)과 정리된 폭포수 캡처 2장(`docs/images/sentry-naive-waterfall.png`, `docs/images/sentry-fixed-waterfall.png`)을 제작·검증했습니다.
6. [x] 공개 저장소(`https://github.com/Slangoij/devfund-sentry-agent-trace`)를 생성·푸시하고 `SUBMISSION_EN.md`의 시연 영상·저장소·폭포수 이미지 링크를 모두 채웠습니다.
7. [x] `SUBMISSION_EN.md`의 영문 본문을 DEV 계정에 게시 완료했습니다(2026-12-15T06:40:14Z, 한국시간 15:40, 글 ID `5269078`, 태그 `sentrychallenge, devchallenge`, 주소: https://dev.to/ij_slango_12d7f30422fa0b2/debugging-a-contest-rules-agent-with-sentry-20dp). 본문 내 저장소·시연 영상·폭포수 캡처 링크 모두 HTTP 200 확인(2026-12-17).
8. [x] 1인 1건 규정 충족을 확인했습니다. DEV API(`/api/articles?username=ij_slango_12d7f30422fa0b2`) 조회 결과 해당 계정 공개 글은 위 1건뿐입니다(2026-12-17 확인).
9. [ ] 입상 시 지급 절차(결과 발표 대기): 결과 발표일(`2027-01-07`) 이후 입상하면 DEV 팀이 발표일로부터 최대 10영업일 이내에 DEV 프로필 등록 이메일로 안내 메일을 보냅니다. 첫 안내 메일 수신일로부터 7영업일 이내에 자격 확인서·홍보/면책 동의서 서명과 세금 서류(W-9 등, 한국 거주자 서류는 원문에 명시 없음)를 제출해야 합니다.
10. [x] 개발 시작일 조건(응모 기간 `2026-12-09` 이후) 충족을 확인했습니다. 이 저장소의 첫 커밋은 `48fb565`(`2026-12-13 21:54:46 +0900`)이며 기존 허브 코드는 들어 있지 않습니다.
11. [x] 제출 전 공식 규정 확인·동의 조건은 2026-12-15 DEV 게시 완료(손 대기열 #152 완료 표시)로 완료 처리했습니다. 제출물 소유권은 유지하되 주최 측 홍보 이용권 및 성명·사진 홍보 이용 조건이 적용되며, 입상 시 확인서·세금 정보 제출은 9번 항목으로 대기합니다.

화면 구성과 촬영 순서, 결과값을 옮기는 방법은 `DEMO_SHOTLIST.md`에 있습니다. DEV 최종 게시까지 완료되었으며, 공식 결과 발표일(`2027-01-07`, DEV 공지 글 발표·배지 대체로 당일 지급)과 입상 시 DEV 프로필 이메일 안내(발표 후 최대 10영업일 이내)를 기다리는 단계입니다.

공식 공고: https://dev.to/challenges/sentry-2026-12-02
공통 규정: https://dev.to/page/official-hackathon-rules
