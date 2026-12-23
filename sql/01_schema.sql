-- MySQL 8.0.16+, select the target schema before running.
CREATE TABLE IF NOT EXISTS system_metrics (
    sampled_at DATETIME(6) NOT NULL COMMENT 'UTC, start of snapshot',
    cpu_pct DECIMAL(5,2) NOT NULL CHECK (cpu_pct BETWEEN 0 AND 100),
    ram_total_mib INT UNSIGNED NOT NULL CHECK (ram_total_mib > 0),
    ram_available_mib INT UNSIGNED NOT NULL,
    gpu_pct TINYINT UNSIGNED NULL CHECK (gpu_pct <= 100),
    vram_total_mib INT UNSIGNED NULL,
    vram_used_mib INT UNSIGNED NULL,
    gpu_error VARCHAR(64) NULL,
    PRIMARY KEY (sampled_at),
    CHECK (ram_available_mib <= ram_total_mib),
    CHECK (vram_used_mib <= vram_total_mib),
    CHECK ((gpu_error IS NULL AND gpu_pct IS NOT NULL AND vram_total_mib IS NOT NULL AND vram_used_mib IS NOT NULL)
        OR (gpu_error IS NOT NULL AND gpu_pct IS NULL AND vram_total_mib IS NULL AND vram_used_mib IS NULL))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS process_samples (
    sampled_at DATETIME(6) NOT NULL,
    pid INT UNSIGNED NOT NULL,
    started_at DATETIME(6) NOT NULL COMMENT 'UTC, distinguishes reused PID',
    image_name VARCHAR(255) NOT NULL,
    working_set_mib INT UNSIGNED NOT NULL,
    PRIMARY KEY (sampled_at, pid),
    CONSTRAINT fk_snapshot FOREIGN KEY (sampled_at)
        REFERENCES system_metrics(sampled_at) ON DELETE CASCADE
) ENGINE=InnoDB;
