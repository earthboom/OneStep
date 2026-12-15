# 시간 초과 뒤 중복 처리 없이 다시 요청하기

K-CODE-SERVICE-RETRY-INTENT | 재시도 가능한 서비스 호출. 중복 처리 범위는 서비스마다 다르다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

시간 초과 뒤에는 결과가 불확실하다. 같은 작업의 재시도에만 기존 키를 쓰고 서비스가 보장하는 범위와 보관 기간을 확인한다.

작업마다 키를 정하고 호출자 범위, 동일한 입력의 기준, 중복 요청에 돌려줄 결과를 정한다. 중복 확인과 실제 저장을 함께 처리하거나 둘 사이에서 실패한 작업을 대조할 방법을 둔다. 다른 요청에 같은 키를 쓰면 거절한다. 한 곳에서 전체 제한 시간과 재시도 간격 상한을 관리하고 jitter로 시점을 분산한다.

## 적용 조건과 예외

EC2의 client token은 한 서비스의 예다. 서비스에 따라 키의 범위와 만료가 다르다. 만료 뒤 되돌리기 어려운 요청은 기존 결과를 먼저 조회한다. 사용자가 같은 입력으로 새 작업을 원할 수도 있다.

## 확인 방법

저장 직후 응답을 누락하고 동시에 재시도한다. 이전 키로 인수 하나를 바꾼 뒤 새 키로 다시 요청한다. 저장 횟수와 응답 횟수를 따로 세고 보관 기간 이후도 확인한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [AWS EC2 - client tokens and idempotency scope](https://docs.aws.amazon.com/ec2/latest/devguide/ec2-api-idempotency.html)
- [AWS Builders Library - timeouts, retries and jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

관련 자료는 [K-CODE-MATCH-RESULT-SETTLEMENT](K-CODE-MATCH-RESULT-SETTLEMENT.kr.md).
