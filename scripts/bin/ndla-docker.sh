#!/usr/bin/env bash

DOCKER_IMAGE_NAME="ndladeploy"
COMMIT_SHA=$(git -C $NDLA_DEPLOY rev-parse --short=7 HEAD)
# TODO: Kanskje håndtere dirty?
DOCKER_IMAGE="$DOCKER_IMAGE_NAME:$COMMIT_SHA"
CONTAINER_NAME="ndla-deploy-$COMMIT_SHA-container"

# Init NDLA autocompletion
source "$NDLA_DEPLOY/scripts/completions/ndla.bash"


function ndla {
  if [[ "$(docker images -q $DOCKER_IMAGE 2> /dev/null)" == "" ]]; then
    # Docker image for current commit doesn't exist
    echo "Docker image '$DOCKER_IMAGE' missing, building..."

    docker build $NDLA_DEPLOY -t $DOCKER_IMAGE
  fi

  if [[ $(docker inspect -f '{{.State.Running}}' ${CONTAINER_NAME}) != "true" ]]; then
    # Docker container is not running, so we need to start it
    echo "Deploy container \"$CONTAINER_NAME\" not running, starting..."
    docker run \
    --env AWS_DEFAULT_REGION \
    --env AWS_ACCESS_KEY_ID \
    --env AWS_SECRET_ACCESS_KEY \
    --volume /var/run/docker.sock:/var/run/docker.sock:ro \
    --volume $HOME/.ssh:/root/.ssh:ro \
    --name $CONTAINER_NAME \
    -i \
    -t \
    -d \
    $DOCKER_IMAGE \
    /opt/entry.sh bash
  fi

  docker exec $CONTAINER_NAME /opt/entry.sh ndla $@
}



