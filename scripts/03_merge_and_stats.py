import pandas as pd

# 1. 분할 분석 결과 병합 및 중복 제거 (ID·원문 일치 기준 + 인코딩 기호 정제)
# df_list에는 분할 저장된 분석 결과 DataFrame들을 넣어 주세요.
merged_df = pd.concat(df_list, ignore_index=True)
merged_df = merged_df.drop_duplicates(subset=["ID"]).drop_duplicates(subset=["원문_비교키"])
merged_df = merged_df.replace(r"_x000D_", "", regex=True)

# 2. 이중 정제 필터링: 유효 뱀 설화(TRUE) 추출 & 모호한 사례('기타' 포함) 배제
category_cols = ["등장_형태", "행동_유형", "인간과의_관계", "서사_속_기능", "서사의_성격"]
multi_cols = ["행동_유형", "서사_속_기능"]

valid_df = merged_df[merged_df["유효_뱀설화_여부"] == "TRUE"]
no_etc_mask = ~valid_df[category_cols].apply(
    lambda col: col.astype(str).str.contains("기타")
).any(axis=1)
clean_df = valid_df[no_etc_mask]

# 3. 최종 정제 데이터 대상 항목별 빈도 및 비율(%) 통계 산출
for col in category_cols:
    # 복수 선택 항목(행동_유형, 서사_속_기능)은 개별 요소로 분리(explode) 후 집계
    if col in multi_cols:
        series = clean_df[col].astype(str).str.split(",").explode().str.strip()
    else:
        series = clean_df[col]
    counts = series.value_counts()
    ratios = (counts / len(clean_df) * 100).round(2)
