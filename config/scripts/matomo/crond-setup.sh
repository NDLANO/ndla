
if [[ "$MATOMO_RUN_ARCHIVE_JOB" = "true" ]]; then
  echo "Running crond in the background"
  cat /archive-reports >> /etc/crontabs/www-data
  crond
fi

