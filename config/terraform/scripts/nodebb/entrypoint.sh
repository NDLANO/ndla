#!/bin/bash
set -e

if ! [ -e /data/config.json ]; then

    if [ -n "$DATABASE" ]; then

        if [ "$DATABASE" == "redis" ]; then
            export url=$URL
            export database=$DATABASE
            export REDIS_DATABASE=$DB_NAME
            export REDIS_PASSWORD=$DB_PASSWORD
            export REDIS_HOST=$DB_HOST
            export REDIS_PORT=$DB_PORT
            node app --setup --series
        elif [ "$DATABASE" == "mongo" ]; then
            export url=$URL
            export database=$DATABASE
            export MONGO_USERNAME=$DB_USER
            export MONGO_PASSWORD=$DB_PASSWORD
            export MONGO_HOST=$DB_HOST
            export MONGO_PORT=$DB_PORT
            node app --setup --series
        elif [ "$DATABASE" == "postgres" ]; then 
            export url=$URL
            export database=$DATABASE
            export POSTGRES_USERNAME=$DB_USER
            export POSTGRES_PASSWORD=$DB_PASSWORD
            export POSTGRES_HOST=$DB_HOST
            export POSTGRES_PORT=$DB_PORT
            export ADMIN_USERNAME=$ADMIN_USERNAME
            export ADMIN_PASSWORD=$ADMIN_PASSWORD
            export ADMIN_EMAIL=$ADMIN_EMAIL
            node app --setup --series
        fi

    else
        echo "Database setting is invalid"
    fi

    mv config.json /data/config.json \
    && ln -s /data/config.json /usr/src/app/config.json
else
    # Link config file (in cases when you recreated container)
    if [ ! -e /usr/src/app/config.json ]; then
        ln -s /data/config.json /usr/src/app/config.json
    fi

fi

if [ ! -e /data/uploads ]; then
    mv /usr/src/app/public/uploads /data/uploads \
    && ln -s /data/uploads /usr/src/app/public/uploads
else
    rm -rf /usr/src/app/public/uploads \
    && ln -s /data/uploads /usr/src/app/public/uploads
fi

if [ ! -e /data/package.json ]; then
    mv /usr/src/app/package.json /data/package.json \
    && ln -s /data/package.json /usr/src/app/package.json
else
    rm /usr/src/app/package.json \
    && ln -s /data/package.json /usr/src/app/package.json
fi

if [ -f config.json ]; then
    /usr/src/app/nodebb build --series
    /usr/src/app/nodebb upgrade -mips
fi

exec "$@"