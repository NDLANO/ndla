#!/usr/bin/env bash
set -e

DOCKER_IMAGE_NAME="ndladeploy"
COMMIT_SHA=$(git -C $NDLA_DEPLOY rev-parse --short=7 HEAD)
# TODO: Kanskje håndtere dirty?
DOCKER_IMAGE="$DOCKER_IMAGE_NAME:$COMMIT_SHA"

# Init NDLA autocompletion
source "$NDLA_DEPLOY/scripts/completions/ndla.bash"


function ndla {
  if [[ "$(docker images -q $DOCKER_IMAGE 2> /dev/null)" == "" ]]; then
    # Docker image for current commit doesn't exist
    echo "Docker image '$DOCKER_IMAGE' missing, building..."

    docker build $NDLA_DEPLOY -t $DOCKER_IMAGE
  fi

  docker run \
    --env AWS_DEFAULT_REGION \
    --env AWS_ACCESS_KEY_ID \
    --env AWS_SECRET_ACCESS_KEY \
    --volume /var/run/docker.sock:/var/run/docker.sock:ro \
    -i \
    -t \
    $DOCKER_IMAGE ndla $@
}



