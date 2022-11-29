#!/bin/bash

set -e

if [[ "$1" == "test" || "$1" == "staging" || "$1" == "prod" ]]; then
	ENV="$1"
else
	echo "Pass 'test', 'staging' or 'prod' to the script :^)"
	echo "Example:"
	echo -e "\t$0 test"
	exit 1
fi

OLD_AWS_ACCESS_KEY_ID=$AWS_ACCESS_KEY_ID
OLD_AWS_DEFAULT_REGION=$AWS_DEFAULT_REGION
OLD_AWS_SECRET_ACCESS_KEY=$AWS_SECRET_ACCESS_KEY

source <(ndla aws assumerole $ENV)
COMPS=('image-api' 'search-api' 'article-api' 'draft-api' 'concept-api' 'learningpath-api' 'audio-api')

CURDIR=$(pwd)
cd "$NDLA_DEPLOY/config/terraform/kubernetes/$ENV"
echo "executing in $(pwd)"

for comp in "${COMPS[@]}"
do
	echo "importing $comp"
	terraform import -var "new_elasticsearch=false" "module.$ENV.module.$comp-multi-elasticsearch.kubernetes_config_map.search-config-map" "default/$comp-search" || true
done

# Reset environment
cd "$CURDIR"
export AWS_ACCESS_KEY_ID=$OLD_AWS_ACCESS_KEY_ID
export AWS_DEFAULT_REGION=$AWS_DEFAULT_REGION
export AWS_SECRET_ACCESS_KEY=$AWS_SECRET_ACCESS_KEY
unset AWS_SESSION_TOKEN

echo "DONE WITH IMPORT, starting apply"
ndla aws apply $ENV -t --tfvar "new_elasticsearch=false"


echo "DONE WITH APPLY, starting indexing"
for comp in "${COMPS[@]}"
do
	ndla index build $ENV $comp "--search-server" "http://eck-$comp-$ENV-es-client.elasticsearch.svc.cluster.local:9200" &
done

wait

echo "DONE WITH indexing?, hurra vi prøver å applye vi da"
ndla aws apply $ENV -t --tfvar "new_elasticsearch=true"

echo "DONE (if no errors, hehe)"
