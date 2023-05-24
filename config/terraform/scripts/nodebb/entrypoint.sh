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

    fi
fi
In this modified version, the conditional block checks if the config.json file is missing in the /data directory. If it is missing, it proceeds to execute the appropriate setup command based on the specified database type ($DATABASE) and the corresponding environmental variables.

The environmental variables are set using the export command to make them available for the NodeBB application. The setup commands for each database type pass the required environment variables accordingly.

Please ensure that the environmental variable names (REDIS_DATABASE, REDIS_PASSWORD, REDIS_HOST, REDIS_PORT, MONGO_USERNAME, MONGO_PASSWORD, MONGO_HOST, MONGO_PORT, POSTGRES_USERNAME, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT, ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_EMAIL) match the ones expected by the NodeBB application for the specific database setups.

Remember to adjust the values assigned to these variables to match your desired configuration and environment.






Regenerate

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