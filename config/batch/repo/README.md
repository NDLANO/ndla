# Fetch and run

Batch image to fetch script from s3 and then run them.

Based on description from https://aws.amazon.com/blogs/compute/creating-a-simple-fetch-and-run-aws-batch-job/

# Building and distribution

## Create Docker Image
./build.sh

You need to have a docker daemon running locally.

## Deploy to ECS
Get docker login for given account_id

`aws ecr get-login --no-include-email --region eu-central-1 --registry-ids <account_id>`

Use output from last command to set login environment.

`docker tag ndla/fetch_and_run:latest <account_id>.dkr.ecr.eu-central-1.amazonaws.com/ndla/fetch_and_run:latest`

`docker push <account_id>.dkr.ecr.eu-central-1.amazonaws.com/ndla/fetch_and_run:latest`
