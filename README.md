# 성남시 2007번 버스 운행 이력 기반 혼잡도·시간대 패턴 분석

평소 성남시 버스를 자주 이용하며 느꼈던 **"출퇴근 시간대에는 정말 유의미하게 자리가 더 없을까?"**라는 질문에서 시작한 공공데이터 분석 프로젝트입니다.  
**Python(Pandas, SciPy, Matplotlib)**과 **SQLite(SQL)**를 활용해 데이터를 적재·집계하고, **ADsP 기초통계(Welch t-검정)**로 시간대별 잔여좌석 차이를 검증했습니다.

---

## 1. 사용 기술 스택
- **Language:** Python 3, SQL
- **Data Analysis & Stats:** Pandas, SciPy (`ttest_ind`)
- **Visualization:** Matplotlib
- **Database:** SQLite

---

## 2. 데이터 출처 및 개요
- **출처:** 공공데이터포털 (`data.go.kr`) - 경기도 성남시 버스 운행 이력 데이터
- **분석 대상:** 2007번 노선 (2026-09-16 운행 이력)
- **총 분석 건수:** **1,603건** (결측치 제외)
- **주요 컬럼:** `이벤트시각`, `노선명`, `정류장순서`, `정류장명`, `방향`, `잔여좌석`, `혼잡도`

---

## 3. 분석 파이프라인 & 폴더 구조
```text
seongnam-data-analysis/
├── sql/
│   └── analysis.sql            # 노선·시간대·정류장별 집계 및 RANK() 쿼리
├── notebooks/
│   ├── 01_load_to_sqlite.py    # CSV 전처리(인코딩·날짜 파싱) 및 SQLite DB 적재
│   └── 02_stats_and_plot.py    # Welch t-검정 및 시각화 이미지 생성
├── images/
│   ├── hourly_seats.png        # 시간대별 평균 잔여좌석 그래프
│   └── top10_crowded_stations.png  # 혼잡 정류장 Top 10 막대 그래프
├── .gitignore                  # 원본 CSV·로컬 DB 제외
└── README.md