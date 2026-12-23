CREATE TABLE IF NOT EXISTS system_metrics (
	sampled_at DATETIME(6) NOT NULL
		COMMENT "UTC采集时间",
    cpu_pct DECIMAL(5,2) NOT NULL
		COMMENT "CPU使用率",
	ram_total_mib INT UNSIGNED NOT NULL
		COMMENT "总内存容量",
	ram_available_mib INT UNSIGNED NOT NULL
		COMMENT "可用内存容量",
	gpu_pct TINYINT UNSIGNED NOT NULL
		COMMENT "GPU使用率",
	vram_total_mib INT UNSIGNED NULL
		COMMENT "显存总容量",
	vram_used_mib INT UNSIGNED NULL
		COMMENT "已使用显存",
	gpu_error VARCHAR(64) NULL
		COMMENT "GPU采集异常",
        
	PRIMARY KEY (sampled_at),
    
    CHECK(cpu_pct BETWEEN 0 AND 100),
    CHECK(gpu_pct BETWEEN 0 AND 100),
    CHECK(ram_total_mib > 0),
    CHECK(ram_available_mib <= ram_total_mib),
    CHECK(vram_used_mib <= vram_total_mib),
    CHECK(
		(
			gpu_error IS NULL
            AND gpu_pct IS NOT NULL
            AND vram_total_mib IS NOT NULL
            AND vram_used_mib IS NOT NULL
		)
        OR
        (
			gpu_error IS NOT NULL
            AND gpu_pct IS NULL
            AND vram_total_mib IS NULL
            AND vram_used_mib IS NULL
		)
	) 
)ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
system_metricsCOMMENT="系统设备历史监控数据";

SHOW TABLES;
DESC system_metrics;
SHOW CREATE TABLE system_metrics;
SHOW INDEX FROM system_metrics;


CREATE USER 'localops_writer'@'127.0.0.1'
IDENTIFIED BY 'Freemanwang0377';

GRANT SELECT, INSERT
ON localops.system_metrics
TO 'localops_writer'@'127.0.0.1';

SHOW GRANTS FOR 'localops_writer'@'127.0.0.1';

SELECT *
FROM system_metrics;

DESC system_metrics;

ALTER TABLE system_metrics
ADD COLUMN gpu_power_w DECIMAL(7,3) NULL
COMMENT 'GPU功耗，单位W'
AFTER gpu_temp_c;