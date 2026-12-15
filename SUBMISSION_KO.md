# DEV 제출 초안의 한국어 대역

내용 확인용입니다. 실제 게시는 영문 초안(`SUBMISSION_EN.md`)으로 합니다. 아래 본문에는 `deepseek-chat` 실제 실행(`artifacts/real-demo-summary.json`) 수치가 반영되어 있습니다. 남은 꺾쇠 항목(영상 링크, Sentry 화면 캡처, 브라우저에서 확인한 Sentry 화면 설명)만 채운 뒤 게시하십시오.

제목: Sentry로 대회 규정 점검 에이전트 디버깅하기

## 무엇을 만들었나

contest-scout는 대회 참가 개발자를 위한 파이썬 에이전트 시제품입니다. 가상의 대회 규정을 바탕으로 한국에서 참가할 수 있는지, 지식재산권은 누구에게 있는지, 마감까지 며칠 남았는지 답합니다. `search_contests`, `fetch_rules`, `check_deadline` 세 도구를 사용하며, 별도 프레임워크 없이 Anthropic 파이썬 SDK(`https://api.deepseek.com/anthropic`)로 `deepseek-chat` 모델과 도구 호출 반복문을 돌립니다. 추적 결과로 변화를 보여 주기 위해 일부러 처음 버전(naive)과 고친 버전(fixed) 두 가지를 만들었습니다.

## 시연

<<`python -m scout_trace.demo --model deepseek` 실행과 Sentry 추적 화면이 담긴 녹화 영상 링크>>

## 코드

<<공개 저장소 링크. 저장소를 공개하지 않으면 이 절은 삭제>>

## Sentry로 어떻게 추적했나

모델 라이브러리에 묶이지 않도록 Sentry Python SDK 3.1.0으로 직접 계측했습니다. `sentry_sdk.init(traces_sample_rate=1.0, data_collection={"gen_ai": {"inputs": True, "outputs": True}})`로 초기화하고, 실행마다 독립된 스코프와 고유 추적 ID로 `gen_ai.invoke_agent` 스팬 하나를 엽니다. 모델 요청마다 입력·출력 토큰과 모델·제공자 정보를 담은 `gen_ai.chat` 하위 스팬을, 도구 실행마다 `gen_ai.execute_tool` 하위 스팬을 기록합니다. 도구 실패 시 스팬 상태를 `error`로 표시하고 `error.type` 기록과 함께 예외를 전송합니다. 실행마다 대화 식별자(`demo-naive` / `demo-fixed`)도 설정했습니다. <<실제 Sentry 프로젝트에서 눈으로 확인한 화면(AI Agents 개요, 추적 폭포수, Models 등)을 적습니다.>>

## 추적이 보여 준 것

성능: `deepseek-chat`으로 돌린 처음 버전(`trace_id: 028e0f8011b942afa17674ff6fa3cdd1`)은 모델 요청 5회, 도구 호출 11회, 총 4,198토큰(입력 3,463 / 출력 735), 소요 시간 3.86초가 걸렸습니다. 요청별 입력 토큰은 188, 238, 2,597, 207, 233으로, `fetch_rules`가 가상 규정 전문을 돌려준 직후 2,597토큰으로 급증했습니다. DeepSeek는 캐시 히트 및 시간대별 단가가 달라 실제 청구 비용은 생략했습니다.

문제: 첫째, `fetch_rules`가 가상 규정 전문을 그대로 돌려줘 세 번째 모델 요청의 입력 토큰이 238에서 2,597로 뛰었습니다. 둘째, 처음 버전의 날짜 파서가 `YYYY-MM-DD` 형식만 지원해 `12/27/2026 11:59 PM PST`와 `Jan 4, 2027`에서 `check_deadline`이 두 번 `ValueError`로 실패했습니다. 추적 기록을 보면 `deepseek-chat`이 두 날짜를 `2026-12-27`, `2027-01-04`로 직접 바꿔 재호출해 복구했고, 그 과정에서 모델 요청 2회와 도구 호출 2회가 추가로 들었습니다.

수정: `fetch_rules`가 질문에 필요한 `KEY` 조항만 돌려주도록 줄이고, `check_deadline`이 규정에 나오는 날짜 형식을 모두 읽도록 고쳤습니다. 수정 후(`trace_id: a670e106e0f442f8bc91ddf9d0e44623`) 도구 오류는 0건, 모델 요청은 3회, 도구 호출은 9회, 총 토큰은 1,218개(입력 748 / 출력 470, 71% 감소, 요청별 입력 토큰 188·239·321), 소요 시간은 1.89초(51% 단축)로 줄었습니다. 네 대회의 마감일을 재시도 없이 첫 시도에 모두 계산했습니다.

## 추적과 화면 캡처

<<Sentry AI Agents 개요 화면 캡처(처음 버전과 수정 버전 모두 표시)>>
<<처음 버전 추적 폭포수(`028e0f8011b942afa17674ff6fa3cdd1`) 캡처: 빨간 `check_deadline` 오류 스팬 2건>>
<<Models 화면 또는 채팅 스팬 비교 캡처: 2,597토큰 급증 vs 321토큰>>
<<수정 버전 추적 폭포수(`a670e106e0f442f8bc91ddf9d0e44623`) 캡처: 오류 0건>>

## 보너스

<<Sentry에서 실제로 확인한 Conversations(`demo-naive` / `demo-fixed`) 또는 Tools 화면 내용을 적거나, 확인되지 않으면 이 절을 삭제합니다.>>
