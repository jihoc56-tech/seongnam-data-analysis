import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

conn = sqlite3.connect("data/seongnam.db")
df = pd.read_sql("SELECT * FROM bus_events WHERE 잔여좌석 IS NOT NULL", conn)
conn.close()

# 피크타임 구분
peak_hours = [7, 8, 9, 18, 19, 20]
df["구분"] = np.where(df["시간"].isin(peak_hours), "피크타임(07~09, 18~20시)", "비피크타임")

peak = df[df["시간"].isin(peak_hours)]["잔여좌석"]
off_peak = df[~df["시간"].isin(peak_hours)]["잔여좌석"]

# 1. 요약 통계량 및 효과크기(Cohen's d) 계산
def cohens_d(x, y):
    nx, ny = len(x), len(y)
    pooled_std = np.sqrt(((nx - 1) * x.var(ddof=1) + (ny - 1) * y.var(ddof=1)) / (nx + ny - 2))
    return (x.mean() - y.mean()) / pooled_std

d_val = cohens_d(peak, off_peak)
t_stat, p_val = stats.ttest_ind(peak, off_peak, equal_var=False)

print("=== [1] 그룹별 요약 통계 ===")
print(df.groupby("구분")["잔여좌석"].agg(["count", "mean", "median", "std", "min", "max"]).round(2))
print(f"\nWelch t-검정: t = {t_stat:.4f}, p-value = {p_val:.6f}")
print(f"효과크기(Cohen's d): {d_val:.4f} (절대값 0.2 작음 / 0.5 중간 / 0.8 큼)")

# 2. [그래프 3] 피크 vs 비피크 잔여좌석 분포 (Boxplot)
plt.figure(figsize=(8, 5))
plt.boxplot(
    [peak, off_peak],
    tick_labels=["피크타임\n(07~09, 18~20시)", "비피크타임\n(그 외 시간)"],
    patch_artist=True,
    boxprops=dict(facecolor="#90cdf4", color="#2b6cb0"),
    medianprops=dict(color="#c53030", linewidth=2),
)
plt.title("피크타임 vs 비피크타임 잔여좌석 분포 비교")
plt.ylabel("잔여좌석 수")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("images/peak_boxplot.png", dpi=150)
plt.close()

# 3. [그래프 4] 방향별·정류장순서별 평균 잔여좌석 추이
plt.figure(figsize=(10, 5))
for direction, group in df.groupby("방향"):
    route_trend = group.groupby("정류장순서")["잔여좌석"].mean()
    plt.plot(route_trend.index, route_trend.values, marker="o", markersize=4, label=f"방향: {direction}")

plt.title("2007번 버스 방향별·정류장 순서에 따른 평균 잔여좌석 변화")
plt.xlabel("정류장 순서")
plt.ylabel("평균 잔여좌석 수")
plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()
plt.savefig("images/direction_seat_trend.png", dpi=150)
plt.close()

# 4. README에 바로 붙일 Top 10 정류장 마크다운 표 출력
print("\n=== [2] 혼잡 정류장 Top 10 (README 복사용) ===")
filtered = df[~df["정류장명"].str.contains("차고지|미정차", na=False)]
top10 = (
    filtered.groupby(["정류장명", "방향"])["잔여좌석"]
    .agg(관측수="count", 평균잔여좌석="mean")
    .query("관측수 >= 20")
    .sort_values("평균잔여좌석")
    .head(10)
    .round(1)
    .reset_index()
)
print(top10.to_markdown(index=False))
print("\n✅ images/peak_boxplot.png, images/direction_seat_trend.png 저장 완료!")
