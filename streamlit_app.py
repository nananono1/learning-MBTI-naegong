# learning_mbti_app.py
# ─────────────────────────────────────────────
# 📘 학습 MBTI (LMBI) – 결과 전용 페이지 분리 + 축 hover/tap 설명 패널
# - 48문항, 4축, 16유형
# - 테스트 페이지와 결과 페이지를 세션 상태로 분리
# - 결과 페이지에서 왼쪽의 4개 막대(동기/전략/정보/집중)에 마우스를 올리거나(PC)
#   모바일/태블릿에서 탭하면 오른쪽 설명 박스가 해당 축 설명으로 변경
# - 사용자에게 보여줄 텍스트는 최대한 “공감형”으로 구성
# - 실행: streamlit run learning_mbti_app.py
# ─────────────────────────────────────────────

import random   # 문항 순서를 섞기 위해 사용
import json     # 파이썬 dict를 JS에 넘길 때 문자열로 변환하기 위해 사용
import streamlit as st  # Streamlit 웹앱 프레임워크

# ─────────────────────────────────────────────
# 1. 문항 정의
#    각 문항은 (질문텍스트, 축이름, 극성코드) 로 구성합니다.
#    - 축: A(동기) / B(전략) / C(정보) / D(집중)
#    - 극성코드:
#        A축: M(내적동기) / E(외적동기)
#        B축: P(계획형) / X(탐험형)
#        C축: C(구조형) / I(직관형)
#        D축: F(지속형) / B(폭발형)
#    여기서 M,P,I,F 는 "정방향" / E,X,C,B 는 "역채점"으로 계산합니다.
# ─────────────────────────────────────────────

A_ITEMS = [
    ("시험이 없어도 공부할 의욕이 생긴다.", "A", "M"),
    ("성적보다 배우는 과정이 더 중요하다.", "A", "M"),
    ("누가 시키지 않아도 공부를 시작한다.", "A", "M"),
    ("칭찬보다 스스로의 만족이 중요하다.", "A", "M"),
    ("외부 평가보다 자기 목표 달성에 집중한다.", "A", "M"),
    ("주변에서 공부하라고 하면 오히려 하기 싫다.", "A", "M"),
    ("내가 정한 계획을 스스로 깨면 스트레스를 받는다.", "A", "M"),
    ("공부 이유를 설명하라면 ‘내가 성장하고 싶어서’라고 말한다.", "A", "M"),
    # ↓ 여기부터는 외적 자극에 반응하는 문항 → 역채점
    ("누군가와 경쟁해야 동기부여가 잘 된다.", "A", "E"),
    ("보상(성적, 인정)이 있으면 더 열심히 한다.", "A", "E"),
    ("다른 사람과 비교될 때 자극을 받는다.", "A", "E"),
    ("주변의 기대가 없으면 공부 의욕이 줄어든다.", "A", "E"),
]

B_ITEMS = [
    ("계획표를 세우지 않으면 불안하다.", "B", "P"),
    ("하루 공부 루틴을 일정하게 유지하려 한다.", "B", "P"),
    ("일주일 단위로 목표를 관리한다.", "B", "P"),
    ("공부 시작 전 세부 일정을 정한다.", "B", "P"),
    ("미리 계획한 시간표에 따라 행동한다.", "B", "P"),
    ("예상치 못한 상황이 생기면 불편하다.", "B", "P"),
    # ↓ 여기부터는 탐험/즉흥 쪽 → 역채점
    ("새로운 학습법을 시도하는 걸 즐긴다.", "B", "X"),
    ("공부 순서를 즉흥적으로 정하는 편이다.", "B", "X"),
    ("계획보다 흥미 위주로 학습한다.", "B", "X"),
    ("예정에 없던 공부도 흥미 있으면 바로 시작한다.", "B", "X"),
    ("일정이 달라져도 스트레스 받지 않는다.", "B", "X"),
    ("즉흥적으로 집중이 잘 될 때 공부한다.", "B", "X"),
]

C_ITEMS = [
    ("세부 개념보다 전체 흐름을 이해하려 한다.", "C", "I"),
    ("교과서보다 개념 지도를 선호한다.", "C", "I"),
    ("큰 틀에서 구조를 잡고 세부로 들어간다.", "C", "I"),
    ("요약이나 마인드맵 작성이 효율적이다.", "C", "I"),
    ("암기보다 개념 이해를 선호한다.", "C", "I"),
    ("학습 내용을 스스로 정리하는 걸 좋아한다.", "C", "I"),
    # ↓ 여기부터는 구조/디테일 쪽 → 역채점
    ("세부 단계 하나라도 빠지면 불안하다.", "C", "C"),
    ("문제풀이 순서를 꼼꼼히 체크한다.", "C", "C"),
    ("공식과 정의를 반복해 익히는 편이다.", "C", "C"),
    ("실제 사례를 중심으로 학습한다.", "C", "C"),
    ("노트 필기를 세밀하게 정리한다.", "C", "C"),
    ("세부 구조가 잡혀야 공부가 된다.", "C", "C"),
]

D_ITEMS = [
    ("매일 조금씩 꾸준히 공부하는 편이다.", "D", "F"),
    ("루틴이 안정되면 집중이 잘 된다.", "D", "F"),
    ("일정한 패턴이 유지될 때 효율적이다.", "D", "F"),
    ("매일 같은 시간에 공부하려 한다.", "D", "F"),
    ("긴 시간을 꾸준히 버티는 편이다.", "D", "F"),
    ("하루 계획을 깨면 다시 집중이 어렵다.", "D", "F"),
    # ↓ 여기부터는 폭발/몰입 쪽 → 역채점
    ("마감이 다가와야 집중이 된다.", "D", "B"),
    ("시험 직전에 몰아서 하는 편이다.", "D", "B"),
    ("몰입이 올 때 몇 시간씩 쉬지 않고 공부한다.", "D", "B"),
    ("집중이 잘 되면 식사도 잊는다.", "D", "B"),
    ("단기간 몰입이 더 효율적이라고 생각한다.", "D", "B"),
    ("기분 따라 공부량이 크게 달라진다.", "D", "B"),
]

# ─────────────────────────────────────────────
# 2. 세션 상태 초기화
#    - mode: 현재 화면이 테스트인지(result인지) 구분
#    - questions: 섞어놓은 48문항 저장
# ─────────────────────────────────────────────
if "mode" not in st.session_state:                 # 세션에 mode가 없으면
    st.session_state.mode = "test"                 # 처음엔 테스트 화면으로 설정
if "questions" not in st.session_state:            # 세션에 질문이 없으면
    merged = A_ITEMS + B_ITEMS + C_ITEMS + D_ITEMS # 48문항을 모두 합치고
    random.shuffle(merged)                         # 순서를 랜덤으로 섞은 다음
    st.session_state.questions = merged            # 세션에 저장

# ─────────────────────────────────────────────
# 3. 점수 계산 함수
#    - answers_dict: {1: 1~5, 2: 3, ...} 형태
#    - questions_list: 위에서 섞어둔 48문항 리스트
#    → 축별 점수(0~100), 축별 글자(M/E…), 최종 코드(MPCF...)를 리턴
# ─────────────────────────────────────────────
def compute_result(answers_dict, questions_list):
    """사용자가 응답한 값을 기반으로 축별 점수와 최종 학습코드를 계산합니다."""
    axis_scores = {"A": [], "B": [], "C": [], "D": []}  # 축별 점수 저장용 딕셔너리

    for idx, (text, axis, pole) in enumerate(questions_list, start=1):  # 48문항 순회
        raw = answers_dict.get(idx, 3)             # 사용자가 입력한 값(없으면 3점)
        if pole in ["M", "P", "I", "F"]:           # 정방향 문항이면
            norm = (raw - 1) / 4 * 100             # 1→0%, 5→100% 로 환산
        else:                                      # 역채점 문항(E/X/C/B)이면
            rev = 6 - raw                          # 5↔1 뒤집기
            norm = (rev - 1) / 4 * 100             # 다시 0~100으로 환산
        axis_scores[axis].append(norm)             # 해당 축 리스트에 추가

    # 축별 평균 점수 산출
    final_axis = {ax: sum(vals) / len(vals) for ax, vals in axis_scores.items()}

    # 60% 기준으로 양측 코드 결정
    letter_A = "M" if final_axis["A"] >= 60 else "E"  # 동기: 내적/외적
    letter_B = "P" if final_axis["B"] >= 60 else "X"  # 전략: 계획/탐험
    letter_C = "C" if final_axis["C"] >= 60 else "I"  # 정보: 구조/직관
    letter_D = "F" if final_axis["D"] >= 60 else "B"  # 집중: 지속/폭발

    code = f"{letter_A}{letter_B}{letter_C}{letter_D}"  # 최종 4자리 코드

    return {
        "axis_scores": final_axis,              # {"A": 62.5, "B": ...}
        "letters": {
            "A": letter_A,
            "B": letter_B,
            "C": letter_C,
            "D": letter_D,
        },
        "code": code,
    }

# ─────────────────────────────────────────────
# 4. 16가지 “학습 MBTI” 요약 서사
#    - 코드 4자리에 따라 16개로 분기
#    - 여기만 바꿔도 전체 톤 바뀜
# ─────────────────────────────────────────────
TYPE_PROFILES = {
    "MPCF": (
        "루틴-내재형 설계학습자",
        "스스로 정한 기준을 매일 조금씩 실천하는 데서 가장 큰 만족을 느끼는 유형입니다. "
        "성취는 조급함보다 ‘성장했다’는 감각에서 오며, 이 감각이 유지될 때 공부가 재미로 바뀝니다. "
        "다만 계획이 한 번 흐트러지면 힘이 빠질 수 있으니, 실패한 날에도 체크할 수 있는 ‘리커버리 칸’을 두면 좋습니다."
    ),
    "MPCB": (
        "계획적 폭발형",
        "평소에는 조용히 준비하고, 마감이 보일 때 강하게 치고 올라가는 스타일입니다. "
        "스스로 세운 기준이 분명해서 타인의 간섭 없이도 공부를 밀어붙일 수 있습니다. "
        "다만 몰입 후 회복 시간을 반드시 넣어야 다음 몰입이 가능합니다."
    ),
    "MPIF": (
        "의미 기반 계획러",
        "‘왜 이걸 해야 하지?’가 먼저 설득되어야 움직이며, 설득만 되면 계획을 아주 성실하게 지킵니다. "
        "개념을 구조로 쌓기보다는 ‘이 개념이 어떤 생각길로 이어지나’를 따지며 배우는 편입니다. "
        "주 1회 정도 ‘의미 재설정 시간’을 넣어두면 학습 에너지가 유지됩니다."
    ),
    "MPIB": (
        "영감 플래너",
        "기본적으로 계획을 좋아하지만, 실제 실행은 영감이 왔을 때 훨씬 잘 되는 유형입니다. "
        "‘느낌이 오는 날’과 ‘기본 루틴 날’을 구분해서 운영하는 2트랙 플래너를 쓰면 성과가 잘 납니다."
    ),
    "MXCF": (
        "유연-구조 혼합형",
        "시작은 자유롭게 하더라도 결국은 구조를 잡아 정리하려는 성향이 있습니다. "
        "공부가 끝날 때 5분 정리만 고정해두면 학습이 빠르게 누적됩니다."
    ),
    "MXCB": (
        "창의 분석러",
        "하고 싶은 대로 공부해도 마지막에는 꼭 ‘이건 이렇게 연결되는구나’를 잡아두는 사람입니다. "
        "시험 직전에 몰아서 정리하는 경향이 있으니, 마감 전에 정리시간을 넉넉히 확보해 두는 게 좋습니다."
    ),
    "MXIF": (
        "직관형 지속러",
        "겉보기엔 즉흥적이지만 실제로는 자기만의 흐름이 분명합니다. "
        "‘큰 그림 → 작은 예시 → 다시 큰 그림’ 순서로 학습 일지를 쓰면 이해가 폭발적으로 올라갑니다."
    ),
    "MXIB": (
        "감각 몰입형",
        "재미를 느끼는 순간 몇 시간도 앉아 있을 수 있는 타입입니다. "
        "하지만 재미가 없으면 손이 잘 안 가므로, ‘가볍게 시작할 1단계 과제 → 깊이 들어갈 2단계 과제’처럼 층을 나눠 두면 효과적입니다."
    ),
    "EPCF": (
        "성과지향 루틴러",
        "목표와 보상이 분명하면 계획대로 움직이는 데 전혀 무리가 없는 유형입니다. "
        "누군가가 지켜보고 있거나 결과가 공유될 때 효율이 더 올라갑니다."
    ),
    "EPCB": (
        "기한 집행형",
        "기한이 다가와야 힘이 나고, 그때는 누구보다 정교하게 해냅니다. "
        "마감이 없으면 흐트러지기 쉬우므로, 스스로 가짜 마감일을 만들어 두면 안정적입니다."
    ),
    "EPIF": (
        "설명형 설계러",
        "개념을 남에게 설명하거나 가르칠 때 본인 것도 가장 잘 정리되는 유형입니다. "
        "스터디에서 발표 역할을 맡거나, 플래너에 ‘오늘 배운 것 3줄로 설명하기’ 칸을 넣어보세요."
    ),
    "EPIB": (
        "도전-영감 하이브리드",
        "남들이 보는 곳에서는 힘이 나고, 새로운 과제일수록 흥미가 생기는 타입입니다. "
        "감정 기복이 있을 수 있으니, ‘최소 작업선(예: 25분은 무조건)’을 정해두면 안전하게 장기 유지가 됩니다."
    ),
    "EXCF": (
        "트렌드 흡수형 실천가",
        "새로운 공부법이나 도구를 보면 바로 적용해보는 실행력이 있습니다. "
        "그중 쓸 만한 것만 남겨 자신의 체계로 만드는 능력이 강점입니다."
    ),
    "EXCB": (
        "실험-도전 몰입형",
        "오늘은 이거, 내일은 저거 해도 결국 성과를 내야 한다는 생각은 분명한 사람입니다. "
        "단기 해치우기 플랜을 여러 개 두면 성취감이 계속 유지됩니다."
    ),
    "EXIF": (
        "네트워크형 직관러",
        "여러 사람과 이야기하거나 다양한 자료를 보면서 개념을 통합해 나가는 스타일입니다. "
        "정리 시간을 따로 두지 않으면 머릿속만 복잡해질 수 있으니 주 1회는 꼭 정리하세요."
    ),
    "EXIB": (
        "감정-자극 기반 학습자",
        "공부 자체도 ‘콘텐츠’처럼 느껴질 때 가장 잘 되고, 새로운 과목·새로운 교재에 강합니다. "
        "다만 기본기를 잃지 않도록 반복 슬롯을 꼭 남겨 두는 것이 중요합니다."
    ),
}

# ─────────────────────────────────────────────
# 5. 축별(8개) 설명 블록
#    A축: M/E
#    B축: P/X
#    C축: C/I
#    D축: F/B
#    → 결과 페이지 우측 박스에서 보여줄 내용
# ─────────────────────────────────────────────
MOTIVATION_BLOCKS = {
    "M": (
        "### 🎯 동기와 태도 (내적 동기형)\n"
        "당신은 ‘이게 나한테 왜 의미가 있는가’를 이해할 때 가장 강하게 움직입니다. "
        "남들이 세워준 기준보다 내가 세운 기준을 더 신뢰하고, 그 기준을 달성했을 때 만족감이 큽니다. "
        "의미가 희미해질 때는 ‘이번 주에 내가 성장한 근거 3가지’를 적는 식으로 다시 불을 붙여보세요."
    ),
    "E": (
        "### 🎯 동기와 태도 (외적 동기형)\n"
        "당신은 누군가가 지켜보거나, 결과가 비교되거나, 보상이 있는 상황에서 힘이 나는 타입입니다. "
        "이건 나쁜 게 아니라 ‘환경 세팅만 잘 하면 무한으로 당겨 쓸 수 있는 에너지’라는 뜻입니다. "
        "랭킹, 출석 공개, 캡쳐 인증 같은 프레임을 공부에 연결하면 효과가 커집니다."
    ),
}

PLANNING_BLOCKS = {
    "P": (
        "### 📆 학습 전략 (계획형)\n"
        "계획과 루틴이 먼저 있어야 마음이 편안해지는 유형입니다. "
        "하루를 100% 채우지 말고 70~80%만 채운 뒤, 나머지는 예측 불가능한 일을 흡수하는 영역으로 남겨두세요. "
        "이렇게 하면 ‘계획이 틀어져서 공부를 못 했다’는 일이 줄어듭니다."
    ),
    "X": (
        "### 📆 학습 전략 (탐험/즉흥형)\n"
        "흥미가 생겼을 때 바로 시작하는 속도가 아주 빠른 사람입니다. "
        "따라서 ‘사전에 빡빡하게 짠 시간표’보다는 ‘오늘 한 것 기록’과 ‘주간 필수과목 2~3개 고정’이 더 맞습니다. "
        "자유로운 시작 + 끝에서의 기록 이 조합이 산만함을 막아줍니다."
    ),
}

COGNITION_BLOCKS = {
    "C": (
        "### 🧩 정보 처리 (구조형)\n"
        "정보를 단계별로 정리하고 싶어 하는 성향입니다. "
        "개념 → 예제 → 오답 → 요약 처럼 포맷이 반복될 때 가장 편안합니다. "
        "모든 걸 100% 정리하려 하면 시간이 모자라니, 상위 20%만 깊게 정리하고 나머지는 훑는 2단계 정리를 쓰세요."
    ),
    "I": (
        "### 🧩 정보 처리 (직관/맥락형)\n"
        "‘이게 전체에서 무슨 역할을 하지?’를 알 때 이해되는 사람입니다. "
        "먼저 큰 그림·사례·스토리를 본 뒤, 마지막에 디테일을 붙이는 순서를 추천합니다. "
        "이해는 됐는데 안 외워지는 문제는, 끝에 5~10분 문제풀이를 붙이면 해결됩니다."
    ),
}

FOCUS_BLOCKS = {
    "F": (
        "### ⚡ 집중 스타일 (지속형)\n"
        "비슷한 시간·비슷한 환경·비슷한 루틴이 반복될 때 집중력이 가장 잘 나오는 유형입니다. "
        "루틴이 한 번 무너지면 다시 만들기 귀찮을 수 있으니, 무너진 날을 복구하는 ‘15~30분 리커버리 루틴’을 따로 만들어 두세요. "
        "가끔은 새로운 자극을 넣어야 루틴이 오래 갑니다."
    ),
    "B": (
        "### ⚡ 집중 스타일 (폭발/몰입형)\n"
        "한 번 몰입이 걸리면 몇 시간을 달릴 수 있는 강력한 타입입니다. "
        "다만 이걸 연속으로 쓰면 번아웃이 오니, 폭발 세션은 하루 1~2회로 제한하고 그 뒤에 꼭 회복/정리 시간을 붙이세요. "
        "시험 전 몰아치기는 아예 달력에 ‘폭발 주간’으로 표시해두면 훨씬 안정적으로 쓸 수 있습니다."
    ),
}

# ─────────────────────────────────────────────
# 6. 테스트 화면 렌더링
# ─────────────────────────────────────────────
def render_test_page():
    """48문항을 입력받는 화면을 그립니다."""
    st.markdown("## 🧭 학습 MBTI (LMBI) 검사")
    st.markdown("아래 48문항에 대해 1~5점으로 응답해 주세요. (1: 전혀 아니다 ~ 5: 매우 그렇다)")
    st.markdown("---")

    answers = {}                                     # 사용자 응답을 담을 딕셔너리
    questions = st.session_state.questions           # 세션에 저장된 섞인 질문

    for idx, (text, axis, pole) in enumerate(questions, start=1):   # 48문항 루프
        answers[idx] = st.slider(                    # 슬라이더로 점수 입력
            label=f"{idx}. {text}",
            min_value=1,
            max_value=5,
            value=3,
            key=f"q{idx}",
        )

    if st.button("📦 결과 보기"):                    # 결과 보기 버튼
        result = compute_result(answers, questions)  # 점수 계산
        st.session_state.result = result             # 세션에 결과 저장
        st.session_state.answers = answers           # 필요하면 나중에 저장/전송
        st.session_state.mode = "result"             # 화면 모드 변경
        st.rerun()                  # 즉시 결과 페이지로 전환

# ─────────────────────────────────────────────
# 7. 결과 화면 렌더링
#    - 좌: 축 게이지
#    - 우: 축 설명 (hover/tap으로 내용 변경)
# ─────────────────────────────────────────────
def render_result_page():
    """검사 결과를 보여주는 화면을 그립니다."""
    if "result" not in st.session_state:             # 혹시 결과 없이 들어오면
        st.session_state.mode = "test"               # 테스트 화면으로 돌려보냄
        st.rerun()

    result = st.session_state.result                 # 결과 꺼내기
    axis_scores = result["axis_scores"]              # 축별 점수
    letters = result["letters"]                      # 축별 코드(M/E...)
    code = result["code"]                            # 최종 4자리 코드

    # 16유형 설명 가져오기
    type_name, type_desc = TYPE_PROFILES.get(
        code,
        ("미분류형", "데이터가 기준보다 적어 임시로 분류되었습니다."),
    )

    st.markdown(f"## 여러분의 학습 유형: **{type_name}**")
    st.markdown(f"### {code}")
    st.write(type_desc)
    st.markdown("---")
    st.markdown("### 1. 학습 성향 프로필")

    # 오른쪽 박스에 보낼 JSON payload 구성
    hover_payload = {
        "A": {
            "title": "동기 (M ↔ E)",
            "score": int(axis_scores["A"]),
            "side": "내적(M)" if letters["A"] == "M" else "외적(E)",
            "desc": MOTIVATION_BLOCKS[letters["A"]],
        },
        "B": {
            "title": "전략 (P ↔ X)",
            "score": int(axis_scores["B"]),
            "side": "계획(P)" if letters["B"] == "P" else "탐험(X)",
            "desc": PLANNING_BLOCKS[letters["B"]],
        },
        "C": {
            "title": "정보 (C ↔ I)",
            "score": int(axis_scores["C"]),
            "side": "구조(C)" if letters["C"] == "C" else "직관(I)",
            "desc": COGNITION_BLOCKS[letters["C"]],
        },
        "D": {
            "title": "집중 (F ↔ B)",
            "score": int(axis_scores["D"]),
            "side": "지속(F)" if letters["D"] == "F" else "폭발(B)",
            "desc": FOCUS_BLOCKS[letters["D"]],
        },
    }

    hover_json = json.dumps(hover_payload, ensure_ascii=False)  # JS로 보낼 JSON

    # HTML + CSS + JS로 커스텀 UI 구성
    custom_html = f"""
    <style>
    .lmbi-flex {{
        display: flex;
        gap: 1.5rem;
        align-items: stretch;
    }}
    .lmbi-left {{
        flex: 3;
    }}
    .lmbi-right {{
        flex: 2;
        background: rgba(11, 32, 60, 0.35);
        border: 1px solid rgba(150, 180, 230, 0.35);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        color: white;
        min-height: 240px;
    }}
    .axis-row {{
        margin-bottom: 1.2rem;
    }}
    .axis-label {{
        font-weight: 600;
        font-size: 0.95rem;
        display: flex;
        justify-content: space-between;
        margin-bottom: 0.3rem;
        color: white;
    }}
    .axis-bar {{
        width: 100%;
        height: 10px;
        background: #2c2f33;
        border-radius: 9999px;
        position: relative;
        cursor: pointer;
    }}
    .axis-fill {{
        height: 100%;
        background: #3b82f6;
        border-radius: 9999px;
        width: 40%;
        transition: width 0.3s ease;
    }}
    .right-title {{
        font-size: 1.05rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }}
    .right-sub {{
        font-size: 0.83rem;
        opacity: 0.8;
        margin-bottom: 0.7rem;
    }}
    .right-body {{
        font-size: 0.9rem;
        line-height: 1.5;
        white-space: pre-line;
    }}
    @media (max-width: 900px) {{
        .lmbi-flex {{
            flex-direction: column;
        }}
    }}
    </style>

    <div class="lmbi-flex">
        <div class="lmbi-left">
            <div class="axis-row" onmouseover="setAxis('A')" onclick="setAxis('A')" ontouchstart="setAxis('A')">
                <div class="axis-label">
                    <span>동기 (M ↔ E)</span>
                    <span>{int(axis_scores["A"])}% → {'내적(M)' if letters["A"]=='M' else '외적(E)'}</span>
                </div>
                <div class="axis-bar">
                    <div id="fill-A" class="axis-fill" style="width: {int(axis_scores["A"])}%;"></div>
                </div>
            </div>
            <div class="axis-row" onmouseover="setAxis('B')" onclick="setAxis('B')" ontouchstart="setAxis('B')">
                <div class="axis-label">
                    <span>전략 (P ↔ X)</span>
                    <span>{int(axis_scores["B"])}% → {'계획(P)' if letters["B"]=='P' else '탐험(X)'}</span>
                </div>
                <div class="axis-bar">
                    <div id="fill-B" class="axis-fill" style="width: {int(axis_scores["B"])}%;"></div>
                </div>
            </div>
            <div class="axis-row" onmouseover="setAxis('C')" onclick="setAxis('C')" ontouchstart="setAxis('C')">
                <div class="axis-label">
                    <span>정보 (C ↔ I)</span>
                    <span>{int(axis_scores["C"])}% → {'구조(C)' if letters["C"]=='C' else '직관(I)'}</span>
                </div>
                <div class="axis-bar">
                    <div id="fill-C" class="axis-fill" style="width: {int(axis_scores["C"])}%;"></div>
                </div>
            </div>
            <div class="axis-row" onmouseover="setAxis('D')" onclick="setAxis('D')" ontouchstart="setAxis('D')">
                <div class="axis-label">
                    <span>집중 (F ↔ B)</span>
                    <span>{int(axis_scores["D"])}% → {'지속(F)' if letters["D"]=='F' else '폭발(B)'}</span>
                </div>
                <div class="axis-bar">
                    <div id="fill-D" class="axis-fill" style="width: {int(axis_scores["D"])}%;"></div>
                </div>
            </div>
        </div>
        <div class="lmbi-right" id="axis-panel">
            <div class="right-title">학습 축 설명</div>
            <div class="right-sub">왼쪽 막대 위에 마우스를 올리거나 탭하면 설명이 바뀝니다.</div>
            <div class="right-body">
                동기·전략·정보·집중 4개의 축은 각각 “왜 / 어떻게 / 어떤 방식으로 / 어떤 리듬으로” 공부하는지를 보여줍니다.
            </div>
        </div>
    </div>

    <script>
    const AXIS_DATA = {hover_json};
    function setAxis(axisKey) {{
        const panel = document.getElementById("axis-panel");
        if (!panel) return;
        const data = AXIS_DATA[axisKey];
        if (!data) return;
        panel.innerHTML = `
            <div class="right-title">${{data.title}}</div>
            <div class="right-sub">${{data.score}}% → ${{data.side}}</div>
            <div class="right-body">${{data.desc}}</div>
        `;
    }}
    window.addEventListener("load", function() {{
        setAxis("A");
    }});
    </script>
    """

    st.components.v1.html(custom_html, height=420, scrolling=False)

    # 실제 플래너에 적용할 수 있는 가이드
    st.markdown("---")
    st.markdown("### 2. 오늘 플래너에 이렇게 넣어보세요")

    # 전략축에 따른 가이드
    if letters["B"] == "P":
        st.markdown("- 오늘 할 일을 3~5개만 고정하고, 각자 시간을 적어 두세요.")
        st.markdown("- 안 된 일은 내일 첫 번째 슬롯으로 자동 이월하도록 규칙을 만드세요.")
    else:
        st.markdown("- 지금 흥미가 가장 높은 과목 1가지만 먼저 처리하세요.")
        st.markdown("- 끝나면 ‘오늘 한 것 / 걸린 시간’을 플래너 앱에 남겨두세요.")

    # 집중축에 따른 가이드
    if letters["D"] == "B":
        st.markdown("- 90~120분짜리 몰입 세션 1~2개 + 15분 정리 세션을 붙이면 좋습니다.")
    else:
        st.markdown("- 25~40분짜리 짧은 세션 여러 개로 끊어두면 루틴이 덜 무너집니다.")

    # 다시 검사하기 버튼
    if st.button("🔁 다시 검사하기"):
        merged = A_ITEMS + B_ITEMS + C_ITEMS + D_ITEMS
        random.shuffle(merged)
        st.session_state.questions = merged
        st.session_state.mode = "test"
        st.rerun()

# ─────────────────────────────────────────────
# 8. 메인 엔트리
# ─────────────────────────────────────────────
def main():
    """앱 전체 흐름을 제어하는 메인 함수입니다."""
    # 다크톤 UI를 위한 간단한 스타일
    st.markdown(
        """
        <style>
        .stApp { background-color: #0f172a; color: white; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # 세션 모드에 따라 화면 분기
    if st.session_state.mode == "test":
        render_test_page()
    else:
        render_result_page()

# ─────────────────────────────────────────────
# 9. 실행부
# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()
