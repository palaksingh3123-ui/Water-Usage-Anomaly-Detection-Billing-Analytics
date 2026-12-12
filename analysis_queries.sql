USE water_analytics;

-- 1. Total water consumption by area
SELECT area, ROUND(SUM(usage_liters), 2) AS total_liters
FROM daily_usage
GROUP BY area
ORDER BY total_liters DESC;

-- 2. Top 10 households by average daily consumption
SELECT household_id, ROUND(AVG(usage_liters), 2) AS avg_daily_liters
FROM daily_usage
GROUP BY household_id
ORDER BY avg_daily_liters DESC
LIMIT 10;

-- 3. Potential abnormal readings
SELECT household_id, reading_date, usage_liters, upper_limit, anomaly_reason
FROM daily_usage
WHERE is_anomaly = 1
ORDER BY usage_liters DESC;

-- 4. Monthly consumption trend
SELECT month, ROUND(SUM(usage_liters), 2) AS monthly_liters
FROM daily_usage
GROUP BY month
ORDER BY month;

-- 5. Estimated bill by area
SELECT area, ROUND(SUM(estimated_bill_rs), 2) AS total_estimated_bill
FROM daily_usage
GROUP BY area
ORDER BY total_estimated_bill DESC;

-- 6. Household-wise anomaly rate
SELECT household_id,
       COUNT(*) AS total_readings,
       SUM(is_anomaly) AS anomaly_readings,
       ROUND(100 * SUM(is_anomaly) / COUNT(*), 2) AS anomaly_percentage
FROM daily_usage
GROUP BY household_id
ORDER BY anomaly_percentage DESC;
