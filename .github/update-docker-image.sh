#!/bin/bash

# update-docker-image.sh

set -e

if [ "$#" -ne 3 ]; then
    echo "Usage: $0 <path-to-terraform-file> <docker-image-name> <new-docker-image-tag>"
    exit 1
fi

TERRAFORM_FILE="$1"
IMAGE_NAME="$2"
NEW_TAG="$3"

# Check if the Terraform file exists
if [ ! -f "$TERRAFORM_FILE" ]; then
    echo "Error: Terraform file '$TERRAFORM_FILE' does not exist."
    exit 1
fi

# Check if the Docker image reference exists in the Terraform file
if ! grep -q "${IMAGE_NAME}_docker_tag" "$TERRAFORM_FILE"; then
    echo "Error: Docker tag variable '${IMAGE_NAME}_docker_tag' not found in '$TERRAFORM_FILE'"
    exit 1
fi

# Update the Docker image tag
sed -i.bak -E "s|(${IMAGE_NAME}_docker_tag *= *\").*\"|\1$NEW_TAG\"|g" "$TERRAFORM_FILE"

# Check if the change was successful
if ! grep -q "${IMAGE_NAME}_docker_tag *= *\"$NEW_TAG\"" "$TERRAFORM_FILE"; then
    echo "Error: Failed to update Docker image tag to '$NEW_TAG' in '$TERRAFORM_FILE'"
    exit 1
fi