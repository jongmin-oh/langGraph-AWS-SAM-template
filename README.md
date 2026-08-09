# langGraph-AWS-SAM-template

**LangGraph 에이전트를 AWS Lambda 위에서 FastAPI로 서빙하는 스타터 템플릿.**

에이전트 개발에만 집중할 수 있도록, 서버 인프라·배포·설정 로딩의 뼈대를 미리 깔아둔 재사용 템플릿이다.

## 왜 이 조합인가

### Lambda — 초기 단계에 최적인 과금 구조

Lambda는 **요청이 들어와 함수가 실행되는 시간만큼만 과금**된다. 트래픽이 없으면 비용이 0에 수렴한다.

- 상시 켜둬야 하는 EC2/ECS와 달리, 유휴 상태에 대한 고정비가 없다.
- 사용자가 적은 초기 서비스, PoC, 내부 도구처럼 **호출이 드문드문한 워크로드**에서 특히 유리하다.
- 트래픽이 늘면 별도 설정 없이 자동으로 확장된다.

즉, "일단 띄워두고 검증부터" 하는 초기 단계에서 인프라 비용 걱정 없이 시작할 수 있다.

### FastAPI — 익숙한 방식으로 API를 짜고 그대로 Lambda에 올린다

라우팅·요청 검증(pydantic)·자동 문서화 등 FastAPI의 개발 경험을 그대로 쓰면서,
[Mangum](https://github.com/jordaneremieff/mangum) 어댑터가 ASGI 앱을 Lambda 핸들러로 감싸준다.

- 로컬에선 `uvicorn`으로 평범한 웹 서버처럼 개발·테스트
- 배포하면 코드 변경 없이 동일한 앱이 Lambda에서 실행

### LangGraph — 에이전트 로직을 그래프로 분리

에이전트의 상태·노드·툴·프롬프트를 `app/agent/` 아래로 구조화해두어,
전송 계층(FastAPI)과 에이전트 도메인 로직이 섞이지 않는다. 배포 타겟이 바뀌어도 `app/agent/`는 그대로 재사용된다.

## 프로젝트 구조

```
.
├── main.py               # 진입점: FastAPI 앱 생성 + 라우터 등록 + Mangum 핸들러
├── template.yml          # AWS SAM 정의 (Lambda, Function URL, IAM)
├── samconfig.toml        # SAM 배포 설정
├── requirements.txt      # 런타임 의존성
├── run.sh                # 로컬 실행 스크립트
└── app/
    ├── config.py         # 설정 + SSM Parameter Store에서 시크릿 로드
    ├── routers/          # FastAPI 라우터 (전송 계층)
    │   └── agent.py      #   POST /agent — 그래프 실행 엔드포인트
    └── agent/            # LangGraph 에이전트 도메인
        ├── graph.py      #   그래프 조립 (노드/엣지 연결 + compile)
        ├── state.py      #   그래프 State 정의 (TypedDict)
        ├── llm.py        #   LLM 클라이언트 구성
        ├── nodes/        #   그래프 노드
        ├── tools/        #   에이전트 툴
        └── prompts/      #   프롬프트
```

### 각 계층의 역할

**`main.py` — 진입점**
FastAPI 앱을 만들고 라우터를 붙인 뒤, `Mangum`으로 감싸 `lambda_handler`를 노출한다.
`template.yml`의 `Handler: main.lambda_handler`가 이 객체를 가리킨다. `/health` 헬스체크도 여기 있다.

**`app/routers/` — 전송 계층**
HTTP 요청을 받아 파싱·검증하고 에이전트에 넘긴다. `agent.py`는 `POST /agent`로 메시지를 받아
그래프를 `invoke`하고 결과를 반환한다. 여기엔 에이전트 로직이 들어가지 않는다 — 오케스트레이션만.

**`app/agent/` — 에이전트 도메인**
LangGraph의 관례대로 분해해둔다.
- `state.py` — 그래프를 흐르는 상태(State) 스키마
- `graph.py` — 노드와 엣지를 연결해 실행 가능한 그래프로 컴파일
- `llm.py` — 사용할 LLM 클라이언트
- `nodes/`, `tools/`, `prompts/` — 에이전트를 키워나갈 자리. 템플릿에선 비어 있으며, 기능을 붙이며 채운다.

**`app/config.py` — 설정 & 시크릿**
설정 값과, 런타임에 필요한 API 키 등의 시크릿을 한곳에서 관리한다.
시크릿은 코드에 하드코딩하지 않고 AWS SSM Parameter Store에서 읽어와 `secrets` 딕셔너리로 노출한다.

**`template.yml` — 인프라 정의**
Lambda(런타임/메모리/타임아웃/아키텍처), 외부 호출용 Function URL, 시크릿 조회에 필요한 IAM 권한을 선언한다.
인프라가 코드로 관리되므로 배포는 재현 가능하다.

## 에이전트를 확장하는 흐름

1. `state.py`에 그래프가 다룰 상태 필드를 정의한다.
2. `nodes/`에 노드(상태를 받아 갱신해 반환하는 함수)를 추가한다.
3. 필요하면 `tools/`에 툴, `prompts/`에 프롬프트를 둔다.
4. `graph.py`에서 노드/엣지를 연결하고 컴파일한다.
5. `routers/`에서 그래프를 호출하는 엔드포인트를 노출한다.

전송·설정·인프라는 이미 갖춰져 있으니, 실제 개발은 위 흐름에서 **에이전트 로직에만** 집중하면 된다.
