# DEV 제출 초안의 한국어 대역

내용 확인용입니다. 실제 게시는 영문 초안(`SUBMISSION_EN.md`)으로 합니다. 아래 본문에는 `deepseek-chat` 실제 실행(`artifacts/real-demo-summary.json`) 수치와 공개 저장소·영상·폭포수 이미지 링크가 모두 반영되어 있습니다.

제목: Sentry로 대회 규정 점검 에이전트 디버깅하기

## 무엇을 만들었나

contest-scout는 대회 참가 개발자를 위한 파이썬 에이전트 시제품입니다. 가상의 대회 규정을 바탕으로 한국에서 참가할 수 있는지, 지식재산권은 누구에게 있는지, 마감까지 며칠 남았는지 답합니다. `search_contests`, `fetch_rules`, `check_deadline` 세 도구를 사용하며, 별도 프레임워크 없이 Anthropic 파이썬 SDK(`https://api.deepseek.com/anthropic`)로 `deepseek-chat` 모델과 도구 호출 반복문을 돌립니다. 추적 결과로 변화를 보여 주기 위해 일부러 처음 버전(naive)과 고친 버전(fixed) 두 가지를 만들었습니다.

## 시연

- [34초 1080p 시연 영상 보기 / 다운로드 (MP4)](https://github.com/Slangoij/devfund-sentry-agent-trace/blob/master/artifacts/demo-video.mp4) ([원본 MP4 파일](https://raw.githubusercontent.com/Slangoij/devfund-sentry-agent-trace/master/artifacts/demo-video.mp4)) — `deepseek-chat` 실제 터미널 실행, 개선 전·후 Sentry 폭포수 화면, 전후 비교표를 담았습니다.

## 코드

- [Slangoij/devfund-sentry-agent-trace](https://github.com/Slangoij/devfund-sentry-agent-trace)

## Sentry로 어떻게 추적했나

모델 라이브러리에 묶이지 않도록 Sentry Python SDK 3.1.0으로 직접 계측했습니다. `sentry_sdk.init(traces_sample_rate=1.0, data_collection={"gen_ai": {"inputs": True, "outputs": True}}, auto_enabling_integrations=False)`로 초기화해, 내장 Anthropic 자동 계측이 수동 `gen_ai.chat` 스팬과 겹쳐 중복 기록되는 문제를 막았습니다. 실행마다 독립된 스코프와 고유 추적 ID로 `gen_ai.invoke_agent` 스팬 하나를 열고, 모델 요청마다 입력·출력 토큰과 모델·제공자 정보를 담은 `gen_ai.chat` 하위 스팬을, 도구 실행마다 `gen_ai.execute_tool` 하위 스팬을 기록합니다. 도구 실패 시 스팬 상태를 `error`로 표시하고 `error.type` 기록과 함께 예외를 전송하며, 실행마다 대화 식별자(`demo-naive` / `demo-fixed`)도 설정했습니다. Sentry(`Explore -> Traces`)에서 두 실행의 폭포수 화면을 직접 열어 스팬 수(16개·이슈 1건 vs 13개·이슈 0건), 개별 `gen_ai.chat`의 토큰·프롬프트 상세, `gen_ai.execute_tool`의 입력과 오류 표시를 확인했습니다.

## 추적이 보여 준 것

성능: `deepseek-chat`으로 돌린 처음 버전(`trace_id: 3b08ced53b8b4f7092f1e761d613e79e`)은 총 16개 스팬에 걸쳐 모델 요청 4회, 도구 호출 11회, 총 3,916토큰(입력 3,264 / 출력 652), 소요 시간 3.73초가 걸렸습니다. 요청별 입력 토큰은 188, 238, 2,622, 216으로, `fetch_rules`가 가상 규정 전문을 돌려준 직후 2,622토큰으로 급증했습니다. DeepSeek는 캐시 히트 및 시간대별 단가가 달라 실제 청구 비용은 생략했습니다.

문제: 첫째, `fetch_rules`가 가상 규정 전문을 그대로 돌려줘 세 번째 모델 요청의 입력 토큰이 238에서 2,622로 뛰었습니다. 둘째, 처음 버전의 날짜 파서가 `YYYY-MM-DD` 형식만 지원해 `12/27/2026 11:59 PM PST`와 `Jan 4, 2027`에서 `check_deadline`이 두 번 `ValueError`로 실패했습니다. 추적 폭포수 화면에서 실패한 `check_deadline` 스팬 두 건이 빨간색으로 표시되었고, `deepseek-chat`이 두 날짜를 `2026-12-27`, `2027-01-04`로 바꿔 재호출해 복구하면서 모델 요청 1회와 도구 호출 2회가 추가로 들었습니다.

수정: `fetch_rules`가 질문에 필요한 `KEY` 조항만 돌려주도록 줄이고, `check_deadline`이 규정에 나오는 날짜 형식을 모두 읽도록 고쳤습니다. 수정 후(`trace_id: c9af43ef54dc4305bb7b2fb34e88b481`) 총 13개 스팬에서 도구 오류는 0건, 모델 요청은 3회, 도구 호출은 9회, 총 토큰은 1,299개(입력 767 / 출력 532, 67% 감소, 요청별 입력 토큰 188·245·334), 소요 시간은 2.60초(30% 단축)로 줄었습니다. 네 대회의 마감일을 재시도 없이 첫 시도에 모두 계산했습니다.

## 추적과 화면 캡처

![처음 버전 Sentry 폭포수 화면 (3.73초, 16스팬, 이슈 1건, 빨간 check_deadline 오류 2건과 재시도)](https://raw.githubusercontent.com/Slangoij/devfund-sentry-agent-trace/master/docs/images/sentry-naive-waterfall.png)
*처음 버전(`3b08ced53b8b4f7092f1e761d613e79e`): 3.73초, 16스팬, 이슈 1건 — 빨간 `check_deadline` 오류 2건이 추가 모델 호출과 재시도를 유발했습니다.*

![수정 버전 Sentry 폭포수 화면 (2.60초, 13스팬, 이슈 0건, 모든 check_deadline 첫 시도 성공)](https://raw.githubusercontent.com/Slangoij/devfund-sentry-agent-trace/master/docs/images/sentry-fixed-waterfall.png)
*수정 버전(`c9af43ef54dc4305bb7b2fb34e88b481`): 2.60초, 13스팬, 이슈 0건 — 네 건의 `check_deadline` 호출이 첫 시도에 모두 성공하고 총 토큰이 67% 줄었습니다.*
