#!/usr/bin/env bash

urls=( "http://localhost:80/health" "http://localhost:8001/status" "http://localhost:80/login")

function check_url {
    status=$(curl -s -o /dev/null -w "%{http_code}" $1)
    if [[ ${status} =~ ^200$ ]]; then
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


exit 1
