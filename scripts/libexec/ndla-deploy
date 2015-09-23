#!/usr/bin/env bash
# Usage: ndla deploy environment component
# Summary: Deploy a component to the given environment
# Help: Deploy a component to the given environment
# Exmaple: Deploy image-api to test
#    ndla deploy test image-api

# provide ndla completions

# Check if all necessary env-variables are set
# TODO: When more scripts appear, move to common script

set -e

if [ -z "$NDLA_HOME" ]; then
	echo "NDLA_HOME is not set. Exiting"
	exit 1
fi

if [ -z "$NDLA_DEPLOY" ]; then
	echo "NDLA_DEPLOY is not set. Exiting"
	exit 1
fi

components="image-api image-search"

if [ "$1" = "--complete" ]; then
  if [ "$#" = "1" ]; then
	echo `ls -d $NDLA_DEPLOY/environments/*/ | rev | cut -d'/' -f2 | rev`
	exit 0
  elif [ "$#" = "2" ]; then
	echo "$components"
	exit 0
  fi
  exit 0
fi

if [ -z "$1" ]; then
	echo "Usage: ndla deploy environment component"
	exit 1
fi
if [ -z "$2" ]; then
	echo "Usage: ndla deploy environment component"
	exit 1
fi

environment=$1
component=$2

PROJECT="ndla/$component"
VERSION_NUMBER=`grep "NDLAComponentVersion=" $NDLA_HOME/$component/build.properties | sed 's/.*NDLAComponentVersion=//' | sed 's/"//g'`
VER="v$VERSION_NUMBER"
GIT_HASH=`git --git-dir $NDLA_HOME/$component/.git log --pretty=format:%h -n 1`
VERSION=${VER}_${GIT_HASH}
EC2_PK="$NDLA_DEPLOY/environments/$environment/amazon/NDLA.pem"

source "$NDLA_DEPLOY/environments/$environment/$component.properties"

# Check for required parameters
if [ -z "$APPLICATION_PORT" ]; then
	echo "APPLICATION_PORT not defined. Exiting..."
	exit 1
fi

if [ -z "$HOST_BIND_PORT" ]; then
	echo "HOST_BIND_PORT not defined. Exiting..."
	exit 1
fi

SSH=""
if [ "$environment" != "local" ]; then
	if [ -z "$EC2_CONTAINER" ]; then
		echo "EC2_CONTAINER not defined. Exiting..."
		exit 1
	fi
	SSH="ssh -i $EC2_PK $EC2_CONTAINER"
fi

echo
echo ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>"
echo ">>> DEPLOY: $PROJECT:"
echo ">>> VERSION: $VERSION"
echo ">>> TO: $environment"
echo ">>> HOST: $EC2_CONTAINER"
echo ">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>"
echo

set -e

HOST_ADDR=`boot2docker ip`
if [ "$environment" != "local" ]; then
	HOST_ADDR=`$SSH ip -4 -o addr show eth0 | awk '{print $4}' | cut -d'/' -f1`

	echo '>>> Pushing local image to Docker Hub'
	docker push $PROJECT:$VERSION
fi

echo '>>> Get old container id'
CID=$($SSH docker ps | grep "$PROJECT" | awk '{print $1}')
echo ">>> Old container id: "$CID

echo '>>> Stopping old container'
if [ "$CID" != "" ];
then
  $SSH docker stop $CID
fi

envfile="$NDLA_DEPLOY/environments/$environment/$component.properties"
if [ "$environment" != "local" ]; then
	echo '>>> Copying env-file'
	envfile="$component.properties"
	scp -i $EC2_PK "$NDLA_DEPLOY/environments/$environment/$component.properties" "$EC2_CONTAINER:"
fi


LOG_VOLUME=""
if [ "$HOST_LOG_VOLUME" != "" ] && [ "$DOCKER_LOG_VOLUME" != "" ]; then
	LOG_VOLUME="-v $HOST_LOG_VOLUME:$DOCKER_LOG_VOLUME"
fi

echo '>>> Starting new container'
$SSH docker run -p $HOST_BIND_PORT:$APPLICATION_PORT --env-file=$envfile -d --restart=always -t -e "HOST_ADDR=$HOST_ADDR" $LOG_VOLUME $PROJECT:$VERSION

if [ "$environment" != "local" ]; then
	echo '>>> Removing env-file'
	$SSH rm $component.properties
fi
