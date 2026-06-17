import os
from typing import Dict, Any

import requests
import streamlit as st


BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="StudyFit 학습 루틴 추천",
    page_icon="📚",
    layout="centered",
)

st.title("📚 StudyFit: 시험·과제 상황별 학습 루틴 추천")
st.caption("Streamlit 프론트엔드에서 입력하고, FastAPI 백엔드가 추천 결과를 JSON으로 반환하는 추천 웹 앱")

with st.sidebar:
    st.header("프로젝트 구조")
    st.write("사용자 입력 → Streamlit → FastAPI 호출 → 추천 결과 반환 → Streamlit 출력")
    st.code(f"POST {BACKEND_URL}/recommend", language="bash")
    st.info("Docker Compose 실행 시 Streamlit 컨테이너가 backend 컨테이너 이름으로 FastAPI에 접근합니다.")

st.subheader("1. 현재 상황 입력")

subject_type = st.selectbox(
    "과목/과제 유형",
    ["계산형 과목", "암기형 과목", "코딩/실습형 과목", "보고서/글쓰기 과제", "혼합형 과목"],
)

time_left = st.radio(
    "시험 또는 제출까지 남은 시간",
    ["1시간 이하", "2~4시간", "하루 정도", "2일 이상"],
    horizontal=True,
)

energy_level = st.slider("현재 집중력/체력", min_value=1, max_value=5, value=3, help="1은 매우 낮음, 5는 매우 좋음")

resource_status = st.selectbox(
    "자료 준비 상태",
    ["정리본 있음", "자료만 있고 정리 안 됨", "거의 준비 안 됨"],
)

preferred_style = st.selectbox(
    "선호하는 공부 방식",
    ["문제풀이 중심", "요약 암기 중심", "실습 제작 중심", "설명 듣기/읽기 중심"],
)

goal = st.selectbox(
    "이번 목표",
    ["최소 통과", "평균 이상", "고득점", "제출 완성"],
)

weak_point = st.text_input("가장 걱정되는 부분", placeholder="예: 공식 적용, 코드 오류, 개념 암기, 시간 부족")

payload: Dict[str, Any] = {
    "subject_type": subject_type,
    "time_left": time_left,
    "energy_level": energy_level,
    "resource_status": resource_status,
    "preferred_style": preferred_style,
    "goal": goal,
    "weak_point": weak_point,
}

st.divider()

if st.button("🔎 내 상황에 맞는 학습 루틴 추천받기", type="primary", use_container_width=True):
    try:
        with st.spinner("FastAPI 백엔드에 추천 요청을 보내는 중..."):
            response = requests.post(f"{BACKEND_URL}/recommend", json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()

        st.success("FastAPI에서 추천 결과를 받아왔습니다.")

        st.subheader("2. 추천 결과")
        st.markdown(f"### ✅ {result['routine_type']}")
        st.write(result["main_message"])

        st.markdown("#### 추천 공부 방식")
        st.info(result["recommended_method"])

        st.markdown("#### 우선순위 단계")
        for idx, step in enumerate(result["priority_steps"], start=1):
            st.write(f"{idx}. {step}")

        st.markdown("#### 미니 시간표")
        for item in result["mini_timetable"]:
            st.write(f"- {item}")

        st.markdown("#### 집중 키워드")
        st.write(" · ".join(result["focus_keywords"]))

        st.warning(result["warning_message"])
        st.caption(result["api_check"])

        with st.expander("FastAPI JSON 응답 확인"):
            st.json(result)

    except requests.exceptions.ConnectionError:
        st.error("FastAPI 서버에 연결할 수 없습니다. Docker Compose에서 backend 컨테이너가 실행 중인지 확인하세요.")
    except requests.exceptions.Timeout:
        st.error("FastAPI 응답 시간이 초과되었습니다. 서버 상태를 다시 확인하세요.")
    except requests.exceptions.HTTPError as error:
        st.error(f"FastAPI 요청 중 오류가 발생했습니다: {error}")
    except Exception as error:
        st.error(f"예상하지 못한 오류가 발생했습니다: {error}")
else:
    st.info("입력을 선택한 뒤 추천 버튼을 누르면 FastAPI에서 생성한 결과가 여기에 표시됩니다.")

st.divider()
st.caption("2025404008 김다은_oss 기말과제")
