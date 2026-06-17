from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(
    title="StudyFit Recommendation API",
    description="Streamlit에서 받은 학습 상황을 바탕으로 맞춤형 학습 루틴을 추천하는 FastAPI 백엔드",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RecommendRequest(BaseModel):
    subject_type: str = Field(..., description="과목 유형")
    time_left: str = Field(..., description="시험/제출까지 남은 시간")
    energy_level: int = Field(..., ge=1, le=5, description="현재 집중력/체력")
    resource_status: str = Field(..., description="자료 준비 상태")
    preferred_style: str = Field(..., description="선호 학습 방식")
    goal: str = Field(..., description="목표 수준")
    weak_point: str = Field("", description="가장 걱정되는 부분")


class RecommendResponse(BaseModel):
    routine_type: str
    main_message: str
    recommended_method: str
    priority_steps: List[str]
    mini_timetable: List[str]
    focus_keywords: List[str]
    warning_message: str
    api_check: str


SUBJECT_METHODS = {
    "계산형 과목": "공식 암기보다 대표 문제 풀이 순서를 먼저 잡고, 틀린 문제의 조건과 단위를 표시하세요.",
    "암기형 과목": "키워드 → 정의 → 예시 순서로 압축 정리하고, 마지막에는 빈 종이에 목차만 보고 복원하세요.",
    "코딩/실습형 과목": "최소 기능을 먼저 완성한 뒤 실행 화면, README, 예외 처리를 차례대로 보강하세요.",
    "보고서/글쓰기 과제": "목차를 먼저 고정하고, 각 문단의 첫 문장을 완성한 뒤 근거와 예시를 채우세요.",
    "혼합형 과목": "개념 40%, 문제/실습 40%, 마무리 암기 20% 비율로 시간을 나누세요.",
}


KEYWORDS = {
    "계산형 과목": ["공식", "단위", "대표문제", "오답패턴"],
    "암기형 과목": ["핵심어", "정의", "비교", "예시"],
    "코딩/실습형 과목": ["최소기능", "실행확인", "오류수정", "README"],
    "보고서/글쓰기 과제": ["목차", "주장", "근거", "문장정리"],
    "혼합형 과목": ["개념", "문제", "암기", "검토"],
}


def urgency_score(time_left: str, energy_level: int, resource_status: str) -> int:
    score = 0

    if time_left == "1시간 이하":
        score += 4
    elif time_left == "2~4시간":
        score += 3
    elif time_left == "하루 정도":
        score += 2
    else:
        score += 1

    if energy_level <= 2:
        score += 2
    elif energy_level == 3:
        score += 1

    if resource_status == "거의 준비 안 됨":
        score += 3
    elif resource_status == "자료만 있고 정리 안 됨":
        score += 2
    else:
        score += 1

    return score


def make_timetable(time_left: str, subject_type: str) -> List[str]:
    if time_left == "1시간 이하":
        return [
            "0~10분: 시험/과제 범위에서 버릴 부분과 챙길 부분을 빠르게 구분",
            "10~40분: 가장 자주 나오는 핵심 유형 2~3개만 집중 처리",
            "40~60분: 정답 문장, 공식, 실행 화면 등 제출/시험 직전 확인 요소 점검",
        ]
    if time_left == "2~4시간":
        return [
            "1단계: 핵심 개념 또는 기능을 30분 안에 압축 정리",
            "2단계: 대표 문제/기능/문단을 직접 만들어 보며 빈칸 찾기",
            "3단계: 틀린 부분만 다시 정리하고 최종 제출/암기 체크리스트 작성",
        ]
    if time_left == "하루 정도":
        return [
            "오전/초반: 전체 범위를 훑고 우선순위 3개 선정",
            "중간: 문제풀이, 코드 실행, 문단 작성처럼 손으로 결과물 만들기",
            "마지막: 요약본 1장, 오답노트, 발표/제출 확인 자료 정리",
        ]
    return [
        "1일차: 범위 파악과 자료 정리, 모르는 부분 표시",
        "2일차: 핵심 유형 반복 연습 또는 최소 기능 구현",
        f"마지막 날: {subject_type}에 맞는 최종 점검표로 마무리",
    ]


def choose_routine(score: int, subject_type: str, preferred_style: str, goal: str) -> str:
    if subject_type == "코딩/실습형 과목" or goal == "제출 완성":
        return "실행 결과 우선형 루틴"
    if score >= 8:
        return "벼락치기 생존형 루틴"
    if preferred_style == "문제풀이 중심":
        return "대표 유형 반복형 루틴"
    if preferred_style == "요약 암기 중심":
        return "키워드 압축 암기형 루틴"
    if goal == "고득점":
        return "오답 보완 고득점형 루틴"
    return "균형 잡힌 기본형 루틴"


def make_steps(routine_type: str, subject_type: str, weak_point: str) -> List[str]:
    base_steps = []

    if routine_type == "실행 결과 우선형 루틴":
        base_steps = [
            "가장 기본 기능이 실제로 동작하는지 먼저 확인하기",
            "실행 화면 캡처, GitHub 정리, README 작성처럼 채점자가 보는 결과물부터 완성하기",
            "시간이 남으면 디자인, 예외 처리, 설명 문구를 보강하기",
        ]
    elif routine_type == "벼락치기 생존형 루틴":
        base_steps = [
            "전체를 완벽히 보려 하지 말고 출제 가능성이 높은 부분만 고르기",
            "핵심 공식/정의/코드 흐름을 한 장으로 압축하기",
            "마지막에는 새로운 내용을 보지 말고 이미 본 것만 반복하기",
        ]
    elif routine_type == "대표 유형 반복형 루틴":
        base_steps = [
            "대표 문제 3개를 고르고 풀이 흐름을 외우기",
            "틀린 이유를 계산 실수, 개념 부족, 조건 해석 실수로 분류하기",
            "비슷한 문제를 다시 풀면서 같은 실수를 줄이기",
        ]
    elif routine_type == "키워드 압축 암기형 루틴":
        base_steps = [
            "목차를 먼저 외우고 그 아래에 핵심어를 붙이기",
            "각 키워드마다 한 문장 정의와 예시 하나를 연결하기",
            "빈 종이에 다시 써보며 빠진 개념을 확인하기",
        ]
    elif routine_type == "오답 보완 고득점형 루틴":
        base_steps = [
            "이미 아는 부분보다 헷갈리는 부분을 먼저 표시하기",
            "오답을 유형별로 묶고 왜 틀렸는지 한 줄로 적기",
            "마지막에는 설명할 수 있는지 스스로 말해보기",
        ]
    else:
        base_steps = [
            "개념 정리와 실제 연습 시간을 절반씩 나누기",
            "중간 점검 때 모르는 부분을 따로 표시하기",
            "마지막 20% 시간은 복습과 제출 확인에만 쓰기",
        ]

    if weak_point.strip():
        base_steps.append(f"특히 걱정되는 부분인 '{weak_point.strip()}'은 마지막에 따로 10분 이상 재확인하기")

    return base_steps


@app.get("/health")
def health():
    return {"status": "ok", "message": "FastAPI backend is running"}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(data: RecommendRequest):
    score = urgency_score(data.time_left, data.energy_level, data.resource_status)
    routine_type = choose_routine(score, data.subject_type, data.preferred_style, data.goal)
    method = SUBJECT_METHODS.get(data.subject_type, "핵심 개념과 실제 연습을 균형 있게 진행하세요.")
    keywords = KEYWORDS.get(data.subject_type, ["핵심", "연습", "복습"])

    if data.energy_level <= 2:
        warning = "현재 집중력이 낮으므로 긴 공부보다 25분 집중 + 5분 휴식 방식이 더 안전합니다."
    elif data.time_left in ["1시간 이하", "2~4시간"]:
        warning = "시간이 부족하므로 새로운 자료를 많이 늘리기보다 이미 가진 자료를 빠르게 반복하세요."
    else:
        warning = "아직 시간이 있으므로 오늘은 구조를 잡고, 마지막 날에는 복습 위주로 마무리하세요."

    main_message = (
        f"현재 상황은 '{routine_type}'이 가장 적합합니다. "
        f"{data.subject_type} 특성을 고려하면 지금은 {method}"
    )

    return RecommendResponse(
        routine_type=routine_type,
        main_message=main_message,
        recommended_method=method,
        priority_steps=make_steps(routine_type, data.subject_type, data.weak_point),
        mini_timetable=make_timetable(data.time_left, data.subject_type),
        focus_keywords=keywords,
        warning_message=warning,
        api_check="이 결과는 Streamlit 내부 계산이 아니라 FastAPI /recommend 엔드포인트에서 생성되었습니다.",
    )
