# StudyFit: 시험·과제 상황별 학습 루틴 추천 앱

## 프로젝트 소개

이 프로젝트는 **Streamlit 프론트엔드**, **FastAPI 백엔드**, **Docker Compose**를 연결한 추천 웹 애플리케이션입니다.

사용자가 Streamlit 화면에서 과목 유형, 남은 시간, 집중력, 자료 준비 상태 등을 입력하면 FastAPI가 해당 입력을 받아 규칙 기반으로 학습 루틴을 추천하고, 그 결과를 다시 Streamlit 화면에 보여줍니다.

## 추천 주제

**시험·과제 상황별 학습 루틴 추천 앱**

예를 들어 사용자가 다음과 같이 입력합니다.

- 과목 유형: 코딩/실습형 과목
- 남은 시간: 2~4시간
- 집중력: 3
- 자료 상태: 자료만 있고 정리 안 됨
- 목표: 제출 완성

그러면 FastAPI가 "실행 결과 우선형 루틴"처럼 상황에 맞는 학습 전략, 우선순위, 미니 시간표, 집중 키워드를 JSON 형태로 반환합니다.

## API 명세

### GET `/health`

FastAPI 서버 상태를 확인합니다.

예시 응답:

```json
{
  "status": "ok",
  "message": "FastAPI backend is running"
}
```

### POST `/recommend`

Streamlit에서 입력한 정보를 받아 추천 결과를 반환합니다.

예시 요청:

```json
{
  "subject_type": "코딩/실습형 과목",
  "time_left": "2~4시간",
  "energy_level": 3,
  "resource_status": "자료만 있고 정리 안 됨",
  "preferred_style": "실습 제작 중심",
  "goal": "제출 완성",
  "weak_point": "Docker 실행 오류"
}
```

예시 응답:

```json
{
  "routine_type": "실행 결과 우선형 루틴",
  "main_message": "현재 상황은 '실행 결과 우선형 루틴'이 가장 적합합니다...",
  "recommended_method": "최소 기능을 먼저 완성한 뒤 실행 화면, README, 예외 처리를 차례대로 보강하세요.",
  "priority_steps": ["..."],
  "mini_timetable": ["..."],
  "focus_keywords": ["최소기능", "실행확인", "오류수정", "README"],
  "warning_message": "시간이 부족하므로 새로운 자료를 많이 늘리기보다 이미 가진 자료를 빠르게 반복하세요.",
  "api_check": "이 결과는 Streamlit 내부 계산이 아니라 FastAPI /recommend 엔드포인트에서 생성되었습니다."
}
```


## 차별화 포인트

 대학생의 시험과 과제 상황에 맞춰 학습 루틴을 추천합니다.

입력 항목도 단순 취향이 아니라 다음 요소를 함께 반영합니다.

- 과목 유형
- 남은 시간
- 집중력/체력
- 자료 준비 상태
- 선호 학습 방식
- 목표 수준
- 가장 걱정되는 부분
