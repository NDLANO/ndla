; <?php exit; ?> DO NOT REMOVE THIS LINE
;
; This common.config.ini.php file is read right before config.ini.php
;
; Disable OPTIMIZE TABLE statement which can create dead-locks
; and prevent MySQL backups
enable_sql_optimize_queries = 0

[log]
log_level = INFO
log_writers[] = syslog
logger_file_path = tmp/logs/matomo.log

[General]
datatable_archiving_maximum_rows_subtable_actions = 500
