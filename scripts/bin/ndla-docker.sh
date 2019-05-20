#!/usr/bin/env bash


# Init NDLA autocompletion
source "$NDLA_DEPLOY/scripts/completions/ndla.bash"

function ndla {
  DOCKER_IMAGE_NAME="ndladeploy"
  COMMIT_SHA=$(git -C $NDLA_DEPLOY rev-parse --short=7 HEAD)

  if [[ -n $(git -C $NDLA_DEPLOY status -s) ]]; then
    # Deploy repo is dirty, lets force rebuilding
    DOCKER_IMAGE="$DOCKER_IMAGE_NAME:$COMMIT_SHA-dirty"
    CONTAINER_NAME="ndla-deploy-$COMMIT_SHA-container-dirty"

    if [[ -z "$NDLA_ALLOW_DIRTY" ]]; then
      echo "Deploy repo is dirty, forcing rebuild..."
      echo "Use 'export NDLA_ALLOW_DIRTY=true' to allow caching dirty deploy repository..."

      docker rm -f $CONTAINER_NAME > /dev/null 2>&1
      docker rmi -f --no-prune $DOCKER_IMAGE > /dev/null 2>&1 # --no-prune so we don't delete cached images.
    fi
  else
    DOCKER_IMAGE="$DOCKER_IMAGE_NAME:$COMMIT_SHA"
    CONTAINER_NAME="ndla-deploy-$COMMIT_SHA-container"
  fi


  # This is where function used to start
  if [[ "$(docker images -q $DOCKER_IMAGE 2> /dev/null)" == "" ]]; then
    # Docker image for current commit doesn't exist
    echo "Docker image '$DOCKER_IMAGE' missing, building..."

    docker build $NDLA_DEPLOY -t $DOCKER_IMAGE
  fi

  if [[ $(docker inspect -f '{{.State.Running}}' ${CONTAINER_NAME} 2>/dev/null) != "true" ]]; then
    # Docker container is not running, so we need to start it
    echo "Deploy container \"$CONTAINER_NAME\" not running, starting..."
    docker run \
    --env AWS_DEFAULT_REGION \
    --env AWS_ACCESS_KEY_ID \
    --env AWS_SECRET_ACCESS_KEY \
    --volume /var/run/docker.sock:/var/run/docker.sock:ro \
    --volume $SSH_AUTH_SOCK:/ssh-agent:ro \
    --env SSH_AUTH_SOCK=/ssh-agent \
    --volume $HOME/.ssh:/tmp/.ssh  `# Workaround for operating systems that doesnt support SSH_AUTH_SOCK forwarding` \
    --name $CONTAINER_NAME \
    -i \
    -t \
    -d \
    $DOCKER_IMAGE \
    /opt/entry.sh bash
  fi

  docker exec --interactive --tty $CONTAINER_NAME /opt/entry.sh ndla $@
}



