import os
from typing import List, Literal
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# 1. Gemini API 구조화 출력(Structured Output)을 위한 서사 분석 스키마 정의
class SnakeTaleSchema(BaseModel):
    is_valid_snake_story: bool = Field(
        description="실제 서사적 요소로 등장하면 True, 단순 속담·비유·지명 언급은 False"
    )
    설화_제목: str = Field(description="원문 상단 표기 제목")

    # 단일 선택 범주 (근거 불충분 시 '기타'로 엄격 분류)
    등장_형태: Literal["실제 동물", "인간 둔갑", "의인화", "기타"]
    인간과의_관계: Literal["협력", "대립", "보은", "공존", "기타"]
    서사의_성격: Literal["유래담", "교훈담", "풍자, 비판", "기타"]
    성별: Literal["남성", "여성", "언급되지 않음", "기타"]
    국적: Literal["한국", "중국"]

    # 복수 선택 범주 (중첩된 서사 기능 및 행동 양상 포착)
    행동_유형: List[Literal["도움", "배신", "공격", "신성", "괴물성", "기타"]]
    서사_속_기능: List[Literal["교훈 전달", "풍자", "사건 해결", "겁 주기", "기타"]]

    분류_근거_요약: str = Field(description="핵심 근거 및 뱀의 행적 요약 (2문장 이내)")


# 2. Gemini 모델 연결 및 분석 페르소나·엄격성 지침 설정
API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

SYSTEM_PROMPT = (
    "한국 구비문학 전문가로서 뱀 설화를 JSON 스키마에 맞춰 엄격히 분류하세요. "
    "근거가 부족하거나 범주가 애매하면 억지로 끼워 맞추지 말고 반드시 '기타'로 분류하세요."
)

# 3. 전체 설화 순차 분석 (Structured Output & 저온 설정으로 일관성 확보)
results = []
for _, row in df.iterrows():
    res = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=str(row["원문"]),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=SnakeTaleSchema,
            temperature=0.1,
        ),
    )
    p = res.parsed.model_dump()

    # 4. 메타데이터(지역·설화번호)와 AI 분류 결과 결합
    results.append({
        "ID": row["ID"],
        "지역": row["세부_지역"],
        "유효_여부": p["is_valid_snake_story"],
        "등장_형태": p["등장_형태"],
        "행동_유형": p["행동_유형"],
        "인간과의_관계": p["인간과의_관계"],
        "서사_속_기능": p["서사_속_기능"],
        "서사의_성격": p["서사의_성격"],
        "근거_요약": p["분류_근거_요약"],
    })
