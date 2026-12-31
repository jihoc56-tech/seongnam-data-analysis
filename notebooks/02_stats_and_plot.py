import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

# 한글 폰트 설정 (Windows 기준)
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

conn = sqlite3.connect("data/seongnam.db")
df = pd.read_sql("SELECT * FROM bus_events WHERE 잔여좌석 IS NOT NULL", conn)
conn.close()

print(f"총 분석 데이터 건수: {len(df):,}건")
print(f"수집 기간: {df['일자'].min()} ~ {df['일자'].max()}")
print(f"포함 노선: {sorted(df['노선명'].astype(str).unique())}\n")

# --- [ADsP 통계 검정] 평일 출퇴근 피크(07~09, 18~20시) vs 비피크 독립표본 t-검정 ---
peak_hours = [7, 8, 9, 18, 19, 20]
peak = df[df["시간"].isin(peak_hours)]["잔여좌석"]
off_peak = df[~df["시간"].isin(peak_hours)]["잔여좌석"]

t_stat, p_val = stats.ttest_ind(peak, off_peak, equal_var=False)
print(f"피크타임(07~09, 18~20시) 평균 잔여좌석: {peak.mean():.2f}석 (n={len(peak):,})")
print(f"비피크타임 평균 잔여좌석: {off_peak.mean():.2f}석 (n={len(off_peak):,})")
print(f"Welch t-검정 결과: t = {t_stat:.4f}, p-value = {p_val:.6f}")
if p_val < 0.05:
    print("→ 유의수준 0.05에서 피크타임과 비피크타임의 잔여좌석 차이는 통계적으로 유의미합니다!")
else:
    print("→ 유의수준 0.05에서 유의미한 차이가 있다고 보기 어렵습니다.")

# --- [그래프 1] 시간대별 평균 잔여좌석 ---
hourly = df.groupby("시간")["잔여좌석"].mean()
plt.figure(figsize=(10, 5))
plt.plot(hourly.index, hourly.values, marker="o", color="#2b6cb0", linewidth=2)
plt.axvspan(7, 9, color="#feb2b2", alpha=0.3, label="출근 피크(07~09시)")
plt.axvspan(18, 20, color="#fbd38d", alpha=0.3, label="퇴근 피크(18~20시)")
plt.title("성남시 버스 시간대별 평균 잔여좌석")
plt.xlabel("시간대 (시)")
plt.ylabel("평균 잔여좌석 수")
plt.xticks(range(0, 24))
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()
plt.savefig("images/hourly_seats.png", dpi=150)
plt.close()

# --- [그래프 2] 혼잡한 정류장 Top 10 (평균 잔여좌석 적은 순) ---
filtered = df[~df["정류장명"].str.contains("차고지|미정차", na=False)]
top10 = (
    filtered.groupby("정류장명")["잔여좌석"]
    .agg(["mean", "count"])
    .query("count >= 30")
    .sort_values("mean")
    .head(10)
)
plt.figure(figsize=(10, 6))
plt.barh(top10.index[::-1], top10["mean"][::-1], color="#e06666")
plt.title("평균 잔여좌석이 가장 적은 정류장 Top 10")
plt.xlabel("평균 잔여좌석 수")
plt.tight_layout()
plt.savefig("images/top10_crowded_stations.png", dpi=150)
plt.close()

print("\n✅ images/hourly_seats.png, images/top10_crowded_stations.png 업데이트 완료!")