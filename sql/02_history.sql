-- Bind @end_utc to a fixed UTC datetime for replay.
SET @end_utc = UTC_TIMESTAMP(6);
SET @start_utc = @end_utc - INTERVAL 10 MINUTE;

-- Sample coverage and pressure, not continuous duration.
SELECT COUNT(*) AS samples, COUNT(gpu_pct) AS gpu_samples,
       MIN(sampled_at) AS first_seen, MAX(sampled_at) AS last_seen,
       ROUND(AVG(cpu_pct),2) AS avg_cpu_pct, MAX(cpu_pct) AS peak_cpu_pct,
       MIN(ram_available_mib) AS min_ram_available_mib,
       SUM(ram_available_mib * 10 < ram_total_mib) AS ram_over_90_samples,
       MAX(vram_used_mib) AS peak_vram_mib
FROM system_metrics
WHERE sampled_at >= @start_utc AND sampled_at < @end_utc;

-- Preserve the peak even when no process snapshot is available.
WITH peak AS (
    SELECT sampled_at, ram_available_mib FROM system_metrics
    WHERE sampled_at >= @start_utc AND sampled_at < @end_utc
    ORDER BY ram_available_mib, sampled_at DESC LIMIT 1
)
SELECT peak.*, p.image_name, p.pid, p.started_at, p.working_set_mib
FROM peak LEFT JOIN process_samples p USING (sampled_at)
ORDER BY p.working_set_mib DESC LIMIT 5;

-- Find interior gaps for a 30s schedule with 5s tolerance.
WITH series AS (
    SELECT sampled_at, LAG(sampled_at) OVER (ORDER BY sampled_at) AS prev
    FROM system_metrics
    WHERE sampled_at >= @start_utc AND sampled_at < @end_utc
)
SELECT prev, sampled_at, TIMESTAMPDIFF(SECOND,prev,sampled_at) AS gap_s
FROM series WHERE sampled_at > prev + INTERVAL 35 SECOND;
