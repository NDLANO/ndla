#!/usr/bin/env bash

urls=("http://localhost:80/health" "https://localhost:80/health" "http://localhost:8001/status" "http://localhost:80/login" )
logfile="/tmp/verify_deployment.log"
function check_url {
    status=$(curl -s -o $logfile -w "%{http_code}" --insecure $1)
    echo "$1: $status" | tee -a $logfile

    if [[ ${status} =~ ^200$ ]]; then
        echo "Deployment seems successful, deleting docker images." | tee -a $logfile
        echo 'docker rmi $(docker images -q)' | at now + 1 minute
        echo "Exiting with code: 0" | tee -a $logfile
        exit 0
    fi
}

while true; do
    for url in "${urls[@]}"
    do
        check_url ${url}
    done
    sleep 1
done

echo "Exiting with code: 1" | tee -a $logfile
exit 1
