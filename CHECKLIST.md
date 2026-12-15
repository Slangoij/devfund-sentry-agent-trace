# 사용자가 제출하기 전에 할 일 (마감 2026-12-27 23:59 PST = 한국시간 12-28 16:59)
1. [x] Sentry 무료 계정과 프로젝트(Python)를 만들고 DSN을 `~/.sentry-dsn`에 저장했습니다.
2. [x] DeepSeek API 키(`DEEPSEEK_API_KEY`)와 Anthropic 호환 주소(`https://api.deepseek.com/anthropic`)로 실제 실행을 마쳤습니다.
3. [x] `PYTHONPATH=src .venv/bin/python -m scout_trace.demo --model deepseek --out artifacts/real-demo-summary.json` 실행 완료 (`naive` `028e0f8011b942afa17674ff6fa3cdd1`, `fixed` `a670e106e0f442f8bc91ddf9d0e44623`).
4. [ ] 브라우저에서 Sentry의 AI Agents 대시보드, 추적 폭포 화면, Models 화면, Conversations에서 naive와 fixed를 확인하고 캡처합니다.
5. [ ] 시연 영상(화면 녹화) 또는 접속 가능한 링크를 준비합니다.
6. [ ] `SUBMISSION_EN.md`에 남은 `<<...>>`(영상 링크, 스크린샷, 실제 확인한 Sentry 화면 설명)를 채웁니다. 실측 수치(4,198 → 1,218토큰 등)는 이미 반영되어 있습니다.
7. [ ] 게시글은 영어로, 태그에 `sentrychallenge` 를 넣어 DEV 계정으로 게시합니다(한국어 글은 상금 대상이 아닙니다).
8. [ ] 응모는 1인 1건입니다. 이미 다른 Sentry 챌린지 글이 있으면 첫 글만 인정됩니다.
9. [ ] 입상 시 지급 절차: 확인서 서명, 세금 서류(W-9 언급, 한국 거주자 서류는 원문에 없음)를 7영업일 안에 내야 합니다.
10. [ ] 개발 시작일이 응모 기간(12-09 이후) 안이어야 합니다. 이 저장소의 첫 커밋 날짜가 12-13 입니다. 기존 허브 코드는 들어 있지 않습니다.
11. [ ] 제출 전 공식 규정을 확인합니다. 제출물의 소유권은 유지하지만 주최 측에 영구적이고 취소 불가능한 홍보 이용권을 부여하며, 법으로 금지된 경우를 제외하고 성명·사진 등의 홍보 이용에도 동의합니다. 입상 시 확인서와 세금 정보 제출을 요구받을 수 있습니다.

화면 구성과 촬영 순서, 결과값을 옮기는 방법은 `DEMO_SHOTLIST.md`에 있습니다. 실제 모델과 Sentry 전송은 현재 미검증입니다. 실측 결과가 초안의 가정과 다르면 결과에 맞게 문장을 바꾸거나 삭제합니다.

공식 공고: https://dev.to/challenges/sentry-2026-12-02
공통 규정: https://dev.to/page/official-hackathon-rules
