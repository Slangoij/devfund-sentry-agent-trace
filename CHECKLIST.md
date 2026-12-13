# 사용자가 제출하기 전에 할 일 (마감 2026-12-27 23:59 PST = 한국시간 12-28 16:59)
1. [ ] Sentry 무료 계정과 프로젝트(Python)를 만들고 DSN을 복사합니다. 무료 Developer 플랜에 Agent Tracing이 포함됩니다.
2. [ ] Anthropic API 키를 준비합니다(없으면 다른 모델 어댑터를 `models.py`에 추가해야 합니다).
3. [ ] `export SENTRY_DSN=... ANTHROPIC_API_KEY=...` 후 `PYTHONPATH=src .venv/bin/python -m scout_trace.demo --model anthropic` 을 실행합니다.
4. [ ] Sentry의 AI Agents 대시보드, 추적 폭포 화면, Models 화면, Conversations에서 naive와 fixed를 캡처합니다.
5. [ ] 시연 영상(화면 녹화) 또는 접속 가능한 링크를 준비합니다.
6. [ ] SUBMISSION_EN.md 의 <<...>> 를 실제 값으로 모두 바꿉니다. 시뮬레이터 수치는 쓰지 않습니다.
7. [ ] 게시글은 영어로, 태그에 `sentrychallenge` 를 넣어 DEV 계정으로 게시합니다(한국어 글은 상금 대상이 아닙니다).
8. [ ] 응모는 1인 1건입니다. 이미 다른 Sentry 챌린지 글이 있으면 첫 글만 인정됩니다.
9. [ ] 입상 시 지급 절차: 확인서 서명, 세금 서류(W-9 언급, 한국 거주자 서류는 원문에 없음)를 7영업일 안에 내야 합니다.
10. [ ] 개발 시작일이 응모 기간(12-09 이후) 안이어야 합니다. 이 저장소의 첫 커밋 날짜가 12-13 입니다. 기존 허브 코드는 들어 있지 않습니다.
