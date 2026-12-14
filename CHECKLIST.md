# 사용자가 제출하기 전에 할 일 (마감 2026-12-27 23:59 PST = 한국시간 12-28 16:59)
1. [ ] Sentry 무료 계정과 프로젝트(Python)를 만들고 DSN을 복사합니다. 무료 Developer 플랜에 Agent Tracing이 포함됩니다.
2. [ ] Anthropic API 키를 준비합니다(없으면 다른 모델 어댑터를 `models.py`에 추가해야 합니다).
3. [ ] 셸에서 `read -rs 'SENTRY_DSN?Sentry DSN: '; export SENTRY_DSN` 및 `read -rs 'ANTHROPIC_API_KEY?Anthropic API key: '; export ANTHROPIC_API_KEY`를 각각 실행하여 입력값이 화면과 명령 이력에 남지 않게 입력합니다(zsh 기준). 그 셸에서 `PYTHONPATH=src .venv/bin/python -m scout_trace.demo --model anthropic`을 실행합니다. 실제 모델 사용료가 발생할 수 있습니다.
4. [ ] Sentry의 AI Agents 대시보드, 추적 폭포 화면, Models 화면, Conversations에서 naive와 fixed를 캡처합니다.
5. [ ] 시연 영상(화면 녹화) 또는 접속 가능한 링크를 준비합니다.
6. [ ] SUBMISSION_EN.md 의 <<...>> 를 실제 값으로 모두 바꿉니다. 시뮬레이터 수치는 쓰지 않습니다.
7. [ ] 게시글은 영어로, 태그에 `sentrychallenge` 를 넣어 DEV 계정으로 게시합니다(한국어 글은 상금 대상이 아닙니다).
8. [ ] 응모는 1인 1건입니다. 이미 다른 Sentry 챌린지 글이 있으면 첫 글만 인정됩니다.
9. [ ] 입상 시 지급 절차: 확인서 서명, 세금 서류(W-9 언급, 한국 거주자 서류는 원문에 없음)를 7영업일 안에 내야 합니다.
10. [ ] 개발 시작일이 응모 기간(12-09 이후) 안이어야 합니다. 이 저장소의 첫 커밋 날짜가 12-13 입니다. 기존 허브 코드는 들어 있지 않습니다.
11. [ ] 제출 전 공식 규정을 확인합니다. 제출물의 소유권은 유지하지만 주최 측에 영구적이고 취소 불가능한 홍보 이용권을 부여하며, 법으로 금지된 경우를 제외하고 성명·사진 등의 홍보 이용에도 동의합니다. 입상 시 확인서와 세금 정보 제출을 요구받을 수 있습니다.

화면 구성과 촬영 순서, 결과값을 옮기는 방법은 `DEMO_SHOTLIST.md`에 있습니다. 실제 모델과 Sentry 전송은 현재 미검증입니다. 실측 결과가 초안의 가정과 다르면 결과에 맞게 문장을 바꾸거나 삭제합니다.

공식 공고: https://dev.to/challenges/sentry-2026-12-02
공통 규정: https://dev.to/page/official-hackathon-rules
