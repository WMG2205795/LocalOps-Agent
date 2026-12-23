-- Only run in a disposable test schema.
START TRANSACTION;
SET @t = UTC_TIMESTAMP(6) - INTERVAL 2 MINUTE;
INSERT INTO system_metrics
(sampled_at,cpu_pct,ram_total_mib,ram_available_mib,gpu_pct,vram_total_mib,vram_used_mib,gpu_error)
VALUES (@t,25,32000,3200,0,8188,400,NULL),
       (@t + INTERVAL 60 SECOND,80,32000,1000,NULL,NULL,NULL,'Timeout');
INSERT INTO process_samples (sampled_at,pid,started_at,image_name,working_set_mib)
VALUES (@t + INTERVAL 60 SECOND,42,@t,'demo.exe',8000);
