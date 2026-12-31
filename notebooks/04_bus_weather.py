import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
from scipy import stats

# 한글 폰트 설정 (Windows)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

# 1. SQLite DB에서 2007번 버스 데이터 불러오기
conn = sqlite3.connect("data/seongnam.db")
bus_df = pd.read_sql_query("SELECT * FROM bus_events", conn)
conn.close()

# 시간(hour) 추출 (이벤트시각 컬럼 기준)
bus_df["이벤트시각"] = pd.to_datetime(bus_df["이벤트시각"], errors="coerce")
bus_df["hour"] = bus_df["이벤트시각"].dt.hour

# 시간대별 평균 잔여좌석 집계
hourly_bus = bus_df.groupby("hour", as_index=False)["잔여좌석"].agg(
    평균잔여좌석="mean", 관측수="count"
)

# 2. 기상청 날씨 CSV 불러오기
try:
    weather_df = pd.read_csv("data/weather.csv", encoding="cp949")
except UnicodeDecodeError:
    weather_df = pd.read_csv("data/weather.csv", encoding="utf-8-sig")

# 컬럼명 공백 제거 및 시간(hour) 추출
weather_df.columns = weather_df.columns.str.strip()
weather_df["일시"] = pd.to_datetime(weather_df["일시"], errors="coerce")
weather_df["hour"] = weather_df["일시"].dt.hour

# 강수량 결측치(비 안 온 시간)는 0으로 채우기
weather_df["강수량(mm)"] = pd.to_numeric(weather_df["강수량(mm)"], errors="coerce").fillna(0)
weather_df["기온(°C)"] = pd.to_numeric(weather_df["기온(°C)"], errors="coerce")
weather_df["습도(%)"] = pd.to_numeric(weather_df["습도(%)"], errors="coerce")

# 3. 시간(hour) 기준으로 병합
merged = pd.merge(hourly_bus, weather_df[["hour", "기온(°C)", "강수량(mm)", "습도(%)"]], on="hour", how="inner")

print("=== 병합된 시간대별 버스-날씨 데이터 ===")
print(merged.to_string(index=False))

# 4. 상관분석 (기온 / 습도 vs 평균 잔여좌석)
print("\n=== 상관분석 결과 (Pearson) ===")
for col in ["기온(°C)", "습도(%)", "강수량(mm)"]:
    if merged[col].nunique() > 1:
        r, p = stats.pearsonr(merged[col], merged["평균잔여좌석"])
        print(f"{col} vs 평균잔여좌석: r = {r:.4f}, p-value = {p:.4f}")
    else:
        print(f"{col}: 해당 일자 변동 없음 (모두 {merged[col].iloc[0]})")

# 5. 이중 축 그래프 시각화 (평균 잔여좌석 + 기온)
fig, ax1 = plt.subplots(figsize=(10, 5))

ax1.plot(merged["hour"], merged["평균잔여좌석"], color="#2563eb", marker="o", linewidth=2, label="평균 잔여좌석(석)")
ax1.set_xlabel("시간 (시)")
ax1.set_ylabel("평균 잔여좌석 (석)", color="#2563eb")
ax1.tick_params(axis="y", labelcolor="#2563eb")
ax1.set_xticks(merged["hour"])
ax1.grid(True, linestyle="--", alpha=0.4)

ax2 = ax1.twinx()
ax2.plot(merged["hour"], merged["기온(°C)"], color="#ef4444", marker="s", linestyle="--", linewidth=2, label="기온(°C)")
ax2.set_ylabel("기온 (°C)", color="#ef4444")
ax2.tick_params(axis="y", labelcolor="#ef4444")

plt.title("2007번 버스 시간대별 평균 잔여좌석과 기온 변화 (2026-09-16)")
fig.tight_layout()
plt.savefig("images/bus_weather_trend.png", dpi=150)
print("\n그래프 저장 완료: images/bus_weather_trend.png")