#!/usr/bin/env bash

NDLA_NETWORK="local_ndla-network"

function ndla {
  # DOCKER_IMAGE_NAME is the AWS repository that we tag the docker image with.
  # Locally this is not used to push/pull, but it is useful for pushing image to the repository (Used by travis as a cache).
  export DOCKER_IMAGE_NAME="784120951859.dkr.ecr.eu-west-1.amazonaws.com/ndla/deploy"
  export COMMIT_SHA=$(git -C $NDLA_DEPLOY rev-parse --short=7 HEAD)

  if [[ -n $(git -C $NDLA_DEPLOY status -s) ]]; then
    # Deploy repo is dirty, lets force rebuilding
    export DOCKER_IMAGE="$DOCKER_IMAGE_NAME:$COMMIT_SHA-dirty"
    export CONTAINER_NAME="ndla-deploy-$COMMIT_SHA-container-dirty"

    if [[ ! "$NDLA_ALLOW_DIRTY" = true ]]; then
      echo "Deploy repo is dirty, forcing rebuild..."
      echo "Use 'export NDLA_ALLOW_DIRTY=true' to allow caching dirty deploy repository..."

      docker rm -f $CONTAINER_NAME > /dev/null 2>&1
      docker rmi -f --no-prune $DOCKER_IMAGE > /dev/null 2>&1 # --no-prune so we don't delete cached images.
    fi

  else
    export DOCKER_IMAGE="$DOCKER_IMAGE_NAME:$COMMIT_SHA"
    export CONTAINER_NAME="ndla-deploy-$COMMIT_SHA-container"
  fi


  # This is where function used to start
  if [[ "$(docker images -q $DOCKER_IMAGE 2> /dev/null)" == "" ]]; then
    # Docker image for current commit doesn't exist
    echo "Docker image '$DOCKER_IMAGE' missing, building..."

    docker build $NDLA_DEPLOY -t $DOCKER_IMAGE
  fi

  if [[ $(docker inspect -f '{{.State.Running}}' ${CONTAINER_NAME} 2>/dev/null) != "true" ]]; then
    if ! docker network inspect $NDLA_NETWORK > /dev/null 2>&1; then
      echo "Network $NDLA_NETWORK not found. Creating..."
      docker network create $NDLA_NETWORK
    fi

    # Docker container is not running, so we need to start it
    echo "Deploy container \"$CONTAINER_NAME\" not running, starting..."

    # Calling python to build docker command for easier os handling
    $($NDLA_DEPLOY/scripts/docker/build_deploy_docker_command.py $CONTAINER_NAME $DOCKER_IMAGE $NDLA_NETWORK)
  fi

  docker exec --interactive --tty $CONTAINER_NAME /opt/entry.sh ndla $@
}



