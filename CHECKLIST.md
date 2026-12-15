# 사용자가 제출하기 전에 할 일 (마감 2026-12-27 23:59 PST = 한국시간 12-28 16:59)
1. [x] Sentry 무료 계정과 프로젝트(Python)를 만들고 DSN을 `~/.sentry-dsn`에 저장했습니다.
2. [x] DeepSeek API 키(`DEEPSEEK_API_KEY`)와 Anthropic 호환 주소(`https://api.deepseek.com/anthropic`)로 실제 실행을 마쳤습니다.
3. [x] `PYTHONPATH=src .venv/bin/python -m scout_trace.demo --model deepseek --out artifacts/real-demo-summary.json` 재실행 완료 (`auto_enabling_integrations=False` 적용, `naive` `3b08ced53b8b4f7092f1e761d613e79e`, `fixed` `c9af43ef54dc4305bb7b2fb34e88b481`).
4. [x] 브라우저에서 Sentry의 `Explore -> Traces` 폭포수 화면에서 `naive`(16스팬·이슈 1건)와 `fixed`(13스팬·이슈 0건)를 중복 없이 확인하고 캡처했습니다.
5. [x] 1080p 시연 영상(`artifacts/demo-video.mp4`, 34초)과 정리된 폭포수 캡처 2장(`docs/images/sentry-naive-waterfall.png`, `docs/images/sentry-fixed-waterfall.png`)을 제작·검증했습니다.
6. [x] 공개 저장소(`https://github.com/Slangoij/devfund-sentry-agent-trace`)를 생성·푸시하고 `SUBMISSION_EN.md`의 시연 영상·저장소·폭포수 이미지 링크를 모두 채웠습니다.
7. [ ] `SUBMISSION_EN.md`의 영문 본문을 https://dev.to/new 에 붙여 넣고 태그 `devchallenge, sentrychallenge`로 DEV 계정에 게시합니다(한국어 글은 상금 대상이 아닙니다).
8. [ ] 응모는 1인 1건입니다. 이미 다른 Sentry 챌린지 글이 있으면 첫 글만 인정됩니다.
9. [ ] 입상 시 지급 절차: 확인서 서명, 세금 서류(W-9 언급, 한국 거주자 서류는 원문에 없음)를 7영업일 안에 내야 합니다.
10. [ ] 개발 시작일이 응모 기간(12-09 이후) 안이어야 합니다. 이 저장소의 첫 커밋 날짜가 12-13 입니다. 기존 허브 코드는 들어 있지 않습니다.
11. [ ] 제출 전 공식 규정을 확인합니다. 제출물의 소유권은 유지하지만 주최 측에 영구적이고 취소 불가능한 홍보 이용권을 부여하며, 법으로 금지된 경우를 제외하고 성명·사진 등의 홍보 이용에도 동의합니다. 입상 시 확인서와 세금 정보 제출을 요구받을 수 있습니다.

화면 구성과 촬영 순서, 결과값을 옮기는 방법은 `DEMO_SHOTLIST.md`에 있습니다. 공개 저장소 푸시와 제출 본문 링크 채우기까지 완료되었으며, 남은 작업은 DEV 최종 게시뿐입니다.

공식 공고: https://dev.to/challenges/sentry-2026-12-02
공통 규정: https://dev.to/page/official-hackathon-rules
