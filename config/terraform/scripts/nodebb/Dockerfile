FROM node:20-alpine

ENV NODE_ENV=production \
    daemon=false \
    silent=false

RUN mkdir -p /usr/src/app
RUN mkdir -p /data
WORKDIR /usr/src/app

RUN apk add --no-cache wget \
    && wget https://github.com/NodeBB/NodeBB/archive/refs/tags/v3.1.1.tar.gz -O nodebb.tar.gz \ 
    && tar xzf nodebb.tar.gz --strip-components 1 \
    && rm nodebb.tar.gz \
    && cp install/package.json package.json \
    && npm install --only=prod \
    && npm cache clean --force \
    && apk del wget

RUN groupadd -r nodebb && useradd -r -g nodebb nodebb

USER nodebb

VOLUME /data
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT [ "/entrypoint.sh" ]
CMD [ "node", "loader.js" ]

EXPOSE 4567