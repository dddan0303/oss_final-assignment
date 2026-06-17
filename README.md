# StudyFit: 시험·과제 상황별 학습 루틴 추천 앱

## 1. 프로젝트 소개

이 프로젝트는 **Streamlit 프론트엔드**, **FastAPI 백엔드**, **Docker Compose**를 연결한 추천 웹 애플리케이션입니다.

사용자가 Streamlit 화면에서 과목 유형, 남은 시간, 집중력, 자료 준비 상태 등을 입력하면 FastAPI가 해당 입력을 받아 규칙 기반으로 학습 루틴을 추천하고, 그 결과를 다시 Streamlit 화면에 보여줍니다.

## 2. 추천 주제

**시험·과제 상황별 학습 루틴 추천 앱**

예를 들어 사용자가 다음과 같이 입력합니다.

- 과목 유형: 코딩/실습형 과목
- 남은 시간: 2~4시간
- 집중력: 3
- 자료 상태: 자료만 있고 정리 안 됨
- 목표: 제출 완성

그러면 FastAPI가 "실행 결과 우선형 루틴"처럼 상황에 맞는 학습 전략, 우선순위, 미니 시간표, 집중 키워드를 JSON 형태로 반환합니다.

## 3. 전체 동작 흐름

```text
사용자 입력
   ↓
Streamlit 프론트엔드
   ↓ HTTP POST 요청
FastAPI 백엔드 /recommend
   ↓ JSON 응답
Streamlit 화면에 추천 결과 출력
```

## 4. 폴더 구조

```text
studyfit-recommender/
├── back/
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── front/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── .gitignore
└── README.md
```

## 5. 실행 방법

### 5-1. Docker Compose로 실행

프로젝트 폴더에서 아래 명령어를 실행합니다.

```bash
docker compose up --build
```

실행 후 브라우저에서 접속합니다.

```text
http://localhost:8501
```

FastAPI 백엔드는 아래 주소에서 확인할 수 있습니다.

```text
http://localhost:8000/health
http://localhost:8000/docs
```

### 5-2. 컨테이너 실행 확인

```bash
docker ps
```

정상 실행 시 다음 두 컨테이너가 보여야 합니다.

- studyfit-frontend
- studyfit-backend

## 6. AWS EC2 실행 방법 예시

EC2에 접속한 뒤 프로젝트를 클론합니다.

```bash
git clone 본인_GitHub_repository_주소
cd studyfit-recommender
```

Docker와 Docker Compose가 설치되어 있지 않다면 설치합니다.

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-plugin
sudo systemctl start docker
sudo usermod -aG docker $USER
```

권한 적용을 위해 SSH를 재접속한 뒤 실행합니다.

```bash
docker compose up --build -d
```

실행 상태 확인:

```bash
docker ps
```

브라우저 접속:

```text
http://EC2_퍼블릭_IP:8501
```

EC2 보안 그룹에서 인바운드 규칙에 TCP 8501 포트를 열어야 Streamlit 화면에 접속할 수 있습니다. FastAPI 동작 확인을 영상에 보여주고 싶다면 TCP 8000 포트도 열거나, EC2 터미널에서 `curl http://localhost:8000/health`를 실행해도 됩니다.

## 7. API 명세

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

## 8. 데모 영상에 포함할 내용

영상에는 아래 흐름이 보이도록 촬영합니다.

1. EC2 퍼블릭 주소로 Streamlit 접속
2. 과목 유형, 남은 시간, 집중력 등 입력
3. 추천 버튼 클릭
4. 추천 결과가 화면에 표시되는 장면
5. 결과 하단의 "FastAPI JSON 응답 확인" 펼치기
6. EC2 터미널에서 `docker ps` 실행
7. 가능하면 `curl http://localhost:8000/health`로 FastAPI 실행 확인

## 9. 차별화 포인트

일반적인 책/영화/여행 추천이 아니라, 실제 대학생의 시험과 과제 상황에 맞춰 학습 루틴을 추천합니다.

입력 항목도 단순 취향이 아니라 다음 요소를 함께 반영합니다.

- 과목 유형
- 남은 시간
- 집중력/체력
- 자료 준비 상태
- 선호 학습 방식
- 목표 수준
- 가장 걱정되는 부분

따라서 같은 추천 앱이어도 개인별 특색이 드러나고, 과제 요구사항인 추천 구조와 입력-처리-출력 흐름을 명확히 보여줄 수 있습니다.
