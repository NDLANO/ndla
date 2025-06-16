FROM node:lts-alpine

ENV NODE_ENV=production \
    daemon=false \
    silent=false

ADD config/terraform/scripts/nodebb/version.txt /tmp/version.txt

RUN mkdir -p /usr/src/app
RUN mkdir -p /data
WORKDIR /usr/src/app

RUN apk add --no-cache wget tar vim

RUN VERSION=$(cat /tmp/version.txt | tr -d " \t\n\r" ) \
    && wget https://github.com/NodeBB/NodeBB/archive/refs/tags/${VERSION}.tar.gz -O nodebb.tar.gz \
    && tar xzf nodebb.tar.gz --strip-components 1 \
    && rm nodebb.tar.gz \
    && cp install/package.json package.json \
    && npm install --only=prod \
    && npm cache clean --force

VOLUME /data
COPY config/terraform/scripts/nodebb/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT [ "/entrypoint.sh" ]
CMD [ "node", "loader.js" ]

EXPOSE 4567
