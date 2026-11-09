FROM node:24-alpine@sha256:a34ab6d7f6f4813f4d0c5469d74685604b962fbdbf5793a7bc7b4998ecb867c8

ENV NODE_ENV=production \
    daemon=false \
    silent=false

ADD version.txt /tmp/version.txt

RUN mkdir -p /usr/src/app
RUN mkdir -p /data
WORKDIR /usr/src/app

RUN apk add --no-cache wget tar vim git

RUN VERSION=$(cat /tmp/version.txt | tr -d " \t\n\r" ) \
    && wget https://github.com/NodeBB/NodeBB/archive/refs/tags/${VERSION}.tar.gz -O nodebb.tar.gz \
    && tar xzf nodebb.tar.gz --strip-components 1 \
    && rm nodebb.tar.gz \
    && cp install/package.json package.json \
    && npm install --only=prod \
    && npm cache clean --force

VOLUME /data
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT [ "/entrypoint.sh" ]
CMD [ "node", "loader.js" ]

EXPOSE 4567
