import re

# 1. 탐색할 뱀 관련 핵심 키워드 정의 (이칭 및 한자어 포함)
KEYWORDS = ["뱀", "구렁이", "배암", "이무기", "능구렁이", "독사", "구렝이", "사(蛇)"]

# 2. 압축 파일(.zip) 내 지역별 문서(.txt, .hwp, .hwpx) 본문 추출 및 정제
# extract_document_text(file_bytes) 함수는 기존 노트북에서 가져와 정의해 주세요.
raw_text = extract_document_text(file_bytes)  # 인코딩(UTF-8/CP949) 및 HWP 바이너리 자동 복원
clean_text = re.sub(r"<한국구비문학대계[^>]+>", "", raw_text).replace("&#8228;", "·")

# 3. 개별 설화 단위로 분리 ([지역 설화 N] 패턴 기준)
stories = [
    s.strip()
    for s in re.split(r"(?=\[[^\]]+설화\s*\d+\])", clean_text)
    if "설화" in s[:30]
]

# 4. 키워드 매칭 설화 필터링 및 메타데이터(지역명, 설화번호, 원문) 구조화
picked_stories = []
for s in stories:
    found_words = [w for w in KEYWORDS if w in s]
    if found_words:
        picked_stories.append({
            "폴더_지역명": folder_region,
            "세부_지역": sub_region,
            "설화번호": title_id,
            "발견된_키워드": ", ".join(found_words),
            "원문": s,
        })
