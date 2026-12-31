-- 1. 노선별 평균 잔여좌석 및 혼잡('혼잡'/'매우혼잡' 등) 비율
SELECT
    노선명,
    COUNT(*) AS 총_이벤트수,
    ROUND(AVG(잔여좌석), 1) AS 평균_잔여좌석,
    ROUND(
        100.0 * SUM(CASE WHEN 혼잡도 IN ('혼잡', '매우혼잡') THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS 혼잡_비율_퍼센트
FROM bus_events
WHERE 잔여좌석 IS NOT NULL
GROUP BY 노선명
ORDER BY 혼잡_비율_퍼센트 DESC;

-- 2. 시간대별 평균 잔여좌석 (출퇴근 피크타임 파악)
SELECT
    시간,
    주말여부,
    ROUND(AVG(잔여좌석), 1) AS 평균_잔여좌석,
    COUNT(*) AS 관측수
FROM bus_events
WHERE 잔여좌석 IS NOT NULL
GROUP BY 시간, 주말여부
ORDER BY 주말여부, 시간;

-- 3. 정류장별 잔여좌석이 가장 적은(가장 붐비는) Top 10 (윈도우 함수 RANK 사용)
WITH station_stats AS (
    SELECT
        노선명,
        정류장명,
        방향,
        ROUND(AVG(잔여좌석), 1) AS 평균_잔여좌석,
        COUNT(*) AS 관측수
    FROM bus_events
    WHERE 잔여좌석 IS NOT NULL
      AND 정류장명 NOT LIKE '%차고지%'
      AND 정류장명 NOT LIKE '%미정차%'
    GROUP BY 노선명, 정류장명, 방향
    HAVING COUNT(*) >= 30
)
SELECT
    RANK() OVER (ORDER BY 평균_잔여좌석 ASC) AS 혼잡순위,
    노선명,
    정류장명,
    방향,
    평균_잔여좌석,
    관측수
FROM station_stats
LIMIT 10;

-- 4. 평일 출근(07~09시) vs 퇴근(18~20시) vs 그 외 시간대 비교
SELECT
    CASE
        WHEN 주말여부 = '평일' AND 시간 BETWEEN 7 AND 9 THEN '평일_출근(07-09)'
        WHEN 주말여부 = '평일' AND 시간 BETWEEN 18 AND 20 THEN '평일_퇴근(18-20)'
        WHEN 주말여부 = '주말' THEN '주말_전체'
        ELSE '평일_비피크'
    END AS 시간대_구분,
    ROUND(AVG(잔여좌석), 1) AS 평균_잔여좌석,
    COUNT(*) AS 관측수
FROM bus_events
WHERE 잔여좌석 IS NOT NULL
GROUP BY 시간대_구분
ORDER BY 평균_잔여좌석 ASC;

-- 5. 방향별·정류장순서별 평균 잔여좌석 변화 (어느 구간부터 자리가 없어지는지 추적)
SELECT
    노선명,
    방향,
    정류장순서,
    정류장명,
    ROUND(AVG(잔여좌석), 1) AS 평균_잔여좌석
FROM bus_events
WHERE 잔여좌석 IS NOT NULL
GROUP BY 노선명, 방향, 정류장순서, 정류장명
ORDER BY 노선명, 방향, 정류장순서;