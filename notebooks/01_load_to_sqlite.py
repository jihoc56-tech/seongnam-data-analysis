import sqlite3
import pandas as pd

# 1. CSV 불러오기 (한글 깨짐 방지: cp949 또는 utf-8-sig)
csv_path = "data/seongnam_raw.csv"
try:
    df = pd.read_csv(csv_path, encoding="cp949")
except UnicodeDecodeError:
    df = pd.read_csv(csv_path, encoding="utf-8-sig")

# 2. 날짜/시간 파싱 및 파생 컬럼 생성 (분석용)
df["이벤트시각"] = pd.to_datetime(df["이벤트시각"], errors="coerce")
df["일자"] = df["이벤트시각"].dt.date.astype(str)
df["시간"] = df["이벤트시각"].dt.hour
df["요일"] = df["이벤트시각"].dt.dayofweek  # 0:월 ~ 6:일
df["주말여부"] = df["요일"].apply(lambda x: "주말" if x >= 5 else "평일")

print("전체 행/열 크기:", df.shape)
print("\n노선 목록:", df["노선명"].unique()[:10])
print("\n혼잡도 분포:\n", df["혼잡도"].value_counts(dropna=False))
print("\n결측치 현황:\n", df.isnull().sum())

# 3. SQLite DB에 저장
conn = sqlite3.connect("data/seongnam.db")
df.to_sql("bus_events", conn, if_exists="replace", index=False)
conn.close()

print("\n✅ data/seongnam.db (테이블명: bus_events) 적재 완료!")